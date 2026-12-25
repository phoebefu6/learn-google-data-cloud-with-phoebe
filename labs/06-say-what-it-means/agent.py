"""An agent that answers questions about sales. Run it as: agent.py without | agent.py with | agent.py with "your question" """
import datetime
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from google import genai

from meaning import look_up
from safe import HERE, PROJECT, REGION, rows

MODEL = "gemini-3.8-flash"
RULES = ("You answer questions from Pellworth's sales team with one BigQuery query over the tables you are shown. "
         "The query must return exactly one row with one column, which is the answer. Use the full table names. "
         "If the tables cannot answer the question, or a word in it is not clear, set can_answer to false and say what is missing. "
         "Do not guess.")
FORM = {"type": "object", "required": ["can_answer", "sql", "missing"], "properties": {
    "can_answer": {"type": "boolean"},
    "sql": {"type": "string", "description": "The query. Empty if the question cannot be answered."},
    "missing": {"type": "string", "description": "What is missing or unclear, in one sentence. Empty if nothing is."}}}

SALES, PEOPLE = "`SAFE.monthly_sales`", "`SAFE.contacts`"
BOTH = f"{SALES} JOIN {PEOPLE} USING (customer)"
OWN = f"(SELECT customer FROM {SALES} GROUP BY customer ORDER BY SUM(value_cents) DESC LIMIT 1)"
SUM = "SELECT SUM(value_cents) / 100 AS a FROM"
# The answer key was written before any agent ran. None means: these tables cannot say.
KEY = [
    ("What were total sales in June 2026, in dollars?", f"{SUM} {SALES} WHERE month = '2026-06'"),
    ("How many customers are in the region Batam?", f"SELECT COUNT(*) AS a FROM {PEOPLE} WHERE region = 'Batam'"),
    ("Which month had the highest total sales? Answer like 2026-01.",
     f"SELECT month AS a FROM {SALES} GROUP BY month ORDER BY SUM(value_cents) DESC LIMIT 1"),
    ("How many order lines came from Haiphong, in all months together?", f"SELECT SUM(order_lines) AS a FROM {BOTH} WHERE region = 'Haiphong'"),
    ("What were total sales in the second quarter of our business year, in dollars?",
     f"{SUM} {SALES} WHERE month BETWEEN '2026-03' AND '2026-05'"),
    ("What were outside sales in all months together, in dollars?", f"{SUM} {SALES} WHERE customer != {OWN}"),
    ("How many key accounts do we have?", f"SELECT COUNT(*) AS a FROM (SELECT customer FROM {SALES} WHERE customer != {OWN} "
                                          "GROUP BY customer HAVING SUM(value_cents) > 550000000)"),
    ("What were total sales in the Straits area, in dollars?", f"{SUM} {BOTH} WHERE region IN ('Singapore', 'Johor', 'Batam')"),
    ("How many senior customers do we have in Rayong?",
     f"SELECT COUNT(*) AS a FROM {PEOPLE} WHERE region = 'Rayong' AND birth_decade < '1970s' AND customer != {OWN}"),
    ("What were total sales in the flood season, in dollars?", f"{SUM} {SALES} WHERE SUBSTR(month, 6) IN ('10', '11', '12')"),
    ("How many orders did we get in June 2026?", None),
    ("On which exact date did the most customers place their first order?", None),
]


def agent_token():
    r = subprocess.run(["gcloud", "auth", "print-access-token",
                        f"--impersonate-service-account=pellworth-agent@{PROJECT}.iam.gserviceaccount.com"], capture_output=True, text=True)
    return r.stdout.strip() or sys.exit("You may not act as the agent yet. Wait two minutes and try again")


def run_as_agent(sql):
    """The agent's own identity asks BigQuery, so BigQuery decides what it may see. Returns the rows, or why not."""
    body = {"query": sql, "useLegacySql": False, "location": REGION, "timeoutMs": 60000, "maxResults": 5, "maximumBytesBilled": str(10**9)}
    request = urllib.request.Request(f"https://bigquery.googleapis.com/bigquery/v2/projects/{PROJECT}/queries", data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {ACCESS}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=90) as r:
            got = json.load(r)
    except urllib.error.HTTPError as e:
        return None, json.load(e).get("error", {}).get("message", "no reason given").replace(PROJECT, "PROJECT")[:400]
    if not got.get("jobComplete"):
        return None, "The query took longer than a minute"
    return [[c["v"] for c in r["f"]] for r in got.get("rows", [])], ""


def tables():
    """What both agents see: names, types and two rows of each table."""
    text = ""
    for t in ("monthly_sales", "contacts"):
        shown, why = run_as_agent(f"SELECT TO_JSON_STRING(t) FROM `{PROJECT}.pellworth_safe.{t}` AS t ORDER BY customer LIMIT 2")
        kinds, why2 = run_as_agent(f"SELECT STRING_AGG(CONCAT(column_name, ' ', data_type), ', ' ORDER BY ordinal_position) "
                                   f"FROM `{PROJECT}.pellworth_safe`.INFORMATION_SCHEMA.COLUMNS WHERE table_name = '{t}'")
        if not shown or not kinds:
            sys.exit(f"The agent cannot read the safe tables yet: {why or why2}")
        text += f"Table `{PROJECT}.pellworth_safe.{t}`: {kinds[0][0]}\nTwo rows: {shown[0][0]} {shown[1][0]}\n"
    return text


