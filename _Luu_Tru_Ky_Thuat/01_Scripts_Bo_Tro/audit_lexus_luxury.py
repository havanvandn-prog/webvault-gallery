# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.append(SKILL_SCRIPTS)

from capture_engine import audit_candidate_quick

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "lexus_luxury_quick_audit.json")

CANDIDATES = [
    # GROUP 1: LEXUS VIET NAM
    ("lx_lexus_vn", "Lexus Việt Nam Chính Hãng", "https://www.lexus.com.vn/", "lexus-vn"),
    ("lx_lexus_hanoi", "Lexus Thăng Long Hà Nội", "https://lexus-hanoi.vn/", "lexus-vn"),
    ("lx_lexus_sgcenter", "Lexus Sài Gòn Center", "https://lexussaigoncenter.vn/", "lexus-vn"),
    ("lx_lexus_centersg", "Lexus Center Sài Gòn", "https://lexuscentersaigon.com/", "lexus-vn"),
    ("lx_lexus_centralsg", "Lexus Central Saigon", "https://lexuscentralsaigon.com.vn/", "lexus-vn"),
    ("lx_lexuscar_vn", "Lexus Car Việt Nam", "https://lexuscar.vn/", "lexus-vn"),
    ("lx_xelexus_netvn", "Xe Lexus Việt Nam", "https://xelexus.net.vn/", "lexus-vn"),
    ("lx_lexus_phamhung", "Lexus Phạm Hùng Hà Nội", "https://lexusphamhung.vn/", "lexus-vn"),
    ("lx_lexus_mienbac_dash", "Lexus Miền Bắc", "https://lexus-mienbac.vn/", "lexus-vn"),
    ("lx_lexus_mienbac", "Lexus Miền Bắc Official", "https://lexusmienbac.vn/", "lexus-vn"),
    ("lx_lexushcm_com", "Lexus TP.HCM", "https://lexushcm.com/", "lexus-vn"),
    ("lx_lexus_mydinh", "Lexus Mỹ Đình", "https://lexus-mydinh.com.vn/", "lexus-vn"),
    ("lx_lexus_hcm_comvn", "Lexus HCM Official", "https://lexus-hcm.com.vn/", "lexus-vn"),

    # GROUP 2: MERCEDES-BENZ VIET NAM
    ("lx_mb_vn", "Mercedes-Benz Việt Nam", "https://www.mercedes-benz.com.vn/", "mercedes-vn"),
    ("lx_mb_vietnamstar", "Mercedes-Benz Vietnam Star", "https://mercedes-vietnamstar.com.vn/", "mercedes-vn"),
    ("lx_mb_vnstar_vn", "Mercedes Vietnam Star VN", "https://mercedesvietnamstar.vn/", "mercedes-vn"),
    ("lx_mb_haxaco", "Mercedes-Benz Haxaco", "https://mercedes-haxaco.com/", "mercedes-vn"),
    ("lx_mb_giaxe_haxaco", "Giá Xe Mercedes Haxaco", "https://giaxemercedes.com.vn/", "mercedes-vn"),
    ("lx_mb_andu", "Mercedes-Benz An Du", "https://mercedesbenz-andu.com.vn/", "mercedes-vn"),
    ("lx_mb_pmh", "Mercedes-Benz Phú Mỹ Hưng", "https://mercedesphumyhung.com.vn/", "mercedes-vn"),
    ("lx_mb_danang", "Mercedes-Benz Đà Nẵng", "https://mercedesdanang.com.vn/", "mercedes-vn"),
    ("lx_mb_hanoi", "Mercedes-Benz Hà Nội", "https://mercedesbenz.hanoi.vn/", "mercedes-vn"),

    # GROUP 3: BMW & MINI VIET NAM
    ("lx_bmw_vn", "BMW Việt Nam", "https://www.bmw.vn/", "bmw-vn"),
    ("lx_bmw_vietnam_vn", "BMW Việt Nam Sales", "https://bmwvietnam.vn/", "bmw-vn"),
    ("lx_bmw_levanluong", "BMW Lê Văn Lương", "https://bmw-levanluong.com/", "bmw-vn"),
    ("lx_bmw_longbien", "BMW Long Biên", "https://bmw-longbien.com.vn/", "bmw-vn"),
    ("lx_bmw_sala", "BMW Sala Thủ Đức", "https://bmwsala.vn/", "bmw-vn"),
    ("lx_bmw_pmh", "BMW Phú Mỹ Hưng", "https://bmw-phumyhung.vn/", "bmw-vn"),
    ("lx_bmw_nguyenvantroi", "BMW Nguyễn Văn Trỗi", "https://bmwnguyenvantroi.vn/", "bmw-vn"),
    ("lx_bmw_danang", "BMW Đà Nẵng", "https://bmw-danang.vn/", "bmw-vn"),
    ("lx_bmw_hanoi_off", "BMW Hà Nội Official", "https://bmwhanoiofficial.vn/", "bmw-vn"),
    ("lx_mini_vn", "MINI Cooper Việt Nam", "https://www.minicooper.vn/", "bmw-vn"),

    # GROUP 4: VOLVO, AUDI, PORSCHE, LAND ROVER, MASERATI VIET NAM
    ("lx_volvo_vn", "Volvo Car Việt Nam", "https://volvocars.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_saigon", "Volvo Car Sài Gòn", "https://volvocars-saigon.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_dongsg_vn", "Volvo Car Đông Sài Gòn", "https://volvocardongsaigon.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_dongsg_com", "Volvo Đông Sài Gòn", "https://volvocarsdongsaigon.com/", "volvo-audi-porsche-vn"),
    ("lx_volvo_hanoi_dash", "Volvo Hà Nội", "https://volvo-hanoi.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_car_hanoi", "Volvo Car Hà Nội", "https://volvocar-hanoi.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_danang", "Volvo Car Đà Nẵng", "https://volvocardanang.vn/", "volvo-audi-porsche-vn"),
    ("lx_volvo_vietnam", "Volvo Việt Nam Sales", "https://volvo-vietnam.vn/", "volvo-audi-porsche-vn"),
    ("lx_audi_vn", "Audi Việt Nam", "https://www.audi.vn/", "volvo-audi-porsche-vn"),
    ("lx_audi_hanoi", "Audi Hà Nội", "https://audi-hanoi.vn/", "volvo-audi-porsche-vn"),
    ("lx_audi_hcmc", "Audi Hồ Chí Minh", "https://audi-hcmc.vn/", "volvo-audi-porsche-vn"),
    ("lx_audi_danang", "Audi Đà Nẵng", "https://audi-danang.vn/", "volvo-audi-porsche-vn"),
    ("lx_audi_giaxe", "Giá Xe Audi Việt Nam", "https://giaxe-audi.com/", "volvo-audi-porsche-vn"),
    ("lx_porsche_vn", "Porsche Việt Nam", "https://porsche-vietnam.vn/", "volvo-audi-porsche-vn"),
    ("lx_landrover_vn", "Land Rover Việt Nam", "https://www.landrover-vn.com/", "volvo-audi-porsche-vn"),
    ("lx_maserati_vn", "Maserati Việt Nam", "https://maserativietnam.com/", "volvo-audi-porsche-vn"),

    # GROUP 5: INTERNATIONAL LUXURY AUTO & LEXUS CRO BENCHMARKS
    ("lx_int_lexus_sg", "Lexus Singapore", "https://www.lexus.com.sg/", "quoc-te-luxury"),
    ("lx_int_lexus_au", "Lexus Australia", "https://www.lexus.com.au/", "quoc-te-luxury"),
    ("lx_int_lexus_uk", "Lexus UK", "https://www.lexus.co.uk/", "quoc-te-luxury"),
    ("lx_int_lexus_us", "Lexus USA", "https://www.lexus.com/", "quoc-te-luxury"),
    ("lx_int_parkplace", "Park Place Luxury Dealerships", "https://www.parkplace.com/", "quoc-te-luxury"),
    ("lx_int_sewell", "Sewell Automotive Luxury", "https://www.sewell.com/", "quoc-te-luxury"),
    ("lx_int_sytner", "Sytner Group UK Luxury", "https://www.sytner.co.uk/", "quoc-te-luxury"),
    ("lx_int_polestar", "Polestar Digital Showroom", "https://www.polestar.com/us/", "quoc-te-luxury"),
    ("lx_int_genesis", "Genesis Luxury Motor", "https://www.genesis.com/us/en/", "quoc-te-luxury"),
    ("lx_int_lucid", "Lucid Motors Luxury EV", "https://www.lucidmotors.com/", "quoc-te-luxury"),
    ("lx_int_volvo_us", "Volvo Cars US", "https://www.volvocars.com/us/", "quoc-te-luxury"),
    ("lx_int_rivian", "Rivian Digital Showroom", "https://rivian.com/", "quoc-te-luxury"),
    ("lx_int_porsche_us", "Porsche USA", "https://www.porsche.com/usa/", "quoc-te-luxury"),
    ("lx_int_fletcherjones", "Fletcher Jones Luxury", "https://www.fletcherjones.com/", "quoc-te-luxury"),
]

