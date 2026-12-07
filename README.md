# Zepto Festive Demand Plan — Stocking-Risk Review

SQL, Python and spreadsheet analysis of whether Zepto's committed weekly purchase quantities cover forecast festive demand (weeks 89–92) for 20 SKUs across Sweets & Mithai, Dry Fruits & Gifting, Snacks & Beverages and Pooja & Decor.

> All data is simulated for the exercise and does not describe real Zepto sales.

## Headline

Five of the eight Focus-List SKUs have under an 80% chance of covering festive weekly demand at their committed quantities. Full cover needs **2,117** more units a week, led by Ghee 1 L (+777, cover probability 0.26).

## Repository map

| Part | File | Purpose |
|---|---|---|
| A | `generate_data.py` | The brief's data generator, unmodified (seed 2026) |
| A | `zepto_festive.db` | SQLite database: 21 SKUs, 92 weeks, 1760 sales rows, 20 commitments |
| A | `verify.sql` | Table counts and season split (results as comments) |
| A | `01_foundations.sql` | WHERE, DISTINCT, ORDER BY/LIMIT, IN, BETWEEN, LIKE, IS NULL, alias + ROUND |
| A | `02_aggregation_joins.sql` | Category totals with HAVING, LEFT JOIN history check, stock-out incidence by season |
| A | `03_ranking_windows.sql` | Focus List (ROW_NUMBER top 2 per category), running total |
| A | `04_plan.sql` | Plan table (clean-week baseline × category uplift), focus-week rows, all-weeks uplift comparison |
| A | `05_holdback.sql` | Hold-back accuracy test of the baseline method |
| A | `06_index.sql` | Query plan before and after `idx_ws_sku` |
| A | `export_csvs.py` | Runs 04_plan.sql (a) and (b) and writes the CSVs unedited |
| A | `sku_plan.csv`, `focus_weeks.csv` | Fixed inputs for Parts B and C |
| B | `cross_check.py`, `python_check_output.txt` | Independent Python re-derivation: ALL CHECKS PASSED |
| C | `zepto_stocking_risk.xlsx` | Sheets: Plan, Focus Weeks, Category View, Focus Stats |
| C | `build_workbook.py` | Script that built the workbook from the CSVs |
| C | `docs/decision_memo.md` | Decision memo for the category leads |
| C | `ai_log.md` | AI-assisted drafting log and validation note |
| — | `run_sql.py` | Helper: runs any `.sql` file and prints each result |

## Reproduce

Requires Python 3.9+ and SQLite 3.25+.

```bash
python3 generate_data.py
python3 run_sql.py 04_plan.sql
python3 export_csvs.py
python3 cross_check.py > python_check_output.txt
```
