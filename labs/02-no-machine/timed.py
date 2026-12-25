"""Run a report exactly as it is, then ask Spark how long each step took. The report itself is not changed."""
import json
import runpy
import sys
import time

name, bucket = sys.argv[1], sys.argv[2]
sys.argv = [name, bucket]
runpy.run_module(name, run_name="__main__")

from pyspark import SparkContext  # noqa: E402  (the report has started Spark by now)

sc = SparkContext.getOrCreate()
seconds = time.time() - sc.startTime / 1000


def ask_spark():
    """Every step with 4 or more tasks: its typical task, its longest, and the biggest share of rows in one task."""
    store, steps = sc._jsc.sc().statusStore(), []
    for sid in range(1000):
        try:
            tasks = store.taskList(sid, 0, 100000)
        except Exception:
            break
        took, rows = [], []
        for i in range(tasks.size()):
            t = tasks.apply(i)
            if t.status() == "SUCCESS" and t.taskMetrics().isDefined():
                m = t.taskMetrics().get()
                took.append(t.duration().get() / 1000)
                rows.append(m.inputMetrics().recordsRead() + m.shuffleReadMetrics().recordsRead())
        if len(took) >= 4 and sum(rows):
            steps.append({"step": sid, "tasks": len(took), "typical": round(sorted(took)[len(took) // 2], 2),
                          "longest": round(max(took), 2), "rows": sum(rows), "top_share": round(max(rows) / sum(rows), 3)})
    return steps


try:
    found = ask_spark()
except Exception as e:  # the numbers are extra: never fail a good report because of them
    print("Spark did not share its steps:", type(e).__name__)
    found = []
print("TIMED " + json.dumps({"report": name, "seconds": round(seconds, 1), "steps": found}))
