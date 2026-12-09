#!/usr/bin/env python3
"""Apply prices read from the shop pages. Usage: python3 tools/update_prices.py '{"mac-m6-24": 39900, ...}'
Sets products[].price, checked=today, keeps a history row per product in data/price_history.tsv, then rebuilds."""
import json, os, subprocess, sys
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pj = os.path.join(ROOT, "data/products.json")
P = json.load(open(pj))
new = json.loads(sys.argv[1])
today = date.today().isoformat()
hist = os.path.join(ROOT, "data/price_history.tsv")
first = not os.path.exists(hist)
with open(hist, "a") as h:
    if first:
        h.write("date\tid\tprice\n")
    for p in P["products"]:
        if p["id"] in new and new[p["id"]]:
            old = p["price"]; p["price"] = int(new[p["id"]])
            h.write(f"{today}\t{p['id']}\t{p['price']}\n")
            print(f"{p['id']}: {old} -> {p['price']}")
P["checked"] = today
json.dump(P, open(pj, "w"), ensure_ascii=False, indent=1)
subprocess.run([sys.executable, os.path.join(ROOT, "build.py")], check=True)
