"""Send one question to BigQuery. LAKE in the question means your own catalog. It never reads more than 20 GB."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

if "PROJECT_ID" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-data/env.sh")
PROJECT, REGION = os.environ["PROJECT_ID"], os.environ["REGION"]
API = f"https://bigquery.googleapis.com/bigquery/v2/projects/{PROJECT}"
token = subprocess.run(["gcloud", "auth", "print-access-token"], capture_output=True, text=True).stdout.strip()


def call(path, body=None):
    request = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None, headers={
        "Authorization": f"Bearer {token}", "Content-Type": "application/json", "x-goog-user-project": PROJECT})
    try:
        with urllib.request.urlopen(request, timeout=90) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            why = json.load(e)["error"]["message"]
        except (ValueError, KeyError):
            why = "no reason given"
        sys.exit(f"BigQuery said no ({e.code}): {why.replace(PROJECT, 'PROJECT')[:400]}")


def ask(sql):
    """The first rows as dictionaries, plus what the question cost."""
    got = call("/queries", {"query": sql.replace("LAKE.", f"{PROJECT}.pellworth.sales."), "useLegacySql": False,
                            "useQueryCache": False, "location": REGION, "timeoutMs": 60000, "maxResults": 20,
                            "maximumBytesBilled": str(20 * 10**9)})
    job = got["jobReference"]["jobId"]
    where = urllib.parse.urlencode({"location": REGION, "timeoutMs": 60000, "maxResults": 20})
    while not got.get("jobComplete"):
        time.sleep(1)
        got = call(f"/queries/{job}?{where}")
    stats = call(f"/jobs/{job}?{urllib.parse.urlencode({'location': REGION})}")["statistics"]
    names = [f["name"] for f in got["schema"]["fields"]]
    rows = [dict(zip(names, (c["v"] for c in r["f"]))) for r in got.get("rows", [])]
    billed = int(stats.get("query", {}).get("totalBytesBilled", 0))
    return {"rows": rows, "total_rows": int(got.get("totalRows", 0)), "mb": round(billed / 2**20),
            "seconds": (int(stats["endTime"]) - int(stats["creationTime"])) / 1000,
            "dollars": billed / 2**40 * 6.25}


if __name__ == "__main__":
    answer = ask(sys.argv[1])
    for row in answer["rows"]:
        print("  ".join(f"{k}={v}" for k, v in row.items()))
    print(f"({answer['seconds']:.1f} s, {answer['mb']:,} MB read)")
