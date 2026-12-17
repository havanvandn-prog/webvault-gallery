# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM (35 ứng viên) ===
    ("vn", "pethealth", "Hệ Thống Bệnh Viện Thú Y PetHealth", "https://pethealth.vn/", "Toàn quốc (HN, HCM, HP...)"),
    ("vn", "petcare", "Bệnh Viện Thú Y Petcare", "https://petcare.vn/", "TP.HCM & Vũng Tàu"),
    ("vn", "2vet", "Hệ Thống Bệnh Viện Thú Y 2Vet", "https://2vet.vn/", "Hà Nội & TP.HCM"),
    ("vn", "samyang", "Bệnh Viện Thú Y Samyang", "https://samyanganimalclinic.com.vn/", "Hà Nội & TP.HCM"),
    ("vn", "tropicpet", "Hệ Thống Bệnh Viện Thú Y Tropicpet", "https://tropicpet.vn/", "Hà Nội"),
    ("vn", "anipet", "Bệnh Viện Thú Y AniPet", "https://benhvienthuyanipet.com/", "TP.HCM"),
    ("vn", "procare", "Bệnh Viện Thú Y Procare", "https://thuyprocare.com/", "TP.HCM"),
    ("vn", "petone", "Bệnh Viện Thú Y Pet One Center", "https://benhvienpetone.vn/", "Hà Nội"),
    ("vn", "solpet", "Bệnh Viện Thú Y Solpet", "https://solpet.vn/", "Hà Nội"),
    ("vn", "pet5h", "Hệ Thống Bệnh Viện Thú Y Pet5H", "https://pet5h.vn/", "Hà Nội"),
    ("vn", "cobipet", "Bệnh Viện Thú Y Cobi Pet Hospital", "https://cobipet.com/", "TP.HCM"),
    ("vn", "saigonpet", "Phòng Khám Thú Y Saigon Pet Clinic", "https://saigonpet.com/", "TP.HCM"),
    ("vn", "thithi", "Phòng Khám Thú Y Thi Thi Pet", "https://thuythithi.com/", "TP.HCM"),
    ("vn", "mypetclinic", "Bệnh Viện Thú Y My Pet Clinic", "https://mypetclinic.vn/", "Đà Nẵng"),
    ("vn", "thuydanang", "Bệnh Viện Thú Y 24h Đà Nẵng", "https://thuydanang.vn/", "Đà Nẵng"),
    ("vn", "vvet", "Phòng Khám Thú Y VVET", "https://vvet.vn/", "Đà Nẵng"),
    ("vn", "baominhchau", "Bệnh Viện Thú Y Bảo Minh Châu", "https://baominhchau.net/", "Cần Thơ"),
    ("vn", "bvtyhungvuong", "Bệnh Viện Thú Y Hùng Vương", "https://bvtyhungvuong.com/", "TP.HCM"),
    ("vn", "hungvuonghp", "Bệnh Viện Thú Y Hùng Vương HP", "https://hungvuonganimalhospital.com/", "Hải Phòng"),
    ("vn", "eravet", "Bệnh Viện Thú Y Eravet", "https://eravet.vn/", "Hải Phòng"),
    ("vn", "petvet", "Phòng Khám Thú Y PetVet", "https://petvet.vn/", "Việt Nam"),
    ("vn", "vetcenter", "Bệnh Viện Thú Y Vetcenter", "https://vetcenter.vn/", "Việt Nam"),
    ("vn", "goldpet", "Phòng Khám Thú Y GoldPet", "https://goldpet.vn/", "TP.HCM"),
    ("vn", "govet", "Phòng Khám Thú Y Go Vet", "https://phongkhamthuygovet.com/", "TP.HCM"),
    ("vn", "npet", "Bệnh Viện Thú Y NPet", "https://npet.com.vn/", "Việt Nam"),
    ("vn", "tenlua", "Phòng Khám Thú Y Tên Lửa", "https://phongkhamthuytenlua.vn/", "TP.HCM"),
    ("vn", "thuyhanoi", "Bệnh Viện Thú Y Hà Nội", "https://benhvienthuyhanoi.com/", "Hà Nội"),
    ("vn", "petshare", "Bệnh Viện Thú Y Pet Share", "https://petshare.vn/", "Hà Nội"),
    ("vn", "cauvongvet", "Phòng Khám Thú Y Cầu Vồng", "https://cauvongvet.com.vn/", "Việt Nam"),
    ("vn", "thuy215", "Bệnh Viện Thú Y 215", "https://benhvienthuy215.com/", "TP.HCM"),
    ("vn", "sacomvet", "Phòng Khám Thú Y Sacomvet", "https://sacomvet.com/", "TP.HCM"),
    ("vn", "drvet", "Phòng Khám Thú Y Dr.Vet", "https://thuydrvet.com/", "Việt Nam"),
    ("vn", "petties", "Nền Tảng Thú Y Petties", "https://petties.vn/", "Việt Nam"),
    ("vn", "asvelis", "Bệnh Viện Thú Y Asvelis", "https://asvelis.com/", "TP.HCM"),
    ("vn", "ggpet", "Thú Y Đà Nẵng GG PET", "https://ggpet.online/", "Đà Nẵng"),

    # === QUỐC TẾ (15 ứng viên) ===
    ("intl", "bondvet", "Bond Vet", "https://bondvet.com/", "Hoa Kỳ"),
    ("intl", "smalldoorvet", "Small Door Veterinary", "https://www.smalldoorvet.com/", "Hoa Kỳ"),
    ("intl", "modernanimal", "Modern Animal", "https://www.modernanimal.com/", "Hoa Kỳ"),
    ("intl", "splootvets", "Sploot Veterinary Care", "https://www.splootvets.com/", "Hoa Kỳ"),
    ("intl", "goodvets", "GoodVets", "https://www.goodvets.com/", "Hoa Kỳ"),
    ("intl", "petfolk", "Petfolk", "https://petfolk.com/", "Hoa Kỳ"),
    ("intl", "heartandpaw", "Heart + Paw", "https://heartandpaw.com/", "Hoa Kỳ"),
    ("intl", "junovet", "Juno Vet", "https://www.junovet.com/", "Canada"),
    ("intl", "cityvet", "CityVet", "https://www.cityvet.com/", "Hoa Kỳ"),
    ("intl", "veg", "Veterinary Emergency Group (VEG)", "https://veterinaryemergencygroup.com/", "Hoa Kỳ"),
    ("intl", "medvet", "MedVet", "https://www.medvet.com/", "Hoa Kỳ"),
    ("intl", "vetwest", "Vetwest Animal Hospitals", "https://www.vetwest.com.au/", "Úc"),
    ("intl", "creaturecomforts", "Creature Comforts", "https://www.creaturecomforts.co.uk/", "Anh"),
    ("intl", "dutch", "Dutch Online Vet", "https://www.dutch.com/", "Hoa Kỳ"),
    ("intl", "urbananimal", "Urban Animal", "https://www.urbananimalnw.com/", "Hoa Kỳ"),
]

