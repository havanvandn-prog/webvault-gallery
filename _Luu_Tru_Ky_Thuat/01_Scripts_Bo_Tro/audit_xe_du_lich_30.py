# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM (40 ứng viên) ===
    ("vn", "vielimousine", "Vie Limo — Xe Limousine Cao Cấp", "https://vielimousine.com/", "TP.HCM & Vũng Tàu"),
    ("vn", "nhieuxe", "Nhiều Xe (NhieuXe.vn) — Thuê Xe Du Lịch", "https://nhieuxe.vn/", "TP.HCM & Miền Nam"),
    ("vn", "mioto", "Mioto — Nền Tảng Thuê Xe Tự Lái & Có Tài", "https://www.mioto.vn/", "Toàn quốc"),
    ("vn", "dichung", "Đi Chung — Đặt Xe Sân Bay & Xe Du Lịch", "https://dichung.vn/", "Toàn quốc"),
    ("vn", "vexere", "Vexere — Nền Tảng Đặt Vé Xe & Thuê Xe Du Lịch", "https://vexere.com/", "Toàn quốc"),
    ("vn", "futabus", "FUTA Bus Lines (Phương Trang)", "https://futabus.vn/", "Toàn quốc"),
    ("vn", "greenleaf", "Green Leaf Vietnam — Cho Thuê Xe Doanh Nghiệp", "https://greenleafvietnam.com/", "TP.HCM & Hà Nội"),
    ("vn", "thuexelimo", "Thuê Xe Limo — Đội Xe Hạng Sang", "https://thuexelimo.vn/", "TP.HCM"),
    ("vn", "limo24h", "Limo24h — Hệ Thống Xe Limousine Hợp Đồng", "https://limo24h.vn/", "Toàn quốc"),
    ("vn", "vietnamtransport", "Vietnam Transport — Xe Du Lịch & Limousine", "https://www.vietnam-transport.com/", "Hà Nội"),
    ("vn", "asiatransport", "Asia Transport — Thuê Xe Limousine & Du Lịch", "https://www.thuexelimousinehanoi.com/", "Hà Nội"),
    ("vn", "chungxe", "Chungxe — Sàn Thuê Xe Tự Lái & Du Lịch", "https://chungxe.vn/", "Toàn quốc"),
    ("vn", "bonboncar", "BonbonCar — Thuê Xe Tự Lái Thông Minh", "https://www.bonboncar.vn/", "TP.HCM & Đà Nẵng"),
    ("vn", "sapaexpress", "Sapa Express — Xe Du Lịch & Limousine Sapa", "https://sapaexpress.com/", "Hà Nội — Sapa"),
    ("vn", "biendongcar", "Biển Đông Car — Cho Thuê Xe Du Lịch", "https://biendongcar.vn/", "TP.HCM"),
    ("vn", "greentour", "Green Tour — Cho Thuê Xe Du Lịch Miền Trung", "https://greentour.vn/", "Đà Nẵng"),
    ("vn", "ihometransfer", "iHome Transfer — Xe Du Lịch & Đưa Đón Sân Bay", "https://ihometransfer.com/", "Đà Nẵng — Hội An"),
    ("vn", "hoangkhoitravel", "Hoàng Khởi Travel — Cho Thuê Xe 16–45 Chỗ", "https://hoangkhoitravel.com/", "TP.HCM"),
    ("vn", "vyvytravel", "Vy Vy Travel — Vận Tải & Xe Du Lịch", "https://vyvytravel.vn/", "TP.HCM"),
    ("vn", "xedongduong", "Xe Đông Dương — Thuê Xe Du Lịch 7–45 Chỗ", "https://xedongduong.vn/", "Hà Nội"),
    ("vn", "vnttravel", "VNT Travel — Cho Thuê Xe Du Lịch Hà Nội", "https://vnttravel.vn/", "Hà Nội"),
    ("vn", "hungvuongtour", "Hùng Vương Tour — Cho Thuê Xe Du Lịch", "https://hungvuongtour.vn/", "Toàn quốc"),
    ("vn", "phongphulimousine", "Phong Phú Limousine — Xe Limousine Cao Cấp", "https://phongphulimousine.com/", "TP.HCM — Đà Lạt"),
    ("vn", "hoamaicar", "Hoa Mai Limousine — Xe Du Lịch Vũng Tàu", "https://hoamaicar.com/", "TP.HCM — Vũng Tàu"),
    ("vn", "datxegiare", "Đặt Xe Giá Rẻ — Xe Sân Bay & Hợp Đồng", "https://datxegiare.vn/", "Hà Nội"),
    ("vn", "thuexesaigon", "Thuê Xe Sài Gòn — Dịch Vụ Xe Du Lịch", "https://thuexegiaresaigon.com/", "TP.HCM"),
    ("vn", "xanhsm", "Xanh SM — Dịch Vụ Di Chuyển & Thuê Xe Điện", "https://www.xanhsm.com/", "Toàn quốc"),
    ("vn", "sigo", "Sigo — Ứng Dụng Thuê Xe Tự Lái Du Lịch", "https://sigo.vn/", "TP.HCM & Hà Nội"),
    ("vn", "xehopdongsaigon", "Thuê Xe Hợp Đồng Sài Gòn", "https://thuexehopdongsaigon.com/", "TP.HCM"),
    ("vn", "thuexengocminh", "Xe Ngọc Minh — Cho Thuê Xe Du Lịch Hà Nội", "https://thuexeotongocminh.com/", "Hà Nội"),
    ("vn", "thuexedonga", "Xe Đông A — Cho Thuê Xe Du Lịch 4–45 Chỗ", "https://dongatrans.com/", "Hà Nội"),
    ("vn", "thuexehuydat", "Thuê Xe Huy Đạt — Hệ Thống Xe Du Lịch", "https://thuexehuydat.com/", "Toàn quốc"),
    ("vn", "thuexemiennam", "Thuê Xe Miền Nam — Xe 4–45 Chỗ Đời Mới", "https://thuexemiennam.vn/", "TP.HCM"),
    ("vn", "xevietnam", "Xe Việt Nam — Cho Thuê Xe Du Lịch & Limousine", "https://xevietnam.com/", "Hà Nội"),
    ("vn", "hasonhaivan", "Hà Sơn Hải Vân — Vận Tải Hành Khách & Limousine", "https://hasonhaivan.com/", "Hà Nội — Lào Cai"),
    ("vn", "kumhosamco", "Kumho Samco Buslines — Xe Khách & Hợp Đồng", "https://kumhosamco.com.vn/", "TP.HCM"),
    ("vn", "thaiduonglimousine", "Thái Dương Limousine — Xe Du Lịch & Campuchia", "https://thaiduonglimousine.com/", "TP.HCM"),
    ("vn", "thuexevanan", "Xe Vạn An — Cho Thuê Xe Du Lịch Hà Nội", "https://thuexevanan.com/", "Hà Nội"),
    ("vn", "redbusvn", "redBus Việt Nam — Đặt Vé Xe Khách & Limousine", "https://www.redbus.vn/", "Toàn quốc"),
    ("vn", "tecotrip", "TecoTrip — Xe Đưa Đón Sân Bay & Du Lịch", "https://tecotrip.com/", "Toàn quốc"),

    # === QUỐC TẾ (20 ứng viên) ===
    ("intl", "charterup", "CharterUP — Charter Bus Marketplace", "https://www.charterup.com/", "Hoa Kỳ"),
    ("intl", "blacklane", "Blacklane — Global Chauffeur Service", "https://www.blacklane.com/", "Đức / Toàn cầu"),
    ("intl", "daytrip", "Daytrip — Private Car Transfers & Sightseeing", "https://daytrip.com/", "Châu Âu / Toàn cầu"),
    ("intl", "welcomepickups", "Welcome Pickups — Personalized Airport Transfers", "https://www.welcomepickups.com/", "Châu Âu / Toàn cầu"),
    ("intl", "gogocharters", "GOGO Charters — Charter Bus Rental", "https://gogocharters.com/", "Hoa Kỳ"),
    ("intl", "nationalcharterbus", "National Charter Bus — Group Bus Rental", "https://www.nationalbuscharter.com/", "Hoa Kỳ"),
    ("intl", "shofur", "Shofur — Nationwide Charter Bus Service", "https://www.shofur.com/", "Hoa Kỳ"),
    ("intl", "busdotcom", "Bus.com — Charter Bus & Group Travel", "https://www.bus.com/", "Canada & Hoa Kỳ"),
    ("intl", "zeelo", "Zeelo — Smart Bus & Shuttle Platform", "https://zeelo.co/", "Anh & Hoa Kỳ"),
    ("intl", "wheely", "Wheely — Luxury Chauffeur Service", "https://wheely.com/", "Anh / Châu Âu"),
    ("intl", "sixtride", "SIXT Ride — Chauffeur & Airport Transfers", "https://www.sixt.com/ride/", "Đức / Toàn cầu"),
    ("intl", "transfeero", "Transfeero — Private Chauffeur & Transfers", "https://www.transfeero.com/", "Châu Âu"),
    ("intl", "suntransfers", "Suntransfers — Airport & Resort Transfers", "https://www.suntransfers.com/", "Tây Ban Nha / Châu Âu"),
    ("intl", "jayride", "Jayride — Airport Transfer Comparison", "https://www.jayride.com/", "Úc / Toàn cầu"),
    ("intl", "flixbuscharter", "FlixBus Charter — Rent a Bus with Driver", "https://www.flixbus.com/bus-charter", "Đức / Châu Âu"),
    ("intl", "swoop", "Swoop — Modern Group Transportation", "https://www.swoopapp.com/", "Hoa Kỳ"),
    ("intl", "metropolitanshuttle", "Metropolitan Shuttle — Charter Bus Services", "https://www.metropolitanshuttle.com/", "Hoa Kỳ"),
    ("intl", "empirecls", "EmpireCLS — Worldwide Chauffeured Services", "https://www.empirecls.com/", "Hoa Kỳ"),
    ("intl", "murrays", "Murrays Coaches — Luxury Coach Hire", "https://www.murrays.com.au/", "Úc"),
    ("intl", "coachhire", "CoachHire.com — UK Coach & Minibus Hire", "https://www.coachhire.com/", "Anh"),
]

