# -*- coding: utf-8 -*-
import os, sys, json, re
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === US / CANADA MODERN & BOUTIQUE VETS ===
    ("US", "Small Door Vet", "https://www.smalldoorvet.com/"),
    ("US", "Modern Animal", "https://www.modernanimal.com/"),
    ("US", "Modern Love Vet", "https://www.modernlovevet.com/"),
    ("US", "GoodVets", "https://www.goodvets.com/"),
    ("US", "Dr. Treat", "https://www.drtreat.com/"),
    ("US", "BetterVet", "https://www.bettervet.com/"),
    ("US", "Pawp", "https://pawp.com/"),
    ("CA", "Vetster", "https://vetster.com/"),
    ("US", "Urban Animal", "https://www.urbananimalnw.com/"),
    ("US", "Lincoln Hills Vet", "https://lincolnhillsvet.com/"),
    ("US", "Vetopia Animal Health", "https://www.vetopiaanimalhealth.com/"),
    ("US", "Pet Dominion", "https://www.petdominion.com/"),
    ("US", "Heart of Chelsea Vet", "https://heartofchelsea.com/"),
    ("US", "BluePearl Pet Hospital", "https://bluepearlvet.com/"),
    ("US", "VCA Animal Hospitals", "https://vcahospitals.com/"),
    ("US", "Thrive Pet Healthcare", "https://www.thrivepetcare.com/"),
    ("US", "VetTriage", "https://www.vettriage.com/"),
    ("US", "Sploot (skip-dup check)", "https://www.pawsveterinary.com/"),
    ("US", "Case Veterinary", "https://www.casevet.com/"),
    ("US", "Indigo Vet", "https://www.indigovet.com/"),
    ("US", "Pumpkin Pet Care", "https://www.pumpkin.care/"),
    ("US", "Fetch Pet", "https://www.fetchpet.com/"),

    # === UK / EUROPE MODERN VETS ===
    ("UK", "Creature Comforts UK", "https://www.creaturecomforts.co.uk/"),
    ("UK", "Joii Pet Care", "https://joiipetcare.com/"),
    ("EU", "FirstVet", "https://firstvet.com/uk"),
    ("EU", "AniCura Group", "https://www.anicuragroup.com/"),
    ("UK", "Medivet UK", "https://www.medivetgroup.com/"),
    ("UK", "Vets4Pets UK", "https://www.vets4pets.com/"),
    ("UK", "Animal Trust UK", "https://www.animaltrust.org.uk/"),
    ("UK", "London Vet Clinic", "https://www.londonvetclinic.co.uk/"),
    ("UK", "The Vet UK", "https://www.thevet.co.uk/"),
    ("UK", "PDSA UK", "https://www.pdsa.org.uk/"),

    # === AUSTRALIA / NZ / SINGAPORE ===
    ("AU", "Greencross Vets AU", "https://www.greencrossvets.com.au/"),
    ("AU", "Sydney Animal Hospitals", "https://www.sydneyanimalhospitals.com.au/"),
    ("AU", "SASH Vets AU", "https://sashvets.com/"),
    ("AU", "VetWest AU", "https://www.vetwest.com.au/"),
    ("NZ", "Pet Doctors NZ", "https://www.petdoctors.co.nz/"),
    ("SG", "Mount Pleasant Vet SG", "https://www.mountpleasant.com.sg/"),
]

def has_orange_signal(url):
    try:
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        hexes = set(re.findall(r'#([0-9a-fA-F]{6})\b', r.text))
        hits = 0
        for h in hexes:
            rv, gv, bv = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            if rv >= 190 and 60 <= gv <= 185 and bv <= 110 and (rv - bv) >= 90:
                hits += 1
        return hits
    except Exception:
        return 0

def check_one(item):
    country, name, url = item
    res = audit_candidate_quick(url, timeout=10)
    res["country"] = country
    res["label"] = name
    res["orange_hex_hits"] = has_orange_signal(res["final_url"]) if res["is_healthy"] else 0
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    for fut in as_completed([ex.submit(check_one, c) for c in CANDIDATES]):
        results.append(fut.result())

results.sort(key=lambda x: (not x["is_healthy"], -x["quick_score"], -x["orange_hex_hits"]))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_thu_y_intl_extra_quick.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

ok_list = [r for r in results if r["is_healthy"]]
print(f"=== INTL EXTRA AUDIT: {len(ok_list)}/{len(results)} HEALTHY ===")
for r in results:
    status = "OK" if r["is_healthy"] else f"FAIL({r['reason'][:30]})"
    print(f"  [{r['country']:2s}] [{status:12s}] score={r['quick_score']:3d} | orange={r['orange_hex_hits']:2d} | {r['load_time_s']:4.1f}s | {r['label']:24s} | {r['final_url']}")
