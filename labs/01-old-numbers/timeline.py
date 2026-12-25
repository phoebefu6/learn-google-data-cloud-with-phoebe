"""Read Spark's own log of the old job: where did the time go? Saves the numbers in before.json."""
import json
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import median

LAB = Path.home() / "pellworth-data"
if "BUCKET" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
MACHINE = 0.13402284 + 4 * 0.01  # dollars an hour in Iowa: e2-standard-4, plus the Spark fee for 4 CPUs
WIDTH = 56


def read_log():
    """The newest finished log, copied from the bucket."""
    with tempfile.TemporaryDirectory() as tmp:
        got = subprocess.run(["gcloud", "storage", "cp", f"gs://{os.environ['BUCKET']}/logs/old/*", tmp],
                             capture_output=True, text=True)
        logs = [[json.loads(x) for x in p.read_text().splitlines()]
                for p in Path(tmp).iterdir() if p.name != "keep.txt" and not p.name.endswith(".inprogress")]
    logs = [x for x in logs if any(e["Event"] == "SparkListenerApplicationEnd" for e in x)]
    if got.returncode or not logs:
        sys.exit("No finished log yet. Run the old job first, and wait until it ends")
    return max(logs, key=lambda x: x[-1].get("Timestamp", 0))


events = read_log()
start = next(e["Timestamp"] for e in events if e["Event"] == "SparkListenerApplicationStart")
end = next(e["Timestamp"] for e in events if e["Event"] == "SparkListenerApplicationEnd")
steps = defaultdict(list)
for e in events:
    if e["Event"] == "SparkListenerTaskEnd" and e["Task End Reason"]["Reason"] == "Success":
        info, m = e["Task Info"], e.get("Task Metrics") or {}
        read = m.get("Input Metrics", {}).get("Records Read", 0) + m.get("Shuffle Read Metrics", {}).get("Total Records Read", 0)
        steps[e["Stage ID"]].append((info["Launch Time"], info["Finish Time"], read))


def lanes(tasks):
    """Put the tasks back on the CPUs that ran them: each one goes to the first free lane."""
    out = []
    for a, b, n in sorted(tasks):
        # Spark notes the end of a task a moment late, so a short overlap still means the same CPU.
        lane = next((x for x in out if x[-1][1] <= a + min(200, (b - a) / 2)), None)
        if lane is None:
            out.append(lane := [])
        lane.append((a, b, n))
    return out


whole = (end - start) / 1000
print(f"The old job took {whole:.0f} seconds.\n\nIts big steps, in the order they started:")
print(f"  {'step':>4} {'tasks':>6} {'typical task':>13} {'longest task':>13} {'whole step':>11}")
rows = {}
for sid, tasks in sorted(steps.items()):
    took = [(b - a) / 1000 for a, b, _ in tasks]
    span = (max(b for _, b, _ in tasks) - min(a for a, _, _ in tasks)) / 1000
    if span >= whole * 0.03:
        rows[sid] = {"tasks": len(tasks), "typical": round(median(took), 2), "longest": round(max(took), 2), "span": round(span, 1)}
        print(f"  {sid:>4} {len(tasks):>6} {median(took):>11.1f} s {max(took):>11.1f} s {span:>9.1f} s")

# The uneven step: among steps with several tasks, the one whose longest task sticks out the most.
uneven = max((s for s in rows if rows[s]["tasks"] >= 8), key=lambda s: rows[s]["longest"] - rows[s]["typical"], default=None)
if uneven is None:
    sys.exit("\nNo step with several tasks was found. Is this the log of the old job?")
tasks = steps[uneven]
first, last = min(a for a, _, _ in tasks), max(b for _, b, _ in tasks)
cpus = lanes(tasks)
busy = sum(b - a for a, b, _ in tasks) / (len(cpus) * (last - first))
top = max(tasks, key=lambda t: t[1] - t[0])
print(f"\nStep {uneven}, drawn on the CPUs that ran it (each letter is one task, a dot is waiting):")
for i, lane in enumerate(cpus, 1):
    row = ["."] * WIDTH
    for k, (a, b, _) in enumerate(lane):
        lo, hi = (int((t - first) / (last - first) * WIDTH) for t in (a, b))
        for x in range(lo, max(lo + 1, min(hi, WIDTH))):
            if x < WIDTH:
                row[x] = "#" if (a, b) == top[:2] else "ab"[k % 2]
    print(f"  CPU {i} {''.join(row)}")
share = top[2] / max(1, sum(n for _, _, n in tasks))
print(f"\n  # is one task. It read {share:.0%} of this step's rows.")
print(f"  In this step the CPUs were busy {busy:.0%} of the time, and waiting for the rest.")

answers = None
try:
    lines = (LAB / "old-run.log").read_text().splitlines()
    answers = json.loads(next(x for x in reversed(lines) if x.startswith("ANSWERS "))[8:])
except (OSError, StopIteration, ValueError):
    print("\nThe answers are missing: run the old job again with the tee part of the command")
numbers = {"seconds": round(whole, 1), "started": start, "cpus": len(cpus), "step": rows[uneven], "busy": round(busy, 3),
           "share": round(share, 3), "run_dollars": round(whole / 3600 * MACHINE, 4),
           "month_dollars": round(MACHINE * 730, 2), "answers": answers}
(LAB / "before.json").write_text(json.dumps(numbers, indent=2) + "\n")
print(f"\nThe machine costs ${MACHINE:.3f} an hour. This run used ${numbers['run_dollars']:.3f} of it.")
print(f"Left on all month, as it was: ${numbers['month_dollars']:.0f}. Saved in before.json")
