# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === VIỆT NAM (40 ứng viên) ===
    ("vn", "onehousing", "OneHousing — Nền Tảng Mua Bán & Chuyển Nhượng BĐS", "https://onehousing.vn/", "Toàn quốc"),
    ("vn", "nhatot", "Nhà Tốt (Chợ Tốt) — Mua Bán & Cho Thuê Nhà Đất", "https://www.nhatot.com/", "Toàn quốc"),
    ("vn", "homedy", "Homedy — Sàn Giao Dịch Mua Bán & Cho Thuê BĐS", "https://homedy.com/", "Toàn quốc"),
    ("vn", "mogi", "Mogi.vn — Sàn Tìm Kiếm Nhà Đất Bán & Cho Thuê", "https://mogi.vn/", "Toàn quốc"),
    ("vn", "rever", "Rever — Môi Giới Công Nghệ Mua Bán & Cho Thuê", "https://rever.vn/", "TP.HCM & Hà Nội"),
    ("vn", "moso", "Moso — Bản Đồ Nhà Đất Xác Thực Bán & Cho Thuê", "https://moso.vn/", "Toàn quốc"),
    ("vn", "meeyland", "Meey Land — Cổng Thông Tin BĐS Công Nghệ", "https://meeyland.com/", "Toàn quốc"),
    ("vn", "cenhomes", "CenHomes — Sàn Giao Dịch BĐS Cen Land", "https://cenhomes.vn/", "Toàn quốc"),
    ("vn", "vinhomesmarket", "Vinhomes Market — Sàn BĐS Trực Tuyến Vinhomes", "https://market.vinhomes.vn/", "Toàn quốc"),
    ("vn", "guland", "Guland — Bản Đồ Quy Hoạch & Mua Bán Nhà Đất", "https://guland.vn/", "Toàn quốc"),
    ("vn", "bds123", "BĐS123 — Kênh Đăng Tin Mua Bán Nhà Đất", "https://bds123.vn/", "Toàn quốc"),
    ("vn", "cafeland", "CafeLand Nhà Đất — Mua Bán & Cho Thuê BĐS", "https://nhadat.cafeland.vn/", "Toàn quốc"),
    ("vn", "batdongsan", "Batdongsan.com.vn — Sàn BĐS Số 1 Việt Nam", "https://batdongsan.com.vn/", "Toàn quốc"),
    ("vn", "radanhadat", "Rada Nhà Đất — Định Giá & Giao Dịch BĐS", "https://radanhadat.vn/", "Toàn quốc"),
    ("vn", "savillsvn", "Savills Việt Nam — Mua Bán & Cho Thuê BĐS Cao Cấp", "https://www.savills.com.vn/", "TP.HCM & Hà Nội"),
    ("vn", "cbrevn", "CBRE Việt Nam — Tư Vấn & Cho Thuê BĐS", "https://www.cbrevietnam.com/", "TP.HCM & Hà Nội"),
    ("vn", "jllvn", "JLL Việt Nam — BĐS Thương Mại & Nhà Ở", "https://www.jll.com.vn/", "TP.HCM & Hà Nội"),
    ("vn", "eravietnam", "ERA Vietnam — Đại Lý Phân Phối & Môi Giới BĐS", "https://eravietnam.vn/", "TP.HCM & Toàn quốc"),
    ("vn", "iqivietnam", "IQI Vietnam — Môi Giới BĐS Cao Cấp & Quốc Tế", "https://iqivietnam.com/", "TP.HCM & Hà Nội"),
    ("vn", "saigonluxury", "Saigon Luxury — Biệt Thự & Căn Hộ Hạng Sang", "https://saigonluxury.com.vn/", "TP.HCM"),
    ("vn", "achievereal", "Achieve Realty VN — Bán & Cho Thuê BĐS Thủ Thiêm", "https://achievereal.com/", "TP.HCM"),
    ("vn", "visreal", "Visreal — Môi Giới Bán & Cho Thuê Căn Hộ Cao Cấp", "https://visreal.vn/", "TP.HCM"),
    ("vn", "cvr", "CVR — Mua Bán & Cho Thuê BĐS Đà Nẵng", "https://cvr.com.vn/", "Đà Nẵng & Miền Trung"),
    ("vn", "khaihoanland", "Khải Hoàn Land — Hệ Thống Sàn Phân Phối BĐS", "https://khaihoanland.vn/", "Toàn quốc"),
    ("vn", "datxanhservices", "Đất Xanh Services — Dịch Vụ Môi Giới BĐS", "https://datxanhservices.vn/", "Toàn quốc"),
    ("vn", "dkra", "DKRA Group — Hệ Sinh Thái Dịch Vụ BĐS", "https://dkra.vn/", "TP.HCM & Miền Nam"),
    ("vn", "houze", "Houze — Nền Tảng Giao Dịch & Môi Giới BĐS", "https://houze.vn/", "TP.HCM"),
    ("vn", "bhsgroup", "BHS Group — Tư Vấn & Phân Phối BĐS", "https://bhsgroup.vn/", "Hà Nội & Toàn quốc"),
    ("vn", "hoozing", "Hoozing — Nền Tảng Cho Thuê & Mua Bán Căn Hộ", "https://hoozing.com/", "TP.HCM"),
    ("vn", "jhouse", "JHouse — Cho Thuê Căn Hộ Dịch Vụ & Nhà Ở", "https://jhouse.vn/", "TP.HCM"),
    ("vn", "cityapartment", "City Apartment — Cho Thuê Căn Hộ Cao Cấp", "https://cityapartment.vn/", "TP.HCM"),
    ("vn", "jinjoohome", "JinJoo Home — Căn Hộ Cho Thuê & Co-living", "https://jinjoohome.com/", "TP.HCM"),
    ("vn", "havilandhouse", "Haviland House — Cho Thuê Căn Hộ & Văn Phòng", "https://havilandhouse.com/", "Đà Nẵng"),
    ("vn", "vietnamhousing", "Vietnam Housing — Bán & Cho Thuê Nhà Chuyên Gia", "https://vietnamhousing.vn/", "Hà Nội & TP.HCM"),
    ("vn", "maisonoffice", "Maison Office — Cho Thuê Văn Phòng & Tòa Nhà", "https://maisonoffice.vn/", "Hà Nội & TP.HCM"),
    ("vn", "officesaigon", "Office Saigon — Hệ Thống Cho Thuê Văn Phòng", "https://www.officesaigon.vn/", "TP.HCM"),
    ("vn", "chothuenha", "ChoThuêNhà.com.vn — Cho Thuê Nhà Nguyên Căn", "https://chothuenha.com.vn/", "TP.HCM & Hà Nội"),
    ("vn", "thuecanho123", "ThueCanHo123 — Chuyên Trang Cho Thuê Căn Hộ", "https://thuecanho123.com/", "Toàn quốc"),
    ("vn", "kimquanggroup", "Kim Quang Group — Cho Thuê Văn Phòng & Nhà Nguyên Căn", "https://kimquanggroup.vn/", "TP.HCM"),
    ("vn", "housingsgn", "Housing Saigon — Cho Thuê Căn Hộ & Biệt Thự", "https://housingsgn.com/", "TP.HCM"),

    # === QUỐC TẾ (20 ứng viên) ===
    ("intl", "compass", "Compass — Modern Buy, Rent & Sell Platform", "https://www.compass.com/", "Hoa Kỳ"),
    ("intl", "themodernhouse", "The Modern House — Architectural Homes", "https://www.themodernhouse.com/", "Anh Quốc"),
    ("intl", "fantasticfrank", "Fantastic Frank — Design-Led Real Estate", "https://www.fantasticfrank.com/", "Thụy Điển / Châu Âu"),
    ("intl", "blueground", "Blueground — Furnished Apartments for Rent", "https://www.theblueground.com/", "Toàn cầu"),
    ("intl", "theagencyre", "The Agency — Luxury Real Estate Brokerage", "https://www.theagencyre.com/", "Hoa Kỳ & Toàn cầu"),
    ("intl", "knightfrank", "Knight Frank — Global Residential & Commercial", "https://www.knightfrank.com/", "Anh / Toàn cầu"),
    ("intl", "corcoran", "Corcoran — Residential Sales & Rentals", "https://www.corcoran.com/", "Hoa Kỳ"),
    ("intl", "elliman", "Douglas Elliman — Luxury Homes & Rentals", "https://www.elliman.com/", "Hoa Kỳ"),
    ("intl", "barnes", "BARNES International — Luxury Real Estate", "https://www.barnes-international.com/", "Pháp / Toàn cầu"),
    ("intl", "sothebysrealty", "Sotheby's International Realty — Global Homes", "https://www.sothebysrealty.com/", "Toàn cầu"),
    ("intl", "rightmove", "Rightmove — UK Property Portal (Buy & Rent)", "https://www.rightmove.co.uk/", "Anh Quốc"),
    ("intl", "zoopla", "Zoopla — Search Homes to Buy & Rent", "https://www.zoopla.co.uk/", "Anh Quốc"),
    ("intl", "domainau", "Domain.com.au — Australia Buy & Rent Property", "https://www.domain.com.au/", "Úc"),
    ("intl", "inigo", "Inigo — Historic & Architectural Homes", "https://inigo.com/", "Anh Quốc"),
    ("intl", "pacaso", "Pacaso — Luxury Vacation Home Co-Ownership", "https://www.pacaso.com/", "Hoa Kỳ"),
    ("intl", "engelvoelkers", "Engel & Völkers — Global Luxury Real Estate", "https://www.engelvoelkers.com/", "Đức / Toàn cầu"),
    ("intl", "savillsglobal", "Savills Global — Property Sales & Lettings", "https://www.savills.com/", "Anh / Toàn cầu"),
    ("intl", "propertyguru", "PropertyGuru — Singapore Property Portal", "https://www.propertyguru.com.sg/", "Singapore"),
    ("intl", "ninetynineco", "99.co — Modern Property Search Buy & Rent", "https://www.99.co/", "Singapore"),
    ("intl", "flyhomes", "Flyhomes — AI-Powered Home Search & Buying", "https://www.flyhomes.com/", "Hoa Kỳ"),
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

