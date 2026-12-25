"""Twenty buyers want the last five pieces, at the same moment. How many are sold?"""
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shops import PIECES, SHOPS

RESULTS = Path.home() / "pellworth-data/rush.json"
BUYERS = 20
if len(sys.argv) != 3 or sys.argv[1] not in SHOPS or sys.argv[2] not in SHOPS[sys.argv[1]][1]:
    sys.exit("Use one of these:\n" + "\n".join(f"  rush.py {s} {w}" for s, (_, ways) in SHOPS.items() for w in ways))
name, way = sys.argv[1:]
try:
    shop = SHOPS[name][0]()
    shop.reset()
except Exception as e:
    sys.exit(f"I could not reach {name} ({type(e).__name__}). Run setup4.sh again, wait two minutes, and try again.\n{str(e)[:300]}")
gate = threading.Barrier(BUYERS)


def buyer(number):
    shop.ready()   # connect first, so that everybody starts together
    gate.wait(120)
    return getattr(shop, way)(number)


with ThreadPoolExecutor(BUYERS) as pool:
    started = time.time()
    outcomes = list(pool.map(buyer, range(1, BUYERS + 1)))
seconds = time.time() - started
told_yes = sum(bought for bought, _ in outcomes)
restarts = sum(tries - 1 for _, tries in outcomes)
sold, left = shop.count()
shop.close()

print(f"{name}, {way}: {getattr(shop, way).__doc__}")
print(f"  pieces on the shelf: {PIECES}")
print(f"  buyers who heard yes: {told_yes}")
print(f"  sales in the database: {sold}, pieces left: {left}")
print(f"  transactions that had to start again: {restarts}, whole rush: {seconds:.0f} s")
print("  OVERSOLD: " + str(sold - PIECES) + " people paid for nothing" if sold > PIECES else "  RIGHT: nobody paid for nothing")
try:
    results = json.loads(RESULTS.read_text())
except (OSError, ValueError):
    results = {}
results[f"{name} {way}"] = {"yes": told_yes, "sold": sold, "left": left, "restarts": restarts, "seconds": round(seconds, 1)}
RESULTS.write_text(json.dumps(results, indent=2) + "\n")