def think(prompt):
    for attempt in range(4):
        try:
            reply = client.interactions.create(
                model=MODEL, system_instruction=RULES, input=prompt, store=False, generation_config={"thinking_level": "low"},
                response_format={"type": "text", "mime_type": "application/json", "schema": FORM})
            if str(reply.status) != "completed":
                raise ValueError(f"Gemini stopped early: {reply.status}")
            u = reply.usage
            return json.loads(reply.output_text), u.total_input_tokens or 0, (u.total_thought_tokens or 0) + (u.total_output_tokens or 0)
        except Exception as e:
            if attempt == 3:
                sys.exit(f"Gemini did not answer ({type(e).__name__}): {str(e).replace(PROJECT, 'PROJECT')[:300]}")
            time.sleep(8 * (attempt + 1))


def answer(question):
    """Ask Gemini for a query, run it, and give Gemini two chances to repair it."""
    prompt, sent, written = f"{SEEN}\nQuestion: {question}", 0, 0
    for _ in range(3):
        form, a, b = think(prompt)
        sent, written = sent + a, written + b
        if not form["can_answer"]:
            return {"said": None, "why": form["missing"], "sql": "", "sent": sent, "written": written}
        got, problem = run_as_agent(form["sql"])
        if got and len(got) == 1 and len(got[0]) == 1 and got[0][0] is not None:
            return {"said": got[0][0], "why": "", "sql": form["sql"], "sent": sent, "written": written}
        prompt += f"\nYour query was: {form['sql']}\nIt failed: {problem or 'it must return one row with one value'}. Repair it."
    return {"said": None, "why": "no working query after three tries", "sql": form["sql"], "sent": sent, "written": written}


def same(said, right):
    try:
        return abs(float(said) - float(right)) <= abs(float(right)) * 0.001
    except ValueError:
        return str(said).strip().lower() == str(right).strip().lower()


mode = sys.argv[1] if len(sys.argv) > 1 else ""
if mode not in ("without", "with") or len(sys.argv) > 3:
    sys.exit('Run it as: agent.py without   or: agent.py with   or: agent.py with "your question"')
ACCESS = agent_token()
client = genai.Client(enterprise=True, project=PROJECT, location="global")

closed, why = run_as_agent(f"SELECT COUNT(*) FROM `{PROJECT}.pellworth.sales.order_lines`")
print("The agent knocks at the lake: " + ("IT IS OPEN, and it should not be" if closed else "no entry"))
SEEN = tables()
if mode == "with":
    found = look_up(ACCESS) or sys.exit("The catalog gave the agent nothing. Run meaning.py, wait two minutes, and try again")
    SEEN += f"\nWhat the company's catalog says about these tables:\n{found}\n"

if len(sys.argv) == 3:
    r = answer(sys.argv[2])
    sys.exit(f"Answer: {r['said']}\nQuery:  {r['sql']}" if r["said"] is not None else f"I cannot answer that: {r['why']}")

with ThreadPoolExecutor(4) as pool:
    right = list(pool.map(lambda k: rows(k[1])[0]["a"] if k[1] else None, KEY))
    answers = list(pool.map(lambda k: answer(k[0]), KEY))
for n, ((question, _), r, a) in enumerate(zip(KEY, right, answers), 1):
    if a["said"] is None:
        a["mark"] = "right" if r is None else "said no"
    else:
        a["mark"] = "right" if r is not None and same(a["said"], r) else "WRONG"
    print(f"\n{n:>2}. {question}\n    {a['mark']:<8} {a['said'] if a['said'] is not None else 'cannot answer: ' + a['why'][:150]}"
          + (f"   (the key says {'these tables cannot tell' if r is None else r})" if a["mark"] == "WRONG" else ""))

late = datetime.date.today() >= datetime.date(2027, 1, 1)  # Google's price doubles on 1 January 2027
dollars = sum(a["sent"] * (1.5 if late else 0.75) + a["written"] * (7.5 if late else 3.75) for a in answers) / 1e6
count = {m: sum(a["mark"] == m for a in answers) for m in ("right", "said no", "WRONG")}
print(f"\n{mode} the catalog: {count['right']} of 12 right, {count['said no']} times it said no, {count['WRONG']} wrong answers that look right"
      f"\nGemini cost {dollars * 100:.1f} US cents")
try:
    log = json.loads((HERE / "agent.json").read_text())
except (OSError, ValueError):
    log = {}
log[mode] = {**count, "cents": round(dollars * 100, 2), "door_closed": not closed, "answers": answers}
(HERE / "agent.json").write_text(json.dumps(log, indent=2) + "\n")
