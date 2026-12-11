# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === NHÓM VN 1: SÀN & NỀN TẢNG ĐẶT ĐỒ ĂN TRỰC TUYẾN ===
    {"group": "VN-Platform", "name": "GrabFood Việt Nam", "url": "https://food.grab.com/vn/vi/"},
    {"group": "VN-Platform", "name": "ShopeeFood Việt Nam", "url": "https://shopeefood.vn/"},
    {"group": "VN-Platform", "name": "G-Delivery (Golden Gate)", "url": "https://gdelivery.vn/"},
    {"group": "VN-Platform", "name": "Capichi Delivery", "url": "https://order.capichiapp.com/"},
    {"group": "VN-Platform", "name": "Loship Việt Nam", "url": "https://loship.vn/"},
    {"group": "VN-Platform", "name": "BeFood (Be)", "url": "https://be.com.vn/dich-vu/befood/"},

    # === NHÓM VN 2: CHUỖI PIZZA, GÀ RÁN & FAST FOOD ĐẶT ONLINE ===
    {"group": "VN-QSR", "name": "Pizza 4P's Delivery", "url": "https://delivery.pizza4ps.com/"},
    {"group": "VN-QSR", "name": "Domino's Pizza VN", "url": "https://dominos.vn/"},
    {"group": "VN-QSR", "name": "The Pizza Company VN", "url": "https://thepizzacompany.vn/"},
    {"group": "VN-QSR", "name": "Pizza Hut VN", "url": "https://pizzahut.vn/"},
    {"group": "VN-QSR", "name": "KFC Việt Nam", "url": "https://kfcvietnam.com.vn/"},
    {"group": "VN-QSR", "name": "Jollibee Việt Nam", "url": "https://jollibee.com.vn/"},
    {"group": "VN-QSR", "name": "Lotteria Việt Nam", "url": "https://www.lotteria.vn/"},
    {"group": "VN-QSR", "name": "Popeyes Việt Nam", "url": "https://popeyes.vn/"},
    {"group": "VN-QSR", "name": "Burger King Việt Nam", "url": "https://burgerking.vn/"},
    {"group": "VN-QSR", "name": "Al Fresco's Việt Nam", "url": "https://alfrescos.com.vn/"},
    {"group": "VN-QSR", "name": "Texas Chicken VN", "url": "https://texaschickenvn.com/"},
    {"group": "VN-QSR", "name": "Bonchon Chicken VN", "url": "https://bonchon.com.vn/"},
    {"group": "VN-QSR", "name": "McDonald's Việt Nam", "url": "https://mcdonalds.vn/"},
    {"group": "VN-QSR", "name": "Cowboy Jack's VN", "url": "https://cowboyjacks.com.vn/"},

    # === NHÓM VN 3: ĐẶT ĐỒ ĂN HEALTHY, EAT CLEAN & SALAD GIAO TẬN NƠI ===
    {"group": "VN-Healthy", "name": "Fitfood Vietnam", "url": "https://fitfood.vn/"},
    {"group": "VN-Healthy", "name": "I'm Salad", "url": "https://iamsalad.com/"},
    {"group": "VN-Healthy", "name": "Lala Salad", "url": "https://lalasalad.com/"},
    {"group": "VN-Healthy", "name": "Poke Saigon", "url": "https://pokesaigon.vn/"},
    {"group": "VN-Healthy", "name": "Mr.Eco Healthy Food", "url": "https://mrecohealthy.com/"},
    {"group": "VN-Healthy", "name": "Healthy Eating VN", "url": "https://healthyeating.shop/"},
    {"group": "VN-Healthy", "name": "Soumaki Healthy", "url": "https://soumaki.com.vn/"},

    # === NHÓM VN 4: ĐẶT SUSHI, HẢI SẢN, CƠM, LẨU & BÁNH GIAO TẬN NƠI ===
    {"group": "VN-Specialty", "name": "Tokyo Deli Home", "url": "https://tokyodelihome.com.vn/"},
    {"group": "VN-Specialty", "name": "Let's Sushi", "url": "https://letsushi.vn/"},
    {"group": "VN-Specialty", "name": "Sushi Go", "url": "https://sushigo.vn/"},
    {"group": "VN-Specialty", "name": "Vua Cua", "url": "https://vuacua.vn/"},
    {"group": "VN-Specialty", "name": "Đảo Hải Sản", "url": "https://daohaisan.vn/"},
    {"group": "VN-Specialty", "name": "Hải Sản Hoàng Gia", "url": "https://haisanhoanggia.com/"},
    {"group": "VN-Specialty", "name": "Cơm Tấm Phúc Lộc Thọ", "url": "https://comtamphucloctho.vn/"},
    {"group": "VN-Specialty", "name": "Bếp Hoa", "url": "https://bephoa.vn/"},
    {"group": "VN-Specialty", "name": "Gofood", "url": "https://gofood.vn/"},
    {"group": "VN-Specialty", "name": "Bánh Mì Huynh Hoa", "url": "https://banhmihuynhhoa.vn/"},
    {"group": "VN-Specialty", "name": "The Coffee House", "url": "https://thecoffeehouse.com/"},
    {"group": "VN-Specialty", "name": "Phúc Long Coffee & Tea", "url": "https://phuclong.com.vn/"},
    {"group": "VN-Specialty", "name": "Tous les Jours VN", "url": "https://www.tlj.com.vn/"},
    {"group": "VN-Specialty", "name": "Savouré Bakery", "url": "https://savourebakery.com/"},

    # === NHÓM QUỐC TẾ: CHUẨN UI/UX & CRO ĐẶT ĐỒ ĂN TOÀN CẦU ===
    {"group": "Global-Platform", "name": "Wolt", "url": "https://wolt.com/en"},
    {"group": "Global-Platform", "name": "Uber Eats", "url": "https://www.ubereats.com/"},
    {"group": "Global-Platform", "name": "DoorDash", "url": "https://www.doordash.com/"},
    {"group": "Global-Platform", "name": "Deliveroo", "url": "https://deliveroo.co.uk/"},
    {"group": "Global-Platform", "name": "Glovo", "url": "https://glovoapp.com/"},
    {"group": "Global-QSR", "name": "Sweetgreen", "url": "https://www.sweetgreen.com/"},
    {"group": "Global-QSR", "name": "Chipotle", "url": "https://www.chipotle.com/"},
    {"group": "Global-QSR", "name": "CAVA", "url": "https://cava.com/"},
    {"group": "Global-QSR", "name": "Shake Shack", "url": "https://shakeshack.com/"},
    {"group": "Global-QSR", "name": "Wingstop", "url": "https://www.wingstop.com/"},
    {"group": "Global-QSR", "name": "Nando's UK", "url": "https://www.nandos.co.uk/"},
    {"group": "Global-QSR", "name": "Panda Express", "url": "https://www.pandaexpress.com/"},
    {"group": "Global-QSR", "name": "Dig Inn", "url": "https://www.diginn.com/"},
    {"group": "Global-MealKit", "name": "HelloFresh", "url": "https://www.hellofresh.com/"},
    {"group": "Global-MealKit", "name": "Factor75", "url": "https://www.factor75.com/"},
    {"group": "Global-MealKit", "name": "CookUnity", "url": "https://www.cookunity.com/"},
    {"group": "Global-MealKit", "name": "Hungryroot", "url": "https://www.hungryroot.com/"},
    {"group": "Global-MealKit", "name": "Daily Harvest", "url": "https://www.daily-harvest.com/"},
    {"group": "Global-MealKit", "name": "Goldbelly", "url": "https://www.goldbelly.com/"},
    {"group": "Global-MealKit", "name": "Blue Apron", "url": "https://www.blueapron.com/"},
]

def run_one(c):
    res = audit_candidate_quick(c["url"], timeout=10)
    res["group"] = c["group"]
    res["name"] = c["name"]
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(run_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        r = fut.result()
        results.append(r)

results.sort(key=lambda x: (x["group"].startswith("Global"), -x.get("quick_score", 0), x.get("load_time_s", 99)))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "dat_do_an_quick_audit.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

passed = [r for r in results if r.get("ok")]
failed = [r for r in results if not r.get("ok")]
print(f"Total: {len(results)} | Passed: {len(passed)} | Failed: {len(failed)}")
print("\n=== PASSED ===")
for r in passed:
    print(f"[{r['group']:15}] {r['quick_score']:4.1f} | {r['load_time_s']:4.2f}s | {r['name']} -> {r.get('final_url', r['url'])}")
print("\n=== FAILED ===")
for r in failed:
    print(f"[{r['group']:15}] {r['name']} ({r['url']}) -> {r.get('reason')}")
