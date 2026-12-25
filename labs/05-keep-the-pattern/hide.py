"""Makes a copy of the customers without the people. Add the word 'groups' for the more careful version."""
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from safe import HERE, KEY, contacts, fill, hide, rows, save

careful = sys.argv[1:] == ["groups"]
if sys.argv[1:] and not careful:
    sys.exit("Use hide.py, or hide.py groups")
people = contacts()
if careful:  # We know every customer's own name, so we do not have to wait for a tool to recognise it.
    for p in people:
        p["notes"] = re.sub(re.escape(p["name"]), "[OWN_NAME]", p["notes"], flags=re.IGNORECASE)
key = {"kmsWrapped": {"wrappedKey": (HERE / ".locked-key").read_text().strip(), "cryptoKeyName": KEY}}

# Names and emails are not here at all. The best way to hide a column is not to send it.
COLUMNS = ["customer_id", "phone", "signed_up", "first_order", "notes"]
CONFIG = {
    "deidentifyConfig": {"recordTransformations": {"fieldTransformations": [
        # Dates move by up to 30 days. One customer's dates all move by the same number of days.
        {"fields": [{"name": "signed_up"}, {"name": "first_order"}], "primitiveTransformation": {"dateShiftConfig": {
            "lowerBoundDays": -30, "upperBoundDays": 30, "context": {"name": "shift_by"}, "cryptoKey": key}}},
        # A token: the same customer always gets the same one, so tables can still be joined.
        {"fields": [{"name": "customer_id"}], "primitiveTransformation": {"cryptoDeterministicConfig": {
            "cryptoKey": key, "surrogateInfoType": {"name": "CUSTOMER"}}}},
        # A mask: only the last two digits stay.
        {"fields": [{"name": "phone"}], "primitiveTransformation": {"characterMaskConfig": {
            "maskingCharacter": "*", "numberToMask": 13}}},
        # Free text: look for personal details, and write what kind of detail was there.
        {"fields": [{"name": "notes"}], "infoTypeTransformations": {"transformations": [
            {"primitiveTransformation": {"replaceWithInfoTypeConfig": {}}}]}},
    ]}},
    "inspectConfig": {"infoTypes": [{"name": n} for n in ("PERSON_NAME", "EMAIL_ADDRESS", "PHONE_NUMBER")],
                      # Google cannot know Pellworth's own customer numbers, so we describe them.
                      "customInfoTypes": [{"infoType": {"name": "CUSTOMER_NUMBER"}, "regex": {"pattern": "C-[0-9]{4}"}}],
                      "minLikelihood": "POSSIBLE"},
}


def cell(column, value):
    if column in ("signed_up", "first_order"):
        y, m, d = map(int, value.split("-"))
        return {"dateValue": {"year": y, "month": m, "day": d}}
    return {"stringValue": value}


def plain(value):
    if "dateValue" in value:
        d = value["dateValue"]
        return f"{d['year']:04d}-{d['month']:02d}-{d['day']:02d}"
    return value.get("stringValue", "")


safe, tokens, planted, stayed, example = [], {}, Counter(), Counter(), {}
for i in range(0, len(people), 500):  # Google allows 3,000 findings and half a megabyte in one request
    part = people[i:i + 500]
    table = {"headers": [{"name": c} for c in COLUMNS + ["shift_by"]],
             "rows": [{"values": [cell(c, p[c]) for c in COLUMNS] + [{"stringValue": p["customer_id"]}]} for p in part]}
    for p, r in zip(part, hide(table, CONFIG)["rows"], strict=True):
        new = dict(zip(COLUMNS, map(plain, r["values"])))
        tokens[p["customer_id"]] = new.pop("customer_id")
        for kind, text in p["planted"]:
            planted[kind] += 1
            if text in new["notes"]:
                stayed[kind] += 1
                example[kind] = new["notes"]
        who = {"birth_decade": p["birth_date"][:3] + "0s"} if careful else {"birth_date": p["birth_date"], "postcode": p["postcode"]}
        safe.append({"customer": tokens[p["customer_id"]], **who, "region": p["region"], **new})
    print(f"  {len(safe):,} people hidden", flush=True)

sales = [{"customer": tokens[r["customer_id"]], "month": r["month"], "order_lines": int(r["order_lines"]),
          "value_cents": int(r["value_cents"])} for r in rows("SELECT customer_id, month, order_lines, value_cents FROM `LAKE.monthly_report`")]
fill("contacts", safe, {c: "DATE" if c in ("signed_up", "first_order", "birth_date") else "STRING" for c in safe[0]})
fill("monthly_sales", sales, {"customer": "STRING", "month": "STRING", "order_lines": "INTEGER", "value_cents": "INTEGER"})
if not careful:
    (HERE / "first-copy.txt").write_text(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00"))

print("\nOne customer, as an analyst sees it now:")
for k, v in safe[1].items():
    print(f"  {k:<13}{v}")
print("\nPersonal details in the notes, and how many are still there:")
for kind, n in planted.items():
    print(f"  {kind:<22} {stayed[kind]:>5,} of {n:,}" + (f'   for example: "{example[kind]}"' if stayed[kind] else ""))
save("hidden.json", {"careful": careful, "planted": sum(planted.values()), "stayed": sum(stayed.values())})