def run_one(item):
    region, slug, name, url, loc = item
    res = audit_candidate_quick(url, timeout=6)
    return {
        "region": region,
        "slug": slug,
        "name": name,
        "url": url,
        "location": loc,
        "audit": res
    }

print("START AUDIT", flush=True)
results = []
done_slugs = set()
ex = ThreadPoolExecutor(max_workers=20)
fut_map = {ex.submit(run_one, c): c for c in CANDIDATES}
try:
    for fut in as_completed(fut_map, timeout=22):
        c = fut_map[fut]
        try:
            r = fut.result(timeout=1)
        except Exception as e:
            r = {"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": str(e)[:80]}}
        results.append(r)
        done_slugs.add(c[1])
        print(f"DONE {len(results)}/60: {c[1]} -> {r['audit'].get('tier', 'FAIL')} ({r['audit'].get('quick_score', 0)})", flush=True)
except Exception as e:
    print(f"STOPPED EARLY: {type(e).__name__}: {e}", flush=True)

for c in CANDIDATES:
    if c[1] not in done_slugs:
        results.append({"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": "TIMEOUT > 30s"}})

order = {c[1]: i for i, c in enumerate(CANDIDATES)}
results.sort(key=lambda x: order[x["slug"]])

out_path = os.path.join("_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_xe_du_lich_30.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

vn_pass = [r for r in results if r["region"] == "vn" and r["audit"].get("is_healthy")]
intl_pass = [r for r in results if r["region"] == "intl" and r["audit"].get("is_healthy")]
print(f"=== AUDIT SUMMARY: VN PASS={len(vn_pass)}/40 | INTL PASS={len(intl_pass)}/20 ===", flush=True)
for r in results:
    a = r["audit"]
    status = a.get("tier", "FAIL") if a.get("is_healthy") else "FAIL"
    score = a.get("quick_score", 0)
    reason = a.get("reason", "")
    sec = a.get("load_time_s", "")
    flags = a.get("legacy_flags", [])
    print(f"[{r['region'].upper():4s}] {status:10s} | {r['slug']:20s} | score={str(score):3s} | {str(sec):5s}s | {r['url']} | {reason} {flags if flags else ''}", flush=True)
os._exit(0)
