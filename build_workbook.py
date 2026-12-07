"""Build zepto_stocking_risk.xlsx from the Part A CSV exports (imported unmodified)."""
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule
from openpyxl.comments import Comment

FONT = "Arial"
HDR_FILL = PatternFill("solid", start_color="3B1F5C")
HDR_FONT = Font(name=FONT, bold=True, color="FFFFFF")
BODY = Font(name=FONT)
BOLD = Font(name=FONT, bold=True)
NOTE = Font(name=FONT, italic=True, color="595959")
thin = Side(style="thin", color="BFBFBF")
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def typed(v):
    for fn in (int, float):
        try:
            return fn(v)
        except ValueError:
            pass
    return v


def import_csv(ws, path):
    rows = list(csv.reader(open(path, encoding="utf-8")))
    for i, row in enumerate(rows, start=1):
        for j, v in enumerate(row, start=1):
            c = ws.cell(i, j, v if i == 1 else typed(v))
            c.font = HDR_FONT if i == 1 else BODY
            if i == 1:
                c.fill = HDR_FILL
    ws.freeze_panes = "A2"
    for col in ws.columns:
        ws.column_dimensions[col[0].column_letter].width = max(12, len(str(col[0].value)) + 3)
    return len(rows) - 1


def header(ws, row, names):
    for j, h in enumerate(names, start=1):
        c = ws.cell(row, j, h)
        c.font, c.fill, c.border = HDR_FONT, HDR_FILL, BOX
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


wb = Workbook()
plan = wb.active
plan.title = "Plan"
assert import_csv(plan, "sku_plan.csv") == 20
plan.column_dimensions["B"].width = 30
plan.column_dimensions["C"].width = 22
fw = wb.create_sheet("Focus Weeks")
assert import_csv(fw, "focus_weeks.csv") == 92
fw.column_dimensions["C"].width = 30
fw.column_dimensions["D"].width = 22

# ---------------- Category View (pivot layout) ----------------
cv = wb.create_sheet("Category View")
cv["A1"] = "Category View: planned vs committed weekly units (source: Plan)"
cv["A1"].font = Font(name=FONT, bold=True, size=12)
cv["A2"] = ("Pivot layout: category in Rows; SUM of planned_weekly_units and SUM of committed_weekly_units "
            "in Values, built with SUMIF on Plan so it stays live. gap and gap_pct are formulas beside it.")
cv["A2"].font = NOTE
header(cv, 4, ["category", "SUM of planned_weekly_units", "SUM of committed_weekly_units", "gap", "gap_pct"])
cats = sorted({plan.cell(r, 3).value for r in range(2, 22)})
for i, cat in enumerate(cats, start=5):
    cv.cell(i, 1, cat).font = BOLD
    cv.cell(i, 2, f"=SUMIF(Plan!$C$2:$C$21,$A{i},Plan!$G$2:$G$21)")
    cv.cell(i, 3, f"=SUMIF(Plan!$C$2:$C$21,$A{i},Plan!$H$2:$H$21)")
    cv.cell(i, 4, f"=C{i}-B{i}")
    cv.cell(i, 5, f"=D{i}/B{i}")
gt = 5 + len(cats)
cv.cell(gt, 1, "Grand Total").font = BOLD
for col in "BC":
    cv[f"{col}{gt}"] = f"=SUM({col}5:{col}{gt-1})"
cv[f"D{gt}"] = f"=C{gt}-B{gt}"
cv[f"E{gt}"] = f"=D{gt}/B{gt}"
for r in range(5, gt + 1):
    for col in "BCDE":
        c = cv[f"{col}{r}"]
        c.border = BOX
        c.font = BOLD if r == gt else BODY
        c.number_format = "0.0%" if col == "E" else "#,##0;(#,##0);-"
cv[f"A{gt+2}"] = "gap = committed - planned (negative = committed below plan). gap_pct = gap / planned."
cv[f"A{gt+2}"].font = NOTE
cv.column_dimensions["A"].width = 24
for col in "BCDE":
    cv.column_dimensions[col].width = 18
cv.row_dimensions[4].height = 32

# ---------------- Focus Stats ----------------
fs = wb.create_sheet("Focus Stats")
cols = ["sku_id", "sku_name", "category", "block_range", "n_weeks", "baseline_mean", "median",
        "mean_minus_median", "sd", "standard_error", "margin_of_error", "ci_low", "ci_high",
        "category_uplift", "planned_weekly_units", "committed_weekly_units", "planned_sd",
        "cover_probability", "status", "full_cover_level", "topup_units", "shape_flag",
        "Matches Part A?"]
header(fs, 1, cols)

# contiguous blocks in Focus Weeks (ordered by sku_id then week_no)
blocks = {}
for r in range(2, 94):
    sid = fw.cell(r, 2).value
    lo, hi = blocks.get(sid, (r, r))
    blocks[sid] = (min(lo, r), max(hi, r))
focus_ids = sorted(blocks)
assert focus_ids == [1, 6, 10, 11, 13, 17, 19, 20]

