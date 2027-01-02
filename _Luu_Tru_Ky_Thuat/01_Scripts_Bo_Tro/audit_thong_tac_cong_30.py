# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM (42 ứng viên) ===
    ("vn", "alothongtac", "Alo Thông Tắc — Hệ Thống Thông Tắc & Hút Bể Phốt Toàn Quốc", "https://alothongtac.com/", "Toàn quốc"),
    ("vn", "thongtaccongnet", "Hút Bể Phốt Hoàng Long — Thông Tắc Cống & Hút Bể Phốt", "https://thongtaccong.net.vn/", "Hà Nội & Miền Bắc"),
    ("vn", "thonghutbephotvn", "Môi Trường Đô Thị Số 1 (T&T) — Hút Bể Phốt & Thông Tắc", "https://thonghutbephot.vn/", "Hà Nội & Miền Bắc"),
    ("vn", "thongconghutbephot", "Trung Hiếu — Thông Cống & Hút Bể Phốt 24/7", "https://thongconghutbephot.vn/", "Hà Nội & TP.HCM"),
    ("vn", "tanphatenvico", "Tấn Phát Envico — Vệ Sinh Môi Trường Toàn Quốc", "https://tanphatenvico.com/", "Toàn quốc"),
    ("vn", "moitruonguytin247", "Môi Trường Đô Thị Gia Huy — Hút Hầm Cầu & Thông Tắc", "https://dichvumoitruonguytin247.com/", "Đà Nẵng & Miền Trung"),
    ("vn", "urenco", "URENCO Hà Nội — Môi Trường Đô Thị Hà Nội", "https://urenco.com.vn/", "Hà Nội"),
    ("vn", "moitruongdothi24h", "Môi Trường Đô Thị 24h — Hút Hầm Cầu & Thông Cống", "https://moitruongdothi-24h.com/", "TP.HCM & Toàn quốc"),
    ("vn", "huthamcauthongnghet", "Hút Hầm Cầu Thông Nghẹt — Dịch Vụ Vệ Sinh Đô Thị", "https://huthamcauthongnghet.vn/", "TP.HCM & Miền Nam"),
    ("vn", "ctymoitruongvesinh", "Công Ty Môi Trường Vệ Sinh — Hút Bể Phốt & Thông Tắc", "https://ctymoitruongvesinh.com/", "Toàn quốc"),
    ("vn", "thongcongnghetuytin", "Thông Cống Nghẹt Uy Tín — Hút Hầm Cầu Chuyên Nghiệp", "https://thongcongnghetuytin.com.vn/", "TP.HCM & Miền Nam"),
    ("vn", "thongcongnghetgiarevn", "Thông Cống Nghẹt Giá Rẻ VN — Vệ Sinh Môi Trường", "https://thongcongnghetgiarevn.com/", "TP.HCM & Miền Nam"),
    ("vn", "moitruongdothanh", "Môi Trường Đô Thành — Hút Hầm Cầu & Nạo Vét Hố Ga", "https://moitruongdothanh.com/", "TP.HCM & Miền Nam"),
    ("vn", "hutbephotnetvn", "Hút Bể Phốt Net VN — Dịch Vụ Thông Hút Bể Phốt", "https://hutbephot.net.vn/", "Hà Nội & Miền Bắc"),
    ("vn", "moitruongminhtam", "Môi Trường Minh Tâm — Hút Bể Phốt & Thông Tắc Cống", "https://moitruongminhtam.vn/", "Toàn quốc"),
    ("vn", "moitruongdothixanh", "Môi Trường Đô Thị Xanh — Hút Bể Phốt & Thông Cống", "https://moitruongdothixanh.com.vn/", "Toàn quốc"),
    ("vn", "thongtachutbephot", "Thông Tắc Hút Bể Phốt VN — Dịch Vụ Nhanh 24/7", "https://thongtachutbephot.vn/", "Hà Nội & Miền Bắc"),
    ("vn", "moitruongthanhdo", "Môi Trường Thành Đô — Hút Hầm Cầu & Thông Cống Nghẹt", "https://moitruongthanhdo.com/", "TP.HCM, Bình Dương, Đồng Nai"),
    ("vn", "huthamcau24h", "Hút Hầm Cầu Thông Cống 24h — Vệ Sinh Môi Trường", "https://huthamcau-thongcong24h.com/", "TP.HCM, Bình Dương, Đồng Nai"),
    ("vn", "huthamcaunghet", "Môi Trường 365 — Hút Hầm Cầu & Thông Cống Nghẹt", "https://huthamcau-thongcongnghet.com/", "Miền Nam"),
    ("vn", "thongcongnghethhc", "Thông Cống Nghẹt Hút Hầm Cầu — Dịch Vụ TP.HCM", "https://thongcongnghethuthamcau.com/", "TP.HCM"),
    ("vn", "huthamcaulelinh", "Hút Hầm Cầu Lê Linh — Thông Nghẹt Sài Gòn", "https://huthamcaulelinh.com/", "TP.HCM"),
    ("vn", "hutcong", "Môi Trường Quyết Thắng — Hút Hầm Cầu & Thông Cống", "https://hutcong.com/", "Toàn quốc"),
    ("vn", "huthamcau247", "Hút Hầm Cầu 247 — Phục Vụ Đồng Nai & Phía Nam", "https://huthamcau247.vn/", "Đồng Nai & Miền Nam"),
    ("vn", "hutbephothoangcuong", "Hoàng Cường — Môi Trường Thoát Nước & Hút Bể Phốt", "https://hutbephothoangcuong.vn/", "Hà Nội, Bắc Ninh & Toàn quốc"),
    ("vn", "hutbephottaibacninh", "Hút Bể Phốt Bắc Ninh — Thông Tắc Cống Từ Sơn", "https://hutbephottaibacninh.net/", "Bắc Ninh"),
    ("vn", "hutbephotco", "Hút Bể Phốt.co — Thông Tắc Bồn Cầu & Hút Bể Phốt", "https://hutbephot.co/", "Hà Nội & Miền Bắc"),
    ("vn", "hutbephot24hvn", "Hút Bể Phốt 24h VN — Dịch Vụ Vệ Sinh Nhanh", "https://hutbephot24h.vn/", "Hà Nội & Toàn quốc"),
    ("vn", "vietanhgroup24h", "Việt Anh Group 24h — Thông Tắc & Hút Bể Phốt", "https://vietanhgroup24h.com/", "Hà Nội & Miền Bắc"),
    ("vn", "ctymoitruonghanoi", "Công Ty Môi Trường Hà Nội — Hút Bể Phốt Uy Tín", "https://ctymoitruonghanoi.net/", "Hà Nội"),
    ("vn", "thongtachutbephotcom", "Thông Tắc Hút Bể Phốt — Hệ Thống 24/7", "https://thongtachutbephot.com/", "Hà Nội & Miền Bắc"),
    ("vn", "thongcongnghet24h", "Thông Cống Nghẹt 24h — Dịch Vụ Vệ Sinh TP.HCM", "https://thongcongnghet24h.com.vn/", "TP.HCM"),
    ("vn", "thongcongnghetsaigon", "Thông Cống Nghẹt Sài Gòn — Hút Hầm Cầu Chuyên Nghiệp", "https://thongcongnghetsaigon.com.vn/", "TP.HCM"),
    ("vn", "hutbephotvietphatvn", "Hút Bể Phốt Việt Phát — Vệ Sinh Môi Trường", "https://hutbephotvietphat.vn/", "Toàn quốc"),
    ("vn", "hutbephotvietphat24h", "Việt Phát 24h — Hút Bể Phốt & Thông Tắc Cống", "https://hutbephotvietphat24h.com/", "Toàn quốc"),
    ("vn", "huthamcauvietphat", "Hút Hầm Cầu Việt Phát — Chi Nhánh Miền Nam", "https://www.huthamcauvietphat.com/", "TP.HCM & Miền Nam"),
    ("vn", "hutbephotbinhminh", "Hút Bể Phốt Bình Minh — Thông Hút Chuyên Nghiệp", "https://hutbephotbinhminh.com/", "Hà Nội & Miền Bắc"),
    ("vn", "moitruongxanhvn24h", "Môi Trường Xanh Việt Nam 24h — Hút Bể Phốt", "https://moitruongxanhvietnam24h.com/", "Toàn quốc"),
    ("vn", "dichvumoitruongxanh", "Dịch Vụ Môi Trường Xanh — Thông Tắc & Hút Hầm Cầu", "https://dichvumoitruongxanh.com/", "Toàn quốc"),
    ("vn", "moitruongxanh24h", "Môi Trường Xanh 24h — Vệ Sinh Đô Thị", "https://moitruongxanh24h.vn/", "Toàn quốc"),
    ("vn", "hutbephothaiphongvn", "Hút Bể Phốt Hải Phòng — Thông Tắc Cống 24/7", "https://hutbephothaiphongvn.com/", "Hải Phòng"),

    # === QUỐC TẾ (20 ứng viên: Mỹ, Anh, Úc, Canada) ===
    ("intl", "rotorooter", "Roto-Rooter — Emergency Plumbing & Drain Cleaning", "https://www.rotorooter.com/", "Hoa Kỳ"),
    ("intl", "mrrooter", "Mr. Rooter Plumbing — Drain Cleaning & Sewer", "https://www.mrrooter.com/", "Hoa Kỳ"),
    ("intl", "zoomdrain", "Zoom Drain — Drain & Sewer Cleaning Specialists", "https://www.zoomdrain.com/", "Hoa Kỳ"),
    ("intl", "wrenvironmental", "Wind River Environmental — Septic & Drain Services", "https://www.wrenvironmental.com/", "Hoa Kỳ"),
    ("intl", "metrorod", "Metro Rod — Drain Unblocking & Tank Emptying", "https://www.metrorod.co.uk/", "Anh Quốc"),
    ("intl", "dyno", "Dyno-Rod — Drain Clearance & Plumbing UK", "https://www.dyno.com/", "Anh Quốc"),
    ("intl", "hydrocleansing", "Hydro Cleansing — Liquid Waste & Septic Tankers", "https://www.hydrocleansing.com/", "Anh Quốc"),
    ("intl", "metropolitanplumbing", "Metropolitan Plumbing — Blocked Drains 24/7 AU", "https://www.metropolitanplumbing.com.au/", "Úc"),
    ("intl", "jimsplumbing", "Jim's Plumbing — Emergency Drain & Toilet Clearing", "https://www.jimsplumbing.com.au/", "Úc"),
    ("intl", "benjaminfranklin", "Benjamin Franklin Plumbing — Punctual Plumbers", "https://www.benjaminfranklinplumbing.com/", "Hoa Kỳ"),
    ("intl", "pimlicoplumbers", "Pimlico Plumbers — London Emergency Plumbing & Drains", "https://www.pimlicoplumbers.com/", "Anh Quốc"),
    ("intl", "plumblondon", "Plumb London — Drain Unblocking & Plumbing", "https://www.plumblondon.com/", "Anh Quốc"),
    ("intl", "stansac", "Stan's HVAC & Plumbing — Drain & Sewer Services", "https://www.stansac.com/", "Hoa Kỳ"),
    ("intl", "radiantplumbing", "Radiant Plumbing & Air — Modern Trade UI", "https://www.radiantplumbing.com/", "Hoa Kỳ"),
    ("intl", "reliantplumbing", "Reliant Plumbing — Drain Cleaning & Hydro Jetting", "https://www.reliantplumbing.com/", "Hoa Kỳ"),
    ("intl", "mrrooterca", "Mr. Rooter Canada — Drain & Plumbing Specialists", "https://www.mrrooter.ca/", "Canada"),
    ("intl", "rooterman", "Rooter-Man — Septic Pumping & Drain Cleaning", "https://www.rooter-man.com/", "Bắc Mỹ"),
    ("intl", "curlcurlplumbing", "Curl Curl Plumbing — Blocked Drains Sydney", "https://www.curlcurlplumbing.com.au/", "Úc"),
    ("intl", "cleanaway", "Cleanaway — Waste & Septic Liquid Management", "https://www.cleanaway.com.au/", "Úc"),
    ("intl", "drainrescueplumbers", "Drain Rescue Plumbers — Blocked Drain & Sewer", "https://www.drainrescueplumbers.com/", "Canada"),
]

