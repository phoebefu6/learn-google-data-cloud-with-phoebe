"""Ask BigQuery for the table as it is now, and as it was before the late orders."""
import json
import sys
from pathlib import Path

from ask import ask

LAB = Path.home() / "pellworth-data"
try:
    lines = (LAB / "late.log").read_text().splitlines()
    late = json.loads(next(x for x in reversed(lines) if x.startswith("LATE "))[5:])
except (OSError, StopIteration, ValueError):
    sys.exit("late.log is missing or not complete. Run late.py again, with the tee part of the command")
count = "SELECT COUNT(*) AS n FROM `LAKE.order_lines`"
now = int(ask(count)["rows"][0]["n"])
before = int(ask(f"{count} FOR SYSTEM_TIME AS OF TIMESTAMP '{late['before']}+00'")["rows"][0]["n"])
print(f"Now:                       {now:,} order lines")
print(f"Before the late orders:    {before:,}")
(LAB / "travel.json").write_text(json.dumps({"now": now, "before": before}) + "\n")