T = "Plan!$A$2:$H$21"
for i, sid in enumerate(focus_ids, start=2):
    lo, hi = blocks[sid]
    rng = f"'Focus Weeks'!$E${lo}:$E${hi}"
    f = {
        "A": sid,
        "B": f"=VLOOKUP($A{i},{T},2,FALSE)",
        "C": f"=VLOOKUP($A{i},{T},3,FALSE)",
        "D": f"E{lo}:E{hi}",
        "E": f"=COUNT({rng})",
        "F": f"=AVERAGE({rng})",
        "G": f"=MEDIAN({rng})",
        "H": f"=F{i}-G{i}",
        "I": f"=STDEV({rng})",
        "J": f"=I{i}/SQRT(E{i})",
        "K": f"=1.96*J{i}",
        "L": f"=F{i}-K{i}",
        "M": f"=F{i}+K{i}",
        "N": f"=VLOOKUP($A{i},{T},6,FALSE)",
        "O": f"=VLOOKUP($A{i},{T},7,FALSE)",
        "P": f"=VLOOKUP($A{i},{T},8,FALSE)",
        "Q": f"=I{i}*N{i}",
        "R": f"=_xlfn.NORM.DIST(P{i},O{i},Q{i},TRUE)",
        "S": f'=IF(R{i}>=0.8,"Covered","Top-up needed")',
        "T": f"=O{i}+2*Q{i}",
        "U": f'=IF(S{i}="Covered",0,ROUND(T{i}-P{i},0))',
        "V": f'=IF(OR(H{i}>0.5*I{i},H{i}<-0.5*I{i}),"Review","OK")',
        "W": f'=IF(AND(ROUND(F{i},2)=VLOOKUP($A{i},{T},5,FALSE),E{i}=VLOOKUP($A{i},{T},4,FALSE)),"Yes","No")',
    }
    for col, v in f.items():
        c = fs[f"{col}{i}"]
        c.value, c.font, c.border = v, BODY, BOX
    for col in "FGHIJKLMQ":
        fs[f"{col}{i}"].number_format = "#,##0.00"
    fs[f"N{i}"].number_format = "0.0000"
    for col in "OPTU":
        fs[f"{col}{i}"].number_format = "#,##0"
    fs[f"T{i}"].number_format = "#,##0.0"
    fs[f"R{i}"].number_format = "0.000"
    for col in "SVW":
        fs[f"{col}{i}"].alignment = Alignment(horizontal="center")

last = 1 + len(focus_ids)
red = PatternFill("solid", start_color="F4B6B6", end_color="F4B6B6")
green = PatternFill("solid", start_color="C6EFCE", end_color="C6EFCE")
fs.conditional_formatting.add(f"R2:R{last}", CellIsRule(operator="lessThan", formula=["0.8"], fill=red))
fs.conditional_formatting.add(f"R2:R{last}", CellIsRule(operator="greaterThanOrEqual", formula=["0.8"], fill=green))

s = last + 2
summary = [
    ("SKUs Covered", f'=COUNTIF(S2:S{last},"Covered")'),
    ("SKUs Top-up needed", f'=COUNTIF(S2:S{last},"Top-up needed")'),
    ("Total topup_units", f"=SUM(U2:U{last})"),
    ("SKUs with shape_flag = Review", f'=COUNTIF(V2:V{last},"Review")'),
    ("Matches Part A? = Yes", f'=COUNTIF(W2:W{last},"Yes")'),
]
for k, (label, formula) in enumerate(summary):
    fs.cell(s + k, 1, label).font = BOLD
    c = fs.cell(s + k, 5, formula)
    c.font = BOLD
    c.number_format = "#,##0"

notes = [
    "Notes",
    "Source: 'Focus Weeks' = focus_weeks.csv and 'Plan' = sku_plan.csv (Part A exports, unmodified). Focus Weeks is ordered by sku_id then week_no,",
    "so each SKU's clean weeks 77-88 form one contiguous block (block_range). category_uplift, planned and committed units come from Plan by VLOOKUP (exact match, $-anchored).",
    "planned_sd = sd of clean weekly units (weeks 77-88) x category_uplift. cover_probability = NORM.DIST(committed, planned, planned_sd, TRUE).",
    "status: Covered when cover_probability >= 0.80, else Top-up needed. full_cover_level = planned + 2 x planned_sd. topup_units = full_cover_level - committed, rounded (0 if Covered).",
    "shape_flag: Review when |mean_minus_median| > 0.5 x sd, else OK. Matches Part A?: Yes when ROUND(baseline_mean,2) = Plan baseline_units AND n_weeks = Plan clean_weeks.",
    "Fills on cover_probability: red below 0.80, green at 0.80 or above. Constants typed in: 1.96 (95% z), 0.80 cover rule, 2 (full-cover sd multiple), 0.5 (shape rule) - all from the brief.",
]
for k, t in enumerate(notes):
    c = fs.cell(s + len(summary) + 1 + k, 1, t)
    c.font = BOLD if k == 0 else NOTE

fs.column_dimensions["A"].width = 10
fs.column_dimensions["B"].width = 26
fs.column_dimensions["C"].width = 20
fs.column_dimensions["D"].width = 11
for col in "EFGHIJKLMNOPQRTUV":
    fs.column_dimensions[col].width = 13
fs.column_dimensions["S"].width = 15
fs.column_dimensions["W"].width = 15
fs.row_dimensions[1].height = 45
fs.freeze_panes = "D2"

wb.calculation.fullCalcOnLoad = True
wb.save("zepto_stocking_risk.xlsx")
print("saved", blocks)
