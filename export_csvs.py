"""Run statements (a) and (b) of 04_plan.sql and write their results, unedited, to CSV.
Run: python3 export_csvs.py"""
import csv
import sqlite3

conn = sqlite3.connect("zepto_festive.db")
script = open("04_plan.sql", encoding="utf-8").read()

statements, buf = [], ""
for line in script.splitlines(keepends=True):
    if not buf and line.strip().startswith("--"):
        continue
    buf += line
    if sqlite3.complete_statement(buf):
        if buf.strip():
            statements.append(buf.strip())
        buf = ""

targets = ["sku_plan.csv", "focus_weeks.csv"]   # 04(a), 04(b)
for fname, sql in zip(targets, statements):
    cur = conn.execute(sql)
    rows = cur.fetchall()
    with open(fname, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([d[0] for d in cur.description])
        w.writerows(rows)
    print(f"{fname}: {len(rows)} rows")
conn.close()
