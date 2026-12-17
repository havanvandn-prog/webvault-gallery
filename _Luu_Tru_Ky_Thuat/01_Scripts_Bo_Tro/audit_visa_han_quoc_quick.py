# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM: CHUYÊN SÂU VISA HÀN QUỐC & DỊCH VỤ VISA ===
    ("VN", "VISANA", "https://visana.vn/"),
    ("VN", "Visa Global", "https://visaglobal.com.vn/"),
    ("VN", "Visa Hàn Quốc (Tự Do)", "https://visahanquoc.com.vn/"),
    ("VN", "Korea Service", "https://koreaservice.com.vn/"),
    ("VN", "Visa Hàn", "https://visahan.vn/"),
    ("VN", "VisaOne", "https://visaone.vn/"),
    ("VN", "Visa5S", "https://visa5s.com.vn/"),
    ("VN", "Visata", "https://visata.vn/"),
    ("VN", "Nhị Gia", "https://nhigia.vn/"),
    ("VN", "Tân Văn Lang", "https://tanvanlang.com/"),
    ("VN", "Visa Á Châu", "https://achau.net/"),
    ("VN", "Visa Liên Đại Dương", "https://visaliendaiduong.com/"),
    ("VN", "VisaPM", "https://visapm.com/"),
    ("VN", "Visamon", "https://visamon.com/"),
    ("VN", "Visa Nhanh", "https://visanhanh.com.vn/"),
    ("VN", "VinaVisa", "https://vinavisa.vn/"),
    ("VN", "Visa Đà Nẵng", "https://visadanang.vn/"),
    ("VN", "Visa Phương Đông", "https://visaphuongdong.com/"),
    ("VN", "May Travel", "https://maytravel.vn/"),
    ("VN", "Kali Visa", "https://kalivisa.com/"),
    ("VN", "Visa Bảo Ngọc", "https://visabaongoc.com/"),
    ("VN", "Visa 24h", "https://visa24h.vn/"),
    ("VN", "Viet Green Visa", "https://vietgreenvisa.com/"),
    ("VN", "Visa Thế Giới 24h", "https://visathegioi24h.com/"),
    ("VN", "Visa Đất Việt", "https://visadatviet.com/"),
    ("VN", "Pan American Travel", "https://pantravel.vn/"),
    ("VN", "Umove Travel", "https://umovetravel.com/"),
    ("VN", "Visa Quốc Tế", "https://visaquocte.com.vn/"),
    ("VN", "BestPrice Travel", "https://www.bestprice.vn/"),
    ("VN", "Vietnam Booking", "https://www.vietnambooking.com/"),
    ("VN", "Vietmytravel", "https://vietmytravel.com.vn/"),
    ("VN", "Du Lịch Hoàn Mỹ", "https://dulichhoanmy.com/"),
    ("VN", "Du Lịch Việt", "https://dulichviet.com.vn/"),
    ("VN", "Vietravel", "https://travel.com.vn/"),

    # === QUỐC TẾ: NỀN TẢNG VISA & IMMIGRATION HIỆN ĐẠI ===
    ("INTL", "Atlys", "https://www.atlys.com/"),
    ("INTL", "iVisa", "https://www.ivisa.com/"),
    ("INTL", "VisaHQ", "https://www.visahq.com/"),
    ("INTL", "Sherpa", "https://www.joinsherpa.com/"),
    ("INTL", "Boundless", "https://www.boundless.com/"),
    ("INTL", "Localyze", "https://www.localyze.com/"),
    ("INTL", "Natvisa", "https://www.natvisa.com/"),
    ("INTL", "Pickvisa", "https://pickvisa.com/"),
    ("INTL", "CIBTvisas", "https://cibtvisas.com/"),
    ("INTL", "Travel Visa Pro", "https://www.travelvisapro.com/"),
    ("INTL", "Visa First", "https://www.visafirst.com/"),
    ("INTL", "Envoy Global", "https://www.envoyglobal.com/"),
    ("INTL", "Fragomen", "https://www.fragomen.com/"),
    ("INTL", "SimpleCitizen", "https://www.simplecitizen.com/"),
    ("INTL", "VisaGuide.World", "https://visaguide.world/"),
    ("INTL", "Deel Immigration", "https://www.deel.com/immigration/"),
]

def check_one(item):
    region, name, url = item
    res = audit_candidate_quick(url, timeout=10)
    res["region"] = region
    res["label"] = name
    return res

results = []
with ThreadPoolExecutor(max_workers=16) as ex:
    futs = [ex.submit(check_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        results.append(fut.result())

results.sort(key=lambda x: (x["region"] != "VN", not x["is_healthy"], -x["quick_score"], x["load_time_s"]))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_visa_han_quoc_quick.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"=== AUDIT COMPLETE ({len(results)} sites) ===")
for reg in ["VN", "INTL"]:
    sub = [r for r in results if r["region"] == reg]
    ok_list = [r for r in sub if r["is_healthy"]]
    print(f"\n--- {reg}: {len(ok_list)}/{len(sub)} HEALTHY ---")
    for r in sub:
        status = "OK" if r["is_healthy"] else f"FAIL({r.get('reason','')[:35]})"
        flags = ",".join(r.get("flags", [])) if r.get("flags") else ""
        title = (r.get("title") or "")[:45]
        print(f"  [{status:14}] score={r.get('quick_score',0):3d} | {r.get('load_time_s',0):4.1f}s | {r['label']:22s} | {r['final_url']} | {flags}")
