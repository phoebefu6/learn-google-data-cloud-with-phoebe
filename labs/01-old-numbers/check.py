"""Session 1 check. It only reads, and prints no project IDs, billing IDs or addresses."""
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

LAB = Path.home() / "pellworth-data"
APIS = {"compute.googleapis.com", "dataproc.googleapis.com", "storage.googleapis.com", "bigquery.googleapis.com",
        "billingbudgets.googleapis.com"}
LINES = 50_000_000
if "SPARK_SA" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
project, region, billing, bucket, spark_sa = (
    os.environ[k] for k in ("PROJECT_ID", "REGION", "BILLING_ACCOUNT", "BUCKET", "SPARK_SA"))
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


info = as_json("projects", "describe", project) or {}
paid = gcloud("billing", "projects", "describe", project, "--format=value(billingEnabled)")
report(info.get("lifecycleState") == "ACTIVE" and paid == "True",
       "The project is active and billing is linked", "The project or its billing is missing", "Run setup.sh again")

on = set((gcloud("services", "list", "--enabled", f"--project={project}", "--format=value(config.name)") or "").split())
report(APIS <= on, "The products are on, Spark included", "Still off: " + ", ".join(sorted(APIS - on)), "Run setup.sh again")

status, budgets = 0, []
try:
    request = urllib.request.Request(
        f"https://billingbudgets.googleapis.com/v1/billingAccounts/{billing}/budgets?pageSize=100",
        headers={"Authorization": f"Bearer {gcloud('auth', 'print-access-token')}", "x-goog-user-project": project})
    with urllib.request.urlopen(request, timeout=30) as r:
        status, budgets = r.status, json.load(r).get("budgets", [])
except urllib.error.HTTPError as e:
    status = e.code
except (OSError, ValueError):
    pass
mine = ([f"projects/{project}"], [f"projects/{info.get('projectNumber')}"])
alert = any(b.get("budgetFilter", {}).get("projects") in mine and b.get("thresholdRules")
            and b["budgetFilter"].get("creditTypesTreatment") == "EXCLUDE_ALL_CREDITS" for b in budgets)
report(alert, "A budget alert watches this project, before credits",
       "No budget alert" + ("" if status == 200 else f" (could not read your budgets: {status})"), "Run setup.sh again")

lake = as_json("storage", "buckets", "describe", f"gs://{bucket}") or {}
report(lake.get("public_access_prevention") == "enforced" and lake.get("uniform_bucket_level_access") is True,
       "The bucket is private", "The bucket is missing or not locked", "Run setup.sh again")

policy = as_json("projects", "get-iam-policy", project) or {}
roles = {b["role"] for b in policy.get("bindings", []) if f"serviceAccount:{spark_sa}" in b.get("members", [])}
report(roles == {"roles/dataproc.worker"}, "Spark has its own identity, with one role",
       f"Spark's identity has {len(roles)} roles, not 1", "Run setup.sh again" if not roles else "Remove the extra roles")

try:
    before = json.loads((LAB / "before.json").read_text())
except (OSError, ValueError):
    before = {}
answers = before.get("answers") or {}
report(answers.get("order_lines") == LINES and answers.get("rows") and answers.get("fingerprint"),
       "The old job counted all 50,000,000 order lines, and its answers are saved",
       "The old answers are missing or not complete", "Make the data with 50000000 lines, run the old job, then timeline.py")
step = before.get("step") or {}
report(step.get("typical", 0) > 0 and step.get("longest", 0) > 3 * step["typical"],
       "You found the slow step: one task takes far longer than the others",
       "No uneven step on file", "Run timeline.py again")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
report(clusters == [], "No cluster is running, so nothing is charging you by the hour",
       "I could not read your clusters" if clusters is None else f"{len(clusters)} cluster is still there: "
       + ", ".join(c.get("status", {}).get("state", "?") for c in clusters),
       "Wait a minute and run the check again" if clusters is None else "Delete it, wait until the command ends, and check again")

print(f"\n{passed} of 8 ready")
if before:
    print("\nYour old numbers, safe to share:")
    print(f"  The job took {before['seconds']:.0f} seconds on {before['cpus']} CPUs")
    print(f"  Slow step: typical task {step['typical']} s, longest {step['longest']} s, with {before['share']:.0%} of the rows")
    print(f"  CPUs busy in that step: {before['busy']:.0%}")
    print(f"  Cost: ${before['run_dollars']:.3f} for this run, ${before['month_dollars']:.0f} for a month left on")
    if answers:
        print(f"  Answers: {answers['rows']:,} rows, fingerprint ends in {answers['fingerprint'][-6:]}")
sys.exit(passed != 8)
