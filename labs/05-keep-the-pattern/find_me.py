"""Plays the curious colleague: no name, no email, no key. Only the safe tables, and something they know about a person."""
import json
from collections import Counter

from safe import HERE, contacts, rows, save

table = rows("SELECT * FROM `SAFE.contacts`")
exact = "birth_date" in table[0]
clues = ("birth_date", "postcode") if exact else ("birth_decade", "region")
groups = Counter(tuple(r[c] for c in clues) for r in table)
alone = sum(n == 1 for n in groups.values())
print(f"Clues in the table: {clues[0]} and {clues[1]}")
print(f"  people who are the only one with their clues: {alone:,} of {len(table):,}")
print(f"  smallest group: {min(groups.values()):,}")

# The colleague was at a birthday party, and knows the street. That is all.
known = Counter((p["birth_date"], p["postcode"]) for p in contacts())
friend = next(p for p in contacts()[1:] if known[p["birth_date"], p["postcode"]] == 1)
mine = (friend["birth_date"], friend["postcode"]) if exact else (friend["birth_date"][:3] + "0s", friend["region"])
found = [r for r in table if tuple(r[c] for c in clues) == mine]
print(f"\nWho was born on {friend['birth_date']}, and lives in {friend['postcode']} {friend['region']}?")
if len(found) == 1:
    spent = rows(f"SELECT SUM(value_cents) AS cents, SUM(order_lines) AS n FROM `SAFE.monthly_sales` WHERE customer = '{found[0]['customer']}'")[0]
    print(f"  FOUND. One person fits. {int(spent['n']):,} order lines, ${int(spent['cents']) / 100:,.0f}, phone {found[0]['phone']}")
    print(f"  Their note says: {found[0]['notes']}")
else:
    print(f"  NOT FOUND. {len(found):,} people fit, and nothing says which one it is")

named = sum(friend["name"].lower() in r["notes"].lower() for r in table)
print(f"\nNotes that still say {friend['name']}, in capital or small letters: {named}")

big = rows("SELECT customer, ROUND(100 * SUM(value_cents) / (SELECT SUM(value_cents) FROM `SAFE.monthly_sales`), 1) AS percent "
           "FROM `SAFE.monthly_sales` GROUP BY customer ORDER BY percent DESC LIMIT 2")
print(f"\nThe biggest customer has {big[0]['percent']}% of all sales. The second one has {big[1]['percent']}%")
print("  No token hides that. Everybody at Pellworth knows who it is")

try:
    log = json.loads((HERE / "found.json").read_text())
except (OSError, ValueError):
    log = {}
log["exact" if exact else "groups"] = {"alone": alone, "smallest": min(groups.values()), "fits": len(found), "named": named}
save("found.json", log)