def run_one(item):
    region, slug, name, url, loc = item
    res = audit_candidate_quick(url, timeout=12)
    return {
        "region": region,
        "slug": slug,
        "name": name,
        "url": url,
        "location": loc,
        "audit": res
    }

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(run_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        results.append(fut.result())

# Preserve original order
order = {c[1]: i for i, c in enumerate(CANDIDATES)}
results.sort(key=lambda x: order[x["slug"]])

out_path = os.path.join("_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_phong_kham_thu_y_30.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

vn_pass = [r for r in results if r["region"] == "vn" and r["audit"].get("ok")]
intl_pass = [r for r in results if r["region"] == "intl" and r["audit"].get("ok")]
print(f"=== AUDIT SUMMARY: VN PASS={len(vn_pass)}/35 | INTL PASS={len(intl_pass)}/15 ===")
for r in results:
    a = r["audit"]
    status = "PASS" if a.get("ok") else "FAIL"
    score = a.get("score", a.get("cro_score", ""))
    reason = a.get("reason", "")
    ms = a.get("load_ms", a.get("elapsed_ms", ""))
    flags = a.get("red_flags", a.get("flags", []))
    print(f"[{r['region'].upper():4s}] {status:4s} | {r['slug']:16s} | score={str(score):4s} | ms={str(ms):5s} | {r['url']} | {reason} {flags if flags else ''}")