def run_one(item):
    region, slug, name, url, loc = item
    res = audit_candidate_quick(url, timeout=7)
    return {
        "region": region,
        "slug": slug,
        "name": name,
        "url": url,
        "location": loc,
        "audit": res
    }

print(f"START AUDIT {len(CANDIDATES)} THONG TAC CONG / HUT BE PHOT CANDIDATES", flush=True)
results = []
done_slugs = set()
ex = ThreadPoolExecutor(max_workers=20)
fut_map = {ex.submit(run_one, c): c for c in CANDIDATES}
try:
    for fut in as_completed(fut_map, timeout=35):
        c = fut_map[fut]
        try:
            r = fut.result(timeout=1)
        except Exception as e:
            r = {"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": str(e)[:80]}}
        results.append(r)
        done_slugs.add(c[1])
        a = r['audit']
        print(f"DONE {len(results):2d}/{len(CANDIDATES)}: {c[1]:22s} | {a.get('tier','FAIL'):10s} | score={a.get('quick_score',0):3d} | t={a.get('load_time',0)}s | {a.get('reason','')[:55]}", flush=True)
except Exception as e:
    print(f"STOPPED EARLY: {type(e).__name__}: {e}", flush=True)

for c in CANDIDATES:
    if c[1] not in done_slugs:
        results.append({"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": "TIMEOUT > 35s"}})

order = {c[1]: i for i, c in enumerate(CANDIDATES)}
results.sort(key=lambda x: order[x["slug"]])

out_path = os.path.join("_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_thong_tac_cong_30.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

vn_pass = [r for r in results if r["region"] == "vn" and r["audit"].get("is_healthy")]
intl_pass = [r for r in results if r["region"] == "intl" and r["audit"].get("is_healthy")]
print(f"=== AUDIT SUMMARY: VN PASS={len(vn_pass)}/41 | INTL PASS={len(intl_pass)}/20 ===", flush=True)
