"""Session 5 check. It only reads, and prints no project IDs, billing IDs or addresses."""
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

key = as_json("kms", "keys", "describe", "customers", f"--location={region}", "--keyring=pellworth", f"--project={project}") or {}
locked = LAB / ".locked-key"
report(key.get("primary", {}).get("state") == "ENABLED" and locked.exists(), "The key is locked inside Google's key service",
       "The key is not ready", "Run setup5.sh again")

private = LAB / "private/contacts.jsonl"
closed = private.exists() and private.stat().st_mode & 0o077 == 0 and private.parent.stat().st_mode & 0o077 == 0
report(closed, "Only you can read the file with the real contacts", "The file with the contacts is missing, or open to others",
       "Run make_contacts.py again" if not private.exists() else "Run chmod 700 on the folder private, and chmod 600 on the file")

hidden, compared, found = saved("hidden.json"), saved("compared.json"), saved("found.json")
sys.path.insert(0, str(LAB))
from safe import contacts, rows  # noqa: E402
exists = rows(f"SELECT COUNT(*) AS n FROM `{project}`.`region-{region}`.INFORMATION_SCHEMA.TABLES "
              "WHERE table_schema = 'pellworth_safe' AND table_name IN ('contacts', 'monthly_sales')")[0]["n"]
table = rows("SELECT * FROM `SAFE.contacts`") if int(exists) == 2 else []
real = {p["customer_id"] for p in contacts()} if private.exists() else set()
clean = len(table) == 5000 and not {"name", "email", "customer_id"} & set(table[0]) and not real & {r["customer"] for r in table}
report(clean, "The safe copy has 5,000 customers, and no names, emails or customer numbers in its columns",
       "The safe copy is not complete", "Run hide.py")
report(compared.get("same", 0) == compared.get("of", -1), f"All {compared.get('of')} answers stayed the same",
       "The answers are not compared yet, or not the same", "Run compare.py")
first, now = found.get("exact", {}), found.get("groups", {})
report(first.get("fits") == 1, f"You found one person in the first copy, and {first.get('alone', 0):,} people stood alone like that",
       "You have not found anybody yet", "Run hide.py, then find_me.py")
report(now.get("smallest", 0) >= 10 and hidden.get("careful") is True and "birth_date" not in (table[0] if table else {"birth_date": 0}),
       f"Now everybody hides in a group of {now.get('smallest', 0)} or more", "People are still easy to find",
       "Run hide.py groups, then find_me.py")

clusters = as_json("dataproc", "clusters", "list", f"--region={region}", f"--project={project}")
batches = as_json("dataproc", "batches", "list", f"--region={region}", f"--project={project}")
busy = None if batches is None else [b for b in batches if b["state"] in ("PENDING", "RUNNING", "CANCELLING")]
report(clusters == [] and busy == [], "No Spark is running, so nothing charges you by the hour",
       "I could not read your clusters and runs" if clusters is None or busy is None
       else f"Still there: {len(clusters)} clusters, {len(busy)} runs", "Wait until your runs end, delete any cluster, and check again")

print(f"\n{passed} of 8 ready")
if hidden and found:
    print("\nYour results, safe to share:")
    print(f"  details still in the notes   {hidden['stayed']:,} of {hidden['planted']:,}")
    print(f"  answers that stayed the same {compared.get('same', 0)} of {compared.get('of', 0)}")
    for name, r in found.items():
        print(f"  {name:<8} alone {r['alone']:>5,}   smallest group {r['smallest']:,}")
sys.exit(passed != 8)