print("START AUDIT 60 BDS CANDIDATES", flush=True)
results = []
done_slugs = set()
ex = ThreadPoolExecutor(max_workers=20)
fut_map = {ex.submit(run_one, c): c for c in CANDIDATES}
try:
    for fut in as_completed(fut_map, timeout=28):
        c = fut_map[fut]
        try:
            r = fut.result(timeout=1)
        except Exception as e:
            r = {"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": str(e)[:80]}}
        results.append(r)
        done_slugs.add(c[1])
        a = r['audit']
        print(f"DONE {len(results):2d}/60: {c[1]:18s} | {a.get('tier','FAIL'):10s} | score={a.get('quick_score',0):3d} | t={a.get('load_time',0)}s | {a.get('reason','')[:55]}", flush=True)
except Exception as e:
    print(f"STOPPED EARLY: {type(e).__name__}: {e}", flush=True)

for c in CANDIDATES:
    if c[1] not in done_slugs:
        results.append({"region": c[0], "slug": c[1], "name": c[2], "url": c[3], "location": c[4], "audit": {"is_healthy": False, "reason": "TIMEOUT > 28s"}})

order = {c[1]: i for i, c in enumerate(CANDIDATES)}
results.sort(key=lambda x: order[x["slug"]])

out_path = os.path.join("_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_ban_cho_thue_bds_30.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

vn_pass = [r for r in results if r["region"] == "vn" and r["audit"].get("is_healthy")]
intl_pass = [r for r in results if r["region"] == "intl" and r["audit"].get("is_healthy")]
print(f"=== AUDIT SUMMARY: VN PASS={len(vn_pass)}/40 | INTL PASS={len(intl_pass)}/20 ===", flush=True)
