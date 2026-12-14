# -*- coding: utf-8 -*-
import os, sys, json, re, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM ===
    ("VN", "PetHealth", "https://pethealth.vn/"),
    ("VN", "PetCare", "https://petcare.vn/"),
    ("VN", "2Vet", "https://2vet.vn/"),
    ("VN", "Tropicpet", "https://tropicpet.vn/"),
    ("VN", "Solpet", "https://solpet.vn/"),
    ("VN", "Pet One", "https://benhvienpetone.vn/"),
    ("VN", "NPet", "https://npet.com.vn/"),
    ("VN", "PetPro", "https://petpro.com.vn/"),
    ("VN", "VPet's", "https://vpets.vn/"),
    ("VN", "VTD Pet", "https://vtdpet.vn/"),
    ("VN", "Tini Vet", "https://tinivet.vn/"),
    ("VN", "Pet Vet Vũng Tàu", "https://petvet.vn/"),
    ("VN", "Cầu Vồng Vet", "https://cauvongvet.com.vn/"),
    ("VN", "New Pet Hospital", "https://newpethospital.vn/"),
    ("VN", "Thú Y K9", "https://phongkhamthuyk9.com/"),
    ("VN", "My Pet Clinic ĐN", "https://mypetclinic.vn/"),
    ("VN", "Gold Pet", "https://goldpet.vn/"),
    ("VN", "Govet", "https://phongkhamthuygovet.com/"),
    ("VN", "AniPet", "https://benhvienthuyanipet.com/"),
    ("VN", "Procare", "https://thuyprocare.com/"),
    ("VN", "Samyang Animal Clinic", "https://samyanganimalclinic.com.vn/"),
    ("VN", "Thi Thi Pet", "https://thuythithi.com/"),
    ("VN", "Saigon Pet Hospital", "https://saigonpet.com/"),
    ("VN", "ASVELIS Clinic", "https://asvelis.com/"),
    ("VN", "Pet Health Centre", "https://pethealthcentre.vn/"),
    ("VN", "Vetcenter", "https://vetcenter.vn/"),
    ("VN", "Hanoi Petcare", "https://hanoipetcare.vn/"),
    ("VN", "Thú Y Hùng Vương", "https://bvtyhungvuong.com/"),
    ("VN", "Thú Y Chợ Lớn", "https://phongkhamthuycholon.com/"),
    ("VN", "Thú Y Tên Lửa", "https://phongkhamthuytenlua.vn/"),
    ("VN", "Bệnh Viện Thú Y Hà Nội", "https://benhvienthuyhanoi.com/"),
    ("VN", "Bảo Minh Châu", "https://baominhchau.net/"),
    ("VN", "Pet5H FiveVet", "https://pet5h.vn/"),
    ("VN", "Thú Y Đà Nẵng", "https://thuydanang.vn/"),
    ("VN", "PetJoy", "https://petjoy.vn/"),
    ("VN", "Dream Pet", "https://dreampet.com.vn/"),
    ("VN", "Fago Pet", "https://fagopet.vn/"),
    ("VN", "Pet Service HCM", "https://petservicehcm.com/"),
    ("VN", "Pet Mart", "https://petmart.vn/"),
    ("VN", "Paddy Pet", "https://paddy.vn/"),
    ("VN", "PetHouse", "https://pethouse.com.vn/"),
    ("VN", "Bệnh viện thú y Pet24h", "https://pet24h.vn/"),

    # === QUỐC TẾ ===
    ("INTL", "Petfolk", "https://www.petfolk.com/"),
    ("INTL", "Heart + Paw", "https://www.heartandpaw.com/"),
    ("INTL", "Sploot Vets", "https://www.splootvets.com/"),
    ("INTL", "Dutch Vet", "https://www.dutch.com/"),
    ("INTL", "Pawp", "https://www.pawp.com/"),
    ("INTL", "The Vets", "https://www.thevets.com/"),
    ("INTL", "Juno Vet", "https://www.junovet.com/"),
    ("INTL", "Vetster", "https://vetster.com/"),
    ("INTL", "Bond Vet", "https://bondvet.com/"),
    ("INTL", "Small Door Vet", "https://www.smalldoorvet.com/"),
    ("INTL", "Modern Animal", "https://www.modernanimal.com/"),
    ("INTL", "GoodVets", "https://www.goodvets.com/"),
    ("INTL", "VEG Emergency", "https://www.veterinaryemergencygroup.com/"),
    ("INTL", "Felix & Fido", "https://www.felixandfido.com/"),
    ("INTL", "Truss Vet", "https://www.trussvet.com/"),
    ("INTL", "Banfield Pet Hospital", "https://www.banfield.com/"),
    ("INTL", "Vets Now UK", "https://www.vets-now.com/"),
    ("INTL", "Greencross Vets AU", "https://www.greencrossvets.com.au/"),
    ("INTL", "VES Hospital SG", "https://www.veshospital.com.sg/"),
    ("INTL", "UrgentVet", "https://urgentvet.com/"),
    ("INTL", "MedVet", "https://www.medvet.com/"),
    ("INTL", "CityVet", "https://www.cityvet.com/"),
    ("INTL", "Modern Love Vet", "https://www.modernlovevet.com/"),
    ("INTL", "Lovet", "https://lovet.com/"),
]

def has_orange_signal(url):
    try:
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        txt = r.text
        # Find hex colors in HTML/inline CSS
        hexes = set(re.findall(r'#([0-9a-fA-F]{6})\b', txt))
        orange_hits = 0
        for h in hexes:
            rv, gv, bv = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            # Orange/amber/coral/terracotta heuristic: strong R, medium G, low B
            if rv >= 190 and 60 <= gv <= 185 and bv <= 110 and (rv - bv) >= 90:
                orange_hits += 1
        return orange_hits
    except Exception:
        return 0

def check_one(item):
    region, name, url = item
    res = audit_candidate_quick(url, timeout=10)
    res["region"] = region
    res["label"] = name
    if res["is_healthy"]:
        res["orange_hex_hits"] = has_orange_signal(res["final_url"])
    else:
        res["orange_hex_hits"] = 0
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(check_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        r = fut.result()
        results.append(r)

results.sort(key=lambda x: (x["region"] != "VN", not x["is_healthy"], -x["quick_score"], -x["orange_hex_hits"]))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_thu_y_cam_quick.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"=== AUDIT COMPLETE ({len(results)} sites) ===")
for reg in ["VN", "INTL"]:
    sub = [r for r in results if r["region"] == reg]
    ok_list = [r for r in sub if r["is_healthy"]]
    print(f"\n--- {reg}: {len(ok_list)}/{len(sub)} HEALTHY ---")
    for r in sub:
        status = "OK" if r["is_healthy"] else f"FAIL({r['reason'][:35]})"
        print(f"  [{status:12}] score={r['quick_score']:3d} | orange={r['orange_hex_hits']:2d} | {r['load_time_s']:4.1f}s | {r['label']:24s} | {r['final_url']}")