def run_one(item):
    slug, name, url, tag = item
    res = audit_candidate_quick(url, timeout=10)
    res["slug"] = slug
    res["name"] = name
    res["tag"] = tag
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = {ex.submit(run_one, c): c for c in CANDIDATES}
    for fut in as_completed(futs):
        r = fut.result()
        results.append(r)
        st = f"{r['tier']:13s} ({r['quick_score']:3d})"
        print(f"[{st}] {r['slug']:22s} | {r['load_time_s']:4.1f}s | CTA:{int(r['has_cta'])} Trust:{int(r['has_trust'])} UI:{int(r['has_modern_ui'])} | {r['url']} | {r['reason'][:35]} | flags:{r['legacy_flags']}", flush=True)

# Sort back in original order
order = {c[0]: i for i, c in enumerate(CANDIDATES)}
results.sort(key=lambda x: order[x["slug"]])

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

passed = [r for r in results if r["is_healthy"] and r["tier"] in ("PASS_HIGH", "PASS_OK")]
review = [r for r in results if r["is_healthy"] and r["tier"] == "REVIEW_LEGACY"]
failed = [r for r in results if not r["is_healthy"]]
print(f"\nSUMMARY: Total={len(results)} | PASS={len(passed)} | REVIEW={len(review)} | FAIL={len(failed)}")
