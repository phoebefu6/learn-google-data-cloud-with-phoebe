"""Session 2 check. It only reads, and prints no project IDs, billing IDs or addresses."""
import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-data"
if "SPARK_SA" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
project, region, spark_sa = (os.environ[k] for k in ("PROJECT_ID", "REGION", "SPARK_SA"))
passed = 0


def gcloud(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    r = subprocess.run(["gcloud", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def as_json(*args):
    out = gcloud(*args, "--format=json")
    return json.loads(out) if out else None


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def saved(name):
    try:
        return json.loads((LAB / name).read_text())
    except (OSError, ValueError):
        return {}


info = as_json("projects", "describe", project) or {}
paid = gcloud("billing", "projects", "describe", project, "--format=value(billingEnabled)")
report(info.get("lifecycleState") == "ACTIVE" and paid == "True",
       "The project is active and billing is linked", "The project or its billing is missing", "Run setup.sh again")

batches = as_json("dataproc", "batches", "list", f"--region={region}", f"--project={project}")
done = {b.get("labels", {}).get("report") for b in batches or [] if b["state"] == "SUCCEEDED"
        and b.get("environmentConfig", {}).get("executionConfig", {}).get("serviceAccount") == spark_sa}
report({"old", "new"} <= done, "Both reports ran without a machine, as Spark's own identity",
       "Not finished yet: " + ", ".join(sorted({"old", "new"} - done)), "Run that report again")

before, after = saved("before.json"), saved("after.json")
old, new = after.get("old") or {}, after.get("new") or {}
answers = before.get("answers")
report(answers and old.get("answers") == answers and new.get("answers") == answers,
       "All three runs give the same totals and the same fingerprint",
       "The answers are missing, or they are not the same", "Run after.py, and read its last table line")

try:
    lines = (LAB / "prove.log").read_text().splitlines()
    proof = json.loads(next(x for x in reversed(lines) if x.startswith("PROOF "))[6:])
except (OSError, StopIteration, ValueError):
    proof = {}
report(proof.get("rows") and proof["rows"] == (answers or {}).get("rows") and proof["different"] == 0,
       f"Row by row, all {proof.get('rows', 0):,} rows are the same", "The row by row comparison is missing or found differences",
       "Run prove.py again")
report(proof.get("broken_total_same") is True and proof.get("broken_different", 0) > 0,
       "The comparison noticed one cent in the wrong place, although the total was right",
       "The planted mistake was not found", "Run prove.py again")

uneven = [(r.get("uneven") or {}).get("top_share") for r in (old, new)]
report(None not in uneven and uneven[1] < 0.3 < uneven[0], "No task has to read half of the rows any more",
       "I cannot see that the slow step is gone", "Run after.py again, and look at the line about rows")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
busy = None if batches is None else [b for b in batches if b["state"] in ("PENDING", "RUNNING", "CANCELLING")]
report(clusters == [] and busy == [], "No cluster exists and nothing is running, so nothing charges you by the hour",
       "I could not read your clusters and runs" if clusters is None or busy is None
       else f"Still there: {len(clusters)} clusters, {len(busy)} runs", "Wait until your runs end, delete any cluster, and check again")

print(f"\n{passed} of 7 ready")
if after:
    print("\nYour before and after, safe to share:")
    print(f"  Job time: {before['seconds']:.0f} s on a machine, then {old['seconds']:.0f} s and {new['seconds']:.0f} s without one")
    print(f"  One run: ${before['run_dollars']:.3f}, then ${old['dollars']:.3f} and ${new['dollars']:.3f}")
    print(f"  A month: ${before['month_dollars']:.0f}, then ${old['dollars'] * 30:.2f} and ${new['dollars'] * 30:.2f}")
    print(f"  Waiting for the start: {old['wait']} s and {new['wait']} s")
    print(f"  The machine costs the same as {after['runs_a_day']} runs a day")
sys.exit(passed != 7)
