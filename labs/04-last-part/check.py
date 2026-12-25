"""Session 4 check. It only reads, and prints no project IDs, billing IDs or addresses."""
import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-data"
if "SPARK_SA" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
project, region = os.environ["PROJECT_ID"], os.environ["REGION"]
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

spanner = as_json("spanner", "instances", "describe", "pellworth-shop", f"--project={project}") or {}
alloydb = as_json("alloydb", "clusters", "describe", "pellworth-shop", f"--region={region}", f"--project={project}") or {}
kinds = [spanner.get("instanceType", "missing"), alloydb.get("subscriptionType", "missing")]
report(kinds == ["FREE_INSTANCE", "TRIAL"], "Both databases are free trials", f"Spanner is {kinds[0]}, AlloyDB is {kinds[1]}",
       "Run setup4.sh again" if "missing" in kinds else "Delete the one that is not a free trial, because it charges you by the hour")

runs = saved("rush.json")


def sold(name):
    return runs.get(name, {}).get("sold", 0)


report(sold("alloydb together") > 5, f"AlloyDB's normal setting sold {sold('alloydb together')} pieces, out of 5",
       "AlloyDB has not oversold yet", "Run rush.py alloydb together")
report(sold("spanner together") == 5, "Spanner sold exactly 5, with the same steps", "Spanner has not sold exactly 5 yet",
       "Run rush.py spanner together")
report(sold("alloydb strict") == 5 and sold("alloydb onestep") == 5, "Both repairs in AlloyDB sell exactly 5",
       "One of the two repairs is missing", "Run rush.py alloydb strict, and rush.py alloydb onestep")
report(sold("spanner apart") > 5, f"Spanner sold {sold('spanner apart')} when the code looked outside the transaction",
       "Spanner has not oversold yet", "Run rush.py spanner apart")

try:
    page = (LAB / "choice.md").read_text().splitlines()
except OSError:
    page = []
parts = [x for x in page if x.startswith("## ")]
own = [x for x in page if len(x.split()) >= 5 and not x.startswith(("#", "Replace every line"))]
report(len(parts) == 4 and len(own) >= 4 and not any(x.startswith("...") for x in page), "Your one-page choice is written",
       "Your one-page choice is not finished", "Open choice.md, and replace the four lines that start with ...")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
batches = as_json("dataproc", "batches", "list", f"--region={region}", f"--project={project}")
busy = None if batches is None else [b for b in batches if b["state"] in ("PENDING", "RUNNING", "CANCELLING")]
report(clusters == [] and busy == [], "No Spark is running, so nothing charges you by the hour",
       "I could not read your clusters and runs" if clusters is None or busy is None
       else f"Still there: {len(clusters)} clusters, {len(busy)} runs", "Wait until your runs end, delete any cluster, and check again")

print(f"\n{passed} of 8 ready")
if runs:
    print("\nYour five rushes, safe to share:")
    for name, r in runs.items():
        print(f"  {name:<18} sold {r['sold']:>2} of 5, started again {r['restarts']:>3} times, {r['seconds']:.0f} s")
sys.exit(passed != 8)
