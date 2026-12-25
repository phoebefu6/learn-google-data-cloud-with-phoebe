"""Invents the people behind Pellworth's 5,000 customers. The file stays in a private folder, and never enters the lake."""
import json
import os
import random
from datetime import date, timedelta

from safe import PRIVATE, rows

FIRST = "Mia Tom Aisha Daniel Priya Lucas Nora Hassan Elena Marcus Sofia Kenji Clara Omar Julia Victor Leila Peter Anita Felix".split()
LAST = "Tan Miller Rahman Costa Iyer Novak Berg Santos Keller Wong Moreau Silva Haddad Lind Carter Sato Vargas Olsen Fischer Grant".split()
AREAS = {"Singapore": 1, "Johor": 2, "Batam": 3, "Rayong": 4, "Haiphong": 5}
dice = random.Random(417)


def person():
    return f"{dice.choice(FIRST)} {dice.choice(LAST)}"


def phone():
    return f"+1 {dice.choice((212, 206, 312, 415, 617, 713))}-555-01{dice.randrange(100):02d}"


def note(me):
    """What somebody typed after a call. 'planted' remembers the personal details, so that we can count what stays."""
    other, number, mail = person(), phone(), f"{me['email'].split('@')[0]}@example.org"
    kind = dice.randrange(6)
    if kind == 0:
        return f"Called about part PW-{dice.randrange(1, 2000):04d}. Please ring back on {number} and ask for {other}.", [("phone", number), ("name", other)]
    if kind == 1:
        return f"Wants invoices at {mail} from now on.", [("email", mail)]
    if kind == 2:
        return f"spoke to {me['name'].lower()}, box arrived broken, send a new one", [("name in small letters", me["name"].lower())]
    if kind == 3:
        return f"Same person as {me['customer_id']}? {other} says they are married.", [("customer number", me["customer_id"]), ("name", other)]
    if kind == 4:
        return f"{other} picked up the order on Friday and paid in cash.", [("name", other)]
    return "Asked for a discount on filters. Told them to order more than ten.", []


lake = rows("SELECT customer_id, ANY_VALUE(region) AS region, MIN(DATE(ordered_at)) AS first_order "
            "FROM `LAKE.order_lines` JOIN `LAKE.customers` USING (customer_id) GROUP BY customer_id ORDER BY customer_id")
people = []
for c in lake:
    me = {"customer_id": c["customer_id"], "name": person()}
    me["email"] = f"{me['name'].lower().replace(' ', '.')}{dice.randrange(1000)}@example.com"
    me["phone"] = phone()
    me["birth_date"] = str(date(1955, 1, 1) + timedelta(days=dice.randrange(51 * 365)))
    me["postcode"] = f"{AREAS[c['region']]}{dice.randrange(400):04d}"
    me["region"], me["first_order"] = c["region"], c["first_order"]
    me["signed_up"] = str(date.fromisoformat(c["first_order"]) - timedelta(days=dice.randrange(60)))
    me["notes"], me["planted"] = note(me)
    people.append(me)

PRIVATE.parent.mkdir(mode=0o700, exist_ok=True)
with open(os.open(PRIVATE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
    f.writelines(json.dumps(p) + "\n" for p in people)
print(f"MADE {len(people):,} invented people. Three of them:")
for p in people[:3]:
    print(f"  {p['name']}, born {p['birth_date']}, {p['postcode']} {p['region']}, {p['phone']}\n    note: {p['notes']}")
