"""The same report in SQL, on the table that Spark wrote. Compares every row, the time and the cost."""
import json
import sys
from pathlib import Path

from ask import ask

LAB = Path.home() / "pellworth-data"
try:
    spark = json.loads((LAB / "after.json").read_text())["new"]
except (OSError, ValueError, KeyError):
    sys.exit("after.json is missing. Finish session 2 first")
report = "\n".join(x for x in (LAB / "report.sql").read_text().splitlines() if not x.startswith("--"))

whole = ask("SELECT SUM(quantity) AS pieces FROM `LAKE.order_lines`")
month = ask("SELECT SUM(quantity) AS pieces FROM `LAKE.order_lines` "
            "WHERE ordered_at >= '2026-06-01' AND ordered_at < '2026-07-01'")
print(f"One question about the whole year: {whole['mb']:,} MB read. The same about June: {month['mb']:,} MB\n")

sql = ask(report)
same = ask(f"""WITH sql_report AS ({report}),
only_sql AS (SELECT * FROM sql_report EXCEPT DISTINCT SELECT customer_id, region, month, order_lines, value_cents FROM `LAKE.monthly_report`),
only_spark AS (SELECT customer_id, region, month, order_lines, value_cents FROM `LAKE.monthly_report` EXCEPT DISTINCT SELECT * FROM sql_report)
SELECT (SELECT COUNT(*) FROM only_sql) + (SELECT COUNT(*) FROM only_spark) AS different,
  (SELECT COUNT(*) FROM `LAKE.monthly_report`) AS spark_rows""")["rows"][0]

if int(same["different"]) and int(ask("SELECT COUNT(*) AS n FROM `LAKE.order_lines`")["rows"][0]["n"]) > 50_000_000:
    sys.exit("The late orders are already in the table, so the reports cannot match.\n"
             "Run to_table.py again (it puts the first rows back), then this, then late.py and travel.py")


def lines(name):
    return sum(1 for x in (LAB / name).read_text().splitlines() if x.strip() and not x.strip().startswith(("#", "--", '"""')))


def line(label, *cells):
    print(f"{label:<27}" + "".join(f"{c:>18}" for c in cells))


line("The same report", "Spark, session 2", "BigQuery SQL")
line("From Enter to finished", f"{spark['whole']} s", f"{sql['seconds']:.0f} s")
line("One run", f"${spark['dollars']:.3f}", f"${sql['dollars']:.3f}")
line("Lines of code", lines("new_report.py"), lines("report.sql"))
line("Rows in the report", f"{int(same['spark_rows']):,}", f"{sql['total_rows']:,}")
line("Rows that are different", "", same["different"])
print("\nBigQuery's first 1 TiB of reading each month is free, so you probably pay nothing for it today.")
(LAB / "engines.json").write_text(json.dumps({
    "year_mb": whole["mb"], "june_mb": month["mb"], "sql_seconds": sql["seconds"], "sql_mb": sql["mb"],
    "sql_dollars": round(sql["dollars"], 4), "sql_rows": sql["total_rows"], "different": int(same["different"]),
    "spark_rows": int(same["spark_rows"]), "spark_seconds": spark["whole"], "spark_dollars": spark["dollars"]}, indent=2) + "\n")
print("Saved in engines.json")
