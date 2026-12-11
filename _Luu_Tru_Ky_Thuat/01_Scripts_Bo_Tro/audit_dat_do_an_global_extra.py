# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    {"group": "Global-Platform", "name": "foodpanda", "url": "https://www.foodpanda.com/"},
    {"group": "Global-Platform", "name": "ChowNow", "url": "https://www.chownow.com/"},
    {"group": "Global-MealKit", "name": "Sakara Life", "url": "https://www.sakara.com/"},
    {"group": "Global-MealKit", "name": "Sunbasket", "url": "https://www.sunbasket.com/"},
    {"group": "Global-MealKit", "name": "Tovala", "url": "https://www.tovala.com/"},
    {"group": "Global-MealKit", "name": "Thistle", "url": "https://www.thistle.co/"},
    {"group": "Global-MealKit", "name": "Green Chef", "url": "https://www.greenchef.com/"},
    {"group": "Global-MealKit", "name": "Marley Spoon", "url": "https://marleyspoon.com/"},
    {"group": "Global-MealKit", "name": "Purple Carrot", "url": "https://www.purplecarrot.com/"},
    {"group": "Global-MealKit", "name": "EveryPlate", "url": "https://www.everyplate.com/"},
    {"group": "Global-MealKit", "name": "Freshly / Territory", "url": "https://www.territoryfoods.com/"},
    {"group": "Global-MealKit", "name": "Methodology", "url": "https://www.gomethodology.com/"},
    {"group": "Global-QSR", "name": "Five Guys", "url": "https://www.fiveguys.com/"},
    {"group": "Global-QSR", "name": "MOD Pizza", "url": "https://modpizza.com/"},
    {"group": "Global-QSR", "name": "Tender Greens", "url": "https://www.tendergreens.com/"},
    {"group": "Global-QSR", "name": "Mendocino Farms", "url": "https://www.mendocinofarms.com/"},
    {"group": "Global-QSR", "name": "Honest Burgers UK", "url": "https://www.honestburgers.co.uk/"},
    {"group": "Global-QSR", "name": "PizzaExpress UK", "url": "https://www.pizzaexpress.com/"},
]

def run_one(c):
    res = audit_candidate_quick(c["url"], timeout=6)
    res["group"] = c["group"]
    res["name"] = c["name"]
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(run_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        results.append(fut.result())

results.sort(key=lambda x: (-x.get("quick_score", 0), x.get("load_time_s", 99)))
out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "dat_do_an_global_extra_audit.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

for r in results:
    status = "PASS" if r.get("is_healthy") else "FAIL"
    print(f"{status:4} | {r['quick_score']:5.1f} | {r['load_time_s']:5.2f}s | {r['name']:22} | {r.get('final_url', r['url'])} | {r.get('reason','')}")
