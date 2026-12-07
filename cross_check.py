import sqlite3

def fetch_rows(sql):
    conn = sqlite3.connect("zepto_festive.db")
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(sql).fetchall()]
    conn.close()
    return rows

# ---- write your code below this line ----

# Load every sales row once; all Python-side arithmetic below works on this list.
rows = fetch_rows("""
SELECT w.week_no, w.sku_id, s.category, w.units_sold, w.stockout_days, c.season
FROM weekly_sales w
JOIN skus s ON w.sku_id = s.sku_id
JOIN calendar_weeks c ON w.week_no = c.week_no
""")


def clean_values(rows, sku_id, first_week, last_week):
    """units_sold for one SKU's clean weeks (stockout_days == 0) in first_week..last_week inclusive."""
    values = []
    for r in rows:
        if (r["sku_id"] == sku_id and first_week <= r["week_no"] <= last_week
                and r["stockout_days"] == 0):
            values.append(r["units_sold"])
    return values


def mean_of(values):
    """Average of a list using sum and len."""
    return sum(values) / len(values)


failures = 0
lines = []

# ---- 1. Baselines (clean weeks 77-88) ----
sku_ids = []
category_of = {}
for r in rows:
    if r["sku_id"] not in category_of:
        sku_ids.append(r["sku_id"])
        category_of[r["sku_id"]] = r["category"]
sku_ids.sort()

sql_baseline = {}
for r in fetch_rows("""SELECT sku_id, ROUND(AVG(units_sold), 2) AS b FROM weekly_sales
WHERE week_no BETWEEN 77 AND 88 AND stockout_days = 0 GROUP BY sku_id"""):
    sql_baseline[r["sku_id"]] = r["b"]

for sku in sku_ids:
    vals = clean_values(rows, sku, 77, 88)
    py_b = round(mean_of(vals), 2)
    sql_b = sql_baseline.get(sku)
    if py_b == sql_b:
        status = "OK"
    else:
        status = "MISMATCH"
        failures += 1
    lines.append(f"SKU {sku} | clean weeks {len(vals)} | baseline {py_b} | SQL {sql_b} | {status}")

# ---- 2. Stock-out incidence by season ----
total = {}
affected = {}
for r in rows:
    season = r["season"]
    total[season] = total.get(season, 0) + 1
    if r["stockout_days"] > 0:
        affected[season] = affected.get(season, 0) + 1
    else:
        affected[season] = affected.get(season, 0)

expected_incidence = {"Festive": 22.5, "Regular": 6.01}   # Part A, 02_aggregation_joins.sql (c)
for season in sorted(total):
    pct = round(affected[season] * 100.0 / total[season], 2)
    if pct != expected_incidence.get(season):
        failures += 1
    lines.append(f"{season} | stock-out incidence {pct}%")

# ---- 3. Category uplift (clean weeks 25-36 vs 37-40) ----
uplifts_by_category = {}
for sku in sku_ids:
    pre = clean_values(rows, sku, 25, 36)
    fest = clean_values(rows, sku, 37, 40)
    if len(pre) > 0 and len(fest) > 0:
        cat = category_of[sku]
        if cat not in uplifts_by_category:
            uplifts_by_category[cat] = []
        uplifts_by_category[cat].append(mean_of(fest) / mean_of(pre))

sql_uplift = {}
for r in fetch_rows("""WITH bp AS (SELECT sku_id, AVG(units_sold) AS a FROM weekly_sales WHERE week_no BETWEEN 25 AND 36 AND stockout_days = 0 GROUP BY sku_id),
fp AS (SELECT sku_id, AVG(units_sold) AS a FROM weekly_sales WHERE week_no BETWEEN 37 AND 40 AND stockout_days = 0 GROUP BY sku_id)
SELECT s.category, AVG(fp.a / bp.a) AS u FROM skus s JOIN bp ON s.sku_id = bp.sku_id JOIN fp ON s.sku_id = fp.sku_id GROUP BY s.category"""):
    sql_uplift[r["category"]] = r["u"]

for cat in sorted(uplifts_by_category):
    py_u = mean_of(uplifts_by_category[cat])
    sql_u = sql_uplift.get(cat)
    if sql_u is not None and abs(py_u - sql_u) < 0.0001:
        status = "OK"
    else:
        status = "MISMATCH"
        failures += 1
    lines.append(f"{cat} | uplift {round(py_u, 4)} | SQL {round(sql_u, 4)} | {status}")

# ---- Report ----
if failures == 0:
    lines.append("ALL CHECKS PASSED")
else:
    lines.append(f"CHECKS FAILED: {failures}")

print("\n".join(lines))
