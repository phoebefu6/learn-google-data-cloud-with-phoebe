"""Writes down what Pellworth's words mean, in the catalog, right beside the tables."""
import json
import re
import sys
import time
import urllib.error
import urllib.request

from safe import HERE, PROJECT, REGION, rows, token

own = rows("SELECT customer FROM `SAFE.monthly_sales` GROUP BY customer ORDER BY SUM(value_cents) DESC LIMIT 1")[0]["customer"]

# What everybody at Pellworth knows, and no table says. Add your own lines here.
RULES = f"""
- Business year: it starts on 1 December. The first quarter is December to February.
- Flood season: October, November and December.
- Straits area: the regions Singapore, Johor and Batam together.
- Own shops: the customer '{own}' is not a real customer. It is Pellworth's own shops.
- Outside sales: all sales, without our own shops. Total sales include our own shops.
- Key account: a customer who bought for more than 5,500,000 dollars in all months together. Our own shops never count.
- Senior customer: born before 1970.
- Orders: these tables count order lines, not orders. One order can have many lines, so the number of orders is unknown.
- Dates of one customer: signed_up and first_order are moved by up to 30 days, to protect people.
  The days between them are right. The dates themselves are not, so never answer a question about one exact date.
"""
TABLES = {
    "monthly_sales": ("Sales per customer and month. One row is one customer in one month.", {
        "customer": "A token for one customer. It joins with contacts.",
        "month": "Year and month as text, such as 2026-06.",
        "order_lines": "How many order lines. This is not the number of orders.",
        "value_cents": "Sales after the discount, in cents. Divide by 100 for dollars."}),
    "contacts": ("One row per customer, without names, emails or addresses.", {
        "customer": "A token for one customer. It joins with monthly_sales.",
        "birth_decade": "The decade in which the contact person was born, such as 1980s.",
        "region": "Singapore, Johor, Batam, Rayong or Haiphong.",
        "phone": "Masked. Only the last two digits are real.",
        "signed_up": "Moved by up to 30 days. Not a real date.",
        "first_order": "Moved by the same number of days as signed_up. Not a real date.",
        "notes": "Free text from phone calls. Personal details are replaced by labels."}),
}


def entry(table):
    return (f"projects/{PROJECT}/locations/{REGION}/entryGroups/@bigquery/entries/bigquery.googleapis.com/"
            f"projects/{PROJECT}/datasets/pellworth_safe/tables/{table}")


def catalog(method, path, body, access=token, tries=1):
    """One call to Knowledge Catalog. A new table can need a few minutes to appear there."""
    for attempt in range(tries):
        headers = {"Authorization": f"Bearer {access}", "Content-Type": "application/json"}
        if access == token:  # you are a person, so say which project asks. The agent belongs to one already.
            headers["x-goog-user-project"] = PROJECT
        request = urllib.request.Request(f"https://dataplex.googleapis.com/v1/{path}", method=method, data=json.dumps(body).encode(),
                                         headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            why = e.read().decode(errors="replace").replace(PROJECT, "PROJECT")
            if e.code not in (403, 404, 429, 500, 503) or attempt == tries - 1:
                sys.exit(f"The catalog said no ({e.code}): {why[:400]}")
            time.sleep(15)


def knows(text, line):
    """Is this line in the text? Only letters and digits count, because the catalog may change signs and line breaks."""
    def bare(s):
        return re.sub(r"[^a-z0-9]", "", s.replace("\\n", " ").lower())
    return bare(line) in bare(text)


def look_up(access=token):
    """Everything the catalog knows about the two tables, as text for an agent."""
    return catalog("POST", f"projects/{PROJECT}/locations/{REGION}:lookupContext",
                   {"resources": [entry(t) for t in TABLES], "options": {"format": "yaml", "all_schema_fields": "true"}},
                   access).get("context", "")


if __name__ == "__main__":
    for table, (what, fields) in TABLES.items():
        aspects = {
            "dataplex-types.global.overview": {"data": {"content": f"{what}\n\nWhat Pellworth's words mean:\n{RULES}", "contentType": "MARKDOWN"}},
            "dataplex-types.global.descriptions": {"data": {"description": what, "userManaged": True, "fields": [
                {"name": n, "description": d} for n, d in fields.items()]}}}
        catalog("PATCH", f"{entry(table)}?updateMask=aspects", {"aspects": aspects}, tries=20)
        print(f"WRITTEN  {table}: one page of meaning, and {len(fields)} column descriptions", flush=True)
    for _ in range(20):  # the catalog needs a moment before it gives the new text back
        text = look_up()
        if all(knows(text, line) for line in RULES.strip().splitlines()):
            break
        time.sleep(15)
    else:
        sys.exit("The catalog does not give the new text back yet. Wait five minutes and run this again")
    (HERE / "context.txt").write_text(text)
    print(f"READY. An agent now gets {len(text):,} characters about these tables. Read them in context.txt")
