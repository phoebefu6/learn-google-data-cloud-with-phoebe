"""Shared by tonight's scripts: read any number of rows, call the privacy tool, and fill the safe tables."""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from ask import PROJECT, REGION, call, token

HERE = Path.home() / "pellworth-data"
PRIVATE = HERE / "private/contacts.jsonl"
KEY = f"projects/{PROJECT}/locations/{REGION}/keyRings/pellworth/cryptoKeys/customers"


def rows(sql):
    """Every row of the answer. LAKE means Pellworth's own tables, SAFE means the ones without people."""
    sql = sql.replace("LAKE.", f"{PROJECT}.pellworth.sales.").replace("SAFE.", f"{PROJECT}.pellworth_safe.")
    got = call("/queries", {"query": sql, "useLegacySql": False, "location": REGION, "timeoutMs": 60000,
                            "maxResults": 10000, "maximumBytesBilled": str(20 * 10**9)})
    job, found = got["jobReference"]["jobId"], []
    while True:
        if got.get("jobComplete"):
            names = [f["name"] for f in got.get("schema", {}).get("fields", [])]
            found += [dict(zip(names, (c["v"] for c in r["f"]))) for r in got.get("rows", [])]
            if not got.get("pageToken"):
                return found
        else:
            time.sleep(1)
        page = {"location": REGION, "timeoutMs": 60000, "maxResults": 10000}
        if got.get("pageToken"):
            page["pageToken"] = got["pageToken"]
        got = call(f"/queries/{job}?{urllib.parse.urlencode(page)}")


def send(url, body, kind="application/json"):
    request = urllib.request.Request(url, data=body, headers={
        "Authorization": f"Bearer {token}", "Content-Type": kind, "x-goog-user-project": PROJECT})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            why = e.read().decode(errors="replace").replace(PROJECT, "PROJECT")
            if e.code not in (429, 500, 503) or attempt == 3:
                sys.exit(f"Google said no ({e.code}): {why[:500]}")
            time.sleep(5 * (attempt + 1))


def hide(table, config):
    """Send one table to Google's Sensitive Data Protection, and get the changed table back."""
    body = {"item": {"table": table}, **config}
    return send(f"https://dlp.googleapis.com/v2/projects/{PROJECT}/locations/{REGION}/content:deidentify",
                json.dumps(body).encode())["item"]["table"]


def fill(name, lines, schema):
    """Replace one table in the data set pellworth_safe."""
    rows(f"CREATE SCHEMA IF NOT EXISTS `{PROJECT}.pellworth_safe` OPTIONS (location='{REGION}', max_time_travel_hours=48)")
    job = {"jobReference": {"projectId": PROJECT, "location": REGION}, "configuration": {"load": {
        "destinationTable": {"projectId": PROJECT, "datasetId": "pellworth_safe", "tableId": name},
        "schema": {"fields": [{"name": n, "type": t} for n, t in schema.items()]},
        "sourceFormat": "NEWLINE_DELIMITED_JSON", "writeDisposition": "WRITE_TRUNCATE"}}}
    data = "\n".join(json.dumps(x) for x in lines)
    body = (f"--cut\r\nContent-Type: application/json\r\n\r\n{json.dumps(job)}\r\n--cut\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n{data}\r\n--cut--\r\n").encode()
    made = send(f"https://bigquery.googleapis.com/upload/bigquery/v2/projects/{PROJECT}/jobs?uploadType=multipart",
                body, "multipart/related; boundary=cut")
    where = f"/jobs/{made['jobReference']['jobId']}?{urllib.parse.urlencode({'location': REGION})}"
    while made["status"]["state"] != "DONE":
        time.sleep(1)
        made = call(where)
    if "errorResult" in made["status"]:
        sys.exit("BigQuery did not load the table: " + made["status"]["errorResult"]["message"].replace(PROJECT, "PROJECT")[:300])
    print(f"SAFE TABLE {name}: {len(lines):,} rows")


def contacts():
    if not PRIVATE.exists():
        sys.exit("There are no contacts yet. Run make_contacts.py first")
    return [json.loads(x) for x in PRIVATE.read_text().splitlines()]


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + "\n")


if __name__ == "__main__":
    for row in rows(sys.argv[1])[:40]:
        print("  ".join(f"{k}={v}" for k, v in row.items()))
