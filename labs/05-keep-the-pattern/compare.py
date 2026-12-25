"""Does the copy without people still give the same answers?"""
from collections import defaultdict
from datetime import date

from safe import contacts, rows, save

# Before: the private file, together with Pellworth's own monthly report.
people = {p["customer_id"]: p for p in contacts()}
total, by_decade, months, growth = 0, defaultdict(int), defaultdict(int), defaultdict(int)
for r in rows("SELECT customer_id, month, value_cents FROM `LAKE.monthly_report`"):
    cents = int(r["value_cents"])
    total += cents
    months[r["customer_id"]] += 1
    growth[r["customer_id"]] += cents if r["month"] >= "2026-06" else -cents
    by_decade[people[r["customer_id"]]["birth_date"][:3] + "0s"] += cents
wait = [(date.fromisoformat(p["first_order"]) - date.fromisoformat(p["signed_up"])).days for p in people.values()]
before = {"total sales, in cents": total, "customers with sales": len(months),
          "customers who came back in 6 months or more": sum(n >= 6 for n in months.values()),
          "customers who bought more in the second half": sum(n > 0 for n in growth.values()),
          "days from sign-up to first order, added up": sum(wait)}
before |= {f"sales to people born in the {d}": v for d, v in sorted(by_decade.items())}

# After: only the safe tables, joined on the token.
columns = rows("SELECT * FROM `SAFE.contacts` LIMIT 1")[0]
decade = "birth_decade" if "birth_decade" in columns else "CONCAT(SUBSTR(CAST(birth_date AS STRING), 1, 3), '0s')"
one = rows("SELECT SUM(value_cents) AS total, COUNT(DISTINCT customer) AS customers "
           "FROM `SAFE.monthly_sales` JOIN `SAFE.contacts` USING (customer)")[0]
back = rows("SELECT COUNT(*) AS n FROM (SELECT customer FROM `SAFE.monthly_sales` GROUP BY customer HAVING COUNT(DISTINCT month) >= 6)")[0]
more = rows("SELECT COUNT(*) AS n FROM (SELECT customer FROM `SAFE.monthly_sales` GROUP BY customer "
            "HAVING SUM(IF(month >= '2026-06', value_cents, -value_cents)) > 0)")[0]
days = rows("SELECT SUM(DATE_DIFF(first_order, signed_up, DAY)) AS n FROM `SAFE.contacts`")[0]
after = dict(zip(before, (int(one["total"]), int(one["customers"]), int(back["n"]), int(more["n"]), int(days["n"]))))
for r in rows(f"SELECT {decade} AS decade, SUM(value_cents) AS cents FROM `SAFE.monthly_sales` JOIN `SAFE.contacts` USING (customer) "
              "GROUP BY decade ORDER BY decade"):
    after[f"sales to people born in the {r['decade']}"] = int(r["cents"])

same = 0
for name in before:
    match = before[name] == after.get(name)
    same += match
    print(f"  {'SAME ' if match else 'OTHER'}  {name:<44}{before[name]:>20,}{after.get(name, 0):>20,}")
print(f"\n{same} of {len(before)} answers are the same")
save("compared.json", {"same": same, "of": len(before)})
