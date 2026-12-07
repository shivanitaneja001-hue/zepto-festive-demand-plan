"""Run every statement in a .sql file against zepto_festive.db and print the results.
Usage: python3 run_sql.py 02_aggregation_joins.sql"""
import sqlite3, sys
conn = sqlite3.connect("zepto_festive.db")
script = open(sys.argv[1], encoding="utf-8").read()
buf = ""
for line in script.splitlines(keepends=True):
    buf += line
    if sqlite3.complete_statement(buf):
        stmt = buf.strip()
        buf = ""
        code = "\n".join(l for l in stmt.splitlines() if not l.strip().startswith("--")).strip()
        if not code or code == ";":
            continue
        cur = conn.execute(code)
        rows = cur.fetchall()
        hdr = [d[0] for d in cur.description] if cur.description else []
        print("\n" + code.splitlines()[0][:80] + " ...")
        print(" | ".join(hdr))
        for r in rows[:30]:
            print(" | ".join(str(x) for x in r))
        print(f"({len(rows)} rows)")
