"""Session 6 check. It only reads, and prints no project IDs, billing IDs or addresses."""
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

agent = f"pellworth-agent@{project}.iam.gserviceaccount.com"
policy = as_json("projects", "get-iam-policy", project) or {}
roles = {b["role"] for b in policy.get("bindings", []) if f"serviceAccount:{agent}" in b.get("members", [])}
log = saved("agent.json")
without, with_it = log.get("without", {}), log.get("with", {})
closed = [r["door_closed"] for r in (without, with_it) if r]
report(roles == {"roles/bigquery.jobUser", "roles/dataplex.catalogViewer"} and closed and all(closed),
       "The agent has its own identity, and the lake is closed to it", "The agent's identity is not ready, or can do too much",
       "Run setup6.sh and agent.py without. The agent should have two roles in the project, and no more")

sys.path.insert(0, str(LAB))
from meaning import RULES, knows, look_up  # noqa: E402
text, lines = look_up(), RULES.strip().splitlines()
known = sum(knows(text, x) for x in lines)
report(known == len(lines), f"The catalog explains Pellworth's words, in {len(lines)} lines",
       f"The catalog has {known} of your {len(lines)} lines", "Run meaning.py")

report(len(without.get("answers", [])) == 12, f"Without the catalog: {without.get('right', 0)} of 12 right, {without.get('WRONG', 0)} wrong",
       "The agent has not run without the catalog", "Run agent.py without")
report(len(with_it.get("answers", [])) == 12, f"With the catalog: {with_it.get('right', 0)} of 12 right, {with_it.get('WRONG', 0)} wrong",
       "The agent has not run with the catalog", "Run agent.py with")
report(with_it.get("right", 0) > without.get("right", 12), "The catalog made the agent better", "The catalog did not help yet",
       "Read context.txt. Are all your lines in it? Then run agent.py with again")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
batches = as_json("dataproc", "batches", "list", f"--region={region}", f"--project={project}")
busy = None if batches is None else [b for b in batches if b["state"] in ("PENDING", "RUNNING", "CANCELLING")]
report(clusters == [] and busy == [], "No Spark is running, so nothing charges you by the hour",
       "I could not read your clusters and runs" if clusters is None or busy is None
       else f"Still there: {len(clusters)} clusters, {len(busy)} runs", "Wait until your runs end, delete any cluster, and check again")

print(f"\n{passed} of 7 ready")
if without and with_it:
    print("\nYour results, safe to share:")
    for name, r in (("without", without), ("with", with_it)):
        print(f"  {name:<8} right {r['right']:>2}, said no {r['said no']:>2}, wrong {r['WRONG']:>2}, {r['cents']:.1f} US cents")
before, after = saved("before.json"), saved("after.json")
if before.get("month_dollars") and after.get("new"):
    new = after["new"]
    print("\nYour sentence for an interview:")
    print("  I moved a nightly job off a machine that never stopped. The answers matched.")
    print(f"  Time: {before['seconds']:.0f} s before, {new['seconds']:.0f} s after. "
          f"Cost: ${before['month_dollars']:.0f} a month before, ${new['dollars'] * 30:.2f} after.")
if passed == 7:
    (LAB / "done.txt").write_text("All six sessions are done\n")
sys.exit(passed != 7)
