"""Session 3 check. It only reads, and prints no project IDs, billing IDs or addresses."""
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

policy = as_json("projects", "get-iam-policy", project) or {}
roles = {b["role"] for b in policy.get("bindings", []) if f"serviceAccount:{spark_sa}" in b.get("members", [])}
wanted = {"roles/dataproc.worker", "roles/biglake.editor", "roles/serviceusage.serviceUsageConsumer"}
report(roles == wanted, "Spark's identity has three roles, and no more", f"Spark's identity has {len(roles)} roles, not these 3",
       "Remove the extra roles" if roles > wanted else "Run setup3.sh again")

batches = as_json("dataproc", "batches", "list", f"--region={region}", f"--project={project}")
done = {b.get("labels", {}).get("report") for b in batches or [] if b["state"] == "SUCCEEDED"}
report({"table", "late"} <= done, "Spark wrote the table, and changed it later",
       "Not finished yet: " + ", ".join(sorted({"table", "late"} - done)), "Run that box again")

engines, travel = saved("engines.json"), saved("travel.json")
report(engines.get("spark_rows") == engines.get("sql_rows") == 60_000 and engines.get("different") == 0,
       "Spark and SQL give the same report, all 60,000 rows of it", "The two reports are missing, or not the same", "Run engines.py again")
report(0 < engines.get("june_mb", 0) < engines.get("year_mb", 0) / 4, "A question about one month reads only a small part of the table",
       "I cannot see that one month is cheaper to read", "Run engines.py again")
report(travel.get("now") == 50_001_000 and travel.get("before") == 50_000_000,
       "BigQuery sees the late orders, and still knows how the table was before", "The two counts are missing or not right",
       "Run late.py, then travel.py")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
busy = None if batches is None else [b for b in batches if b["state"] in ("PENDING", "RUNNING", "CANCELLING")]
report(clusters == [] and busy == [], "No cluster exists and nothing is running, so nothing charges you by the hour",
       "I could not read your clusters and runs" if clusters is None or busy is None
       else f"Still there: {len(clusters)} clusters, {len(busy)} runs", "Wait until your runs end, delete any cluster, and check again")

print(f"\n{passed} of 7 ready")
if engines:
    print("\nYour two engines, safe to share:")
    print(f"  Spark:    {engines['spark_seconds']} s from Enter to finished, ${engines['spark_dollars']:.3f}")
    print(f"  BigQuery: {engines['sql_seconds']:.0f} s, {engines['sql_mb']:,} MB read, ${engines['sql_dollars']:.3f} before the free part")
    print(f"  A year against a month: {engines['year_mb']:,} MB and {engines['june_mb']:,} MB")
sys.exit(passed != 7)
