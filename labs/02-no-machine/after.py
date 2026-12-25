"""Put the old numbers beside the new ones. Google's own usage record gives the cost. Saves after.json."""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LAB = Path.home() / "pellworth-data"
if "BUCKET" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
DCU_HOUR, SHUFFLE_GB_HOUR = 0.06, 0.000054795  # dollars in Iowa, standard tier, read on 25 December 2026


def saved(log, word):
    """The last line of a saved run that starts with this word."""
    try:
        lines = (LAB / log).read_text().splitlines()
        return json.loads(next(x for x in reversed(lines) if x.startswith(word + " "))[len(word) + 1:])
    except (OSError, StopIteration, ValueError):
        return None


def when(text):
    return datetime.fromisoformat(text[:19])


try:
    before = json.loads((LAB / "before.json").read_text())
except (OSError, ValueError):
    sys.exit("before.json is missing. Finish session 1 first")
if not before.get("answers"):
    sys.exit("before.json has no answers in it. Run session 1 again, up to timeline.py")
got = subprocess.run(["gcloud", "dataproc", "batches", "list", f"--region={os.environ['REGION']}",
                      f"--project={os.environ['PROJECT_ID']}", "--format=json"], capture_output=True, text=True)
if got.returncode:
    sys.exit("I could not read your runs. Wait a minute and try again")
batches = json.loads(got.stdout or "[]")

runs = {}
for name in ("old", "new"):
    done = [b for b in batches if b.get("labels", {}).get("report") == name and b["state"] == "SUCCEEDED"]
    if not done:
        sys.exit(f"The {name} report has not finished without a machine yet")
    b = max(done, key=lambda x: x["createTime"])
    used = b.get("runtimeInfo", {}).get("approximateUsage", {})
    if not used.get("milliDcuSeconds"):
        sys.exit("Google has not written down the usage yet. Wait two minutes and run this again")
    log = f"{name}-no-machine.log"
    timed, answers = saved(log, "TIMED"), saved(log, "ANSWERS")
    if not timed or not answers:
        sys.exit(f"{log} is not complete. Run that report again, with the tee part of the command")
    started = [h["stateStartTime"] for h in b.get("stateHistory", []) if h["state"] == "RUNNING"]
    began = min(started) if started else b["createTime"]
    dollars = (int(used["milliDcuSeconds"]) / 3_600_000 * DCU_HOUR
               + int(used.get("shuffleStorageGbSeconds", 0)) / 3600 * SHUFFLE_GB_HOUR)
    big = [s for s in timed["steps"] if s["rows"] > answers["order_lines"] * 0.5]
    runs[name] = {"seconds": timed["seconds"], "wait": (when(began) - when(b["createTime"])).seconds,
                  "whole": (when(b["stateTime"]) - when(b["createTime"])).seconds, "dollars": round(dollars, 4),
                  "uneven": max(big, key=lambda s: s["top_share"], default=None), "answers": answers}

old, new = runs["old"], runs["new"]


def line(label, *cells):
    print(f"{label:<27}" + "".join(f"{c:>17}" for c in cells))


def share(run):
    return f"{run['uneven']['top_share']:.0%}" if run["uneven"] else "not known"


def same(run):
    return "the same" if run["answers"] == before["answers"] else "DIFFERENT"


line("", "session 1", "old report", "new report")
line("", "own machine", "no machine", "no machine")
line("The job itself", *(f"{r['seconds']:.0f} s" for r in (before, old, new)))
line("From Enter to finished", "not measured", *(f"{r['whole']} s" for r in (old, new)))
line("Most rows in one task", f"{before['share']:.0%}", share(old), share(new))
line("One run", f"${before['run_dollars']:.3f}", *(f"${r['dollars']:.3f}" for r in (old, new)))
line("A month, one run a night", f"${before['month_dollars']:.0f}", *(f"${r['dollars'] * 30:.2f}" for r in (old, new)))
line("The answers", "saved", same(old), same(new))
per_day = before["month_dollars"] * 24 / 730 / new["dollars"]
print(f"\nSession 1's machine had 4 CPUs. Without a machine you get 12: 8 that work, and 4 that lead.")
print(f"The machine costs the same as about {per_day:.0f} runs a day of the new report.")
(LAB / "after.json").write_text(json.dumps({**runs, "runs_a_day": round(per_day)}, indent=2) + "\n")
print("Saved in after.json")
