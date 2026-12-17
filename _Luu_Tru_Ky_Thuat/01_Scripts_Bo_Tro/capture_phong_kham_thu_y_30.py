# -*- coding: utf-8 -*-
import os, sys, json, time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import (
    setup_page_protection,
    super_hydrate,
    ensure_hero_visual,
    capture_smart_clean,
    compress_tri_layer,
    verify_captured_image,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ANH_DIR = os.path.join(BASE_DIR, "Anh_Chup_Website")
WEBP_DIR = os.path.join(BASE_DIR, "Kho_Anh_Webp")
OUT_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "phong_kham_thu_y_30_capture_audit.json")
os.makedirs(ANH_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)

VN_PRIMARY = [
    ("pkty_pethealth", "PetHealth", "Hệ Thống Bệnh Viện Thú Y PetHealth", "https://pethealth.vn/", "Toàn quốc", "Chuỗi Bệnh Viện Lớn • Y Tế Xanh Lá", "Hệ thống bệnh viện thú y quy mô toàn quốc, bố cục dịch vụ rõ ràng, nút đặt lịch khám & hotline cấp cứu 24/7 nổi bật ngay màn hình đầu."),
    ("pkty_petcare", "Petcare", "Bệnh Viện Thú Y Petcare", "https://petcare.vn/", "TP.HCM & Vũng Tàu", "Bệnh Viện Uy Tín • Xanh Dương Chuẩn Y Khoa", "Thiết kế sạch sẽ theo phong cách y khoa hiện đại, trình bày mạch lạc nhóm dịch vụ phẫu thuật, siêu âm, lưu chuồng và form đặt lịch nhanh."),
    ("pkty_2vet", "2Vet", "Hệ Thống Bệnh Viện Thú Y 2Vet", "https://2vet.vn/", "Hà Nội & TP.HCM", "Chuỗi Cao Cấp • Hiện Đại & Trực Quan", "Giao diện trẻ trung, sắc nét với khối dịch vụ chuyên khoa trực quan, hệ thống cơ sở rõ ràng và CTA tư vấn dễ thao tác."),
    ("pkty_samyang", "Samyang Animal Clinic", "Bệnh Viện Thú Y Samyang", "https://www.samyanganimalclinic.com.vn/", "Hà Nội & TP.HCM", "Chuẩn Hàn Quốc • Sạch Đẹp & Thân Thiện", "Phong cách thẩm mỹ Hàn Quốc tinh gọn, ảnh thú cưng chất lượng cao, phân tầng gói khám sức khỏe và bằng chứng uy tín thuyết phục."),
    ("pkty_tropicpet", "Tropicpet", "Hệ Thống Bệnh Viện Thú Y Tropicpet", "https://tropicpet.vn/", "Hà Nội", "Hiện Đại • Khung CRO Chuyển Đổi Cao", "Bố cục tối ưu chạy quảng cáo tìm kiếm với thanh đặt lịch nổi bật, phân loại dịch vụ thú y rõ ràng và blog kiến thức chuẩn SEO."),
    ("pkty_procare", "Procare", "Bệnh Viện Thú Y Procare", "https://thuyprocare.com/", "TP.HCM", "Chuyên Khoa Sâu • Bố Cục Mạch Lạc", "Mạnh về hình ảnh cơ sở vật chất, đội ngũ bác sĩ và danh mục chuyên khoa nội/ngoại/chỉnh hình, thuận tiện chuyển đổi khách hàng địa phương."),
    ("pkty_petone", "Pet One Center", "Bệnh Viện Thú Y Pet One Center", "https://benhvienpetone.vn/", "Hà Nội", "Công Nghệ Cao • CT Scan & Chẩn Đoán", "Nhấn mạnh trang thiết bị chẩn đoán hiện đại, hệ thống chuyên khoa bài bản và khối liên hệ đặt lịch rõ ràng."),
    ("pkty_solpet", "Solpet", "Bệnh Viện Thú Y Solpet", "https://solpet.vn/", "Hà Nội", "Cấp Cứu 24/7 • Năng Động & Ấm Áp", "Giao diện thân thiện, làm rõ dịch vụ cấp cứu 24/7, spa & khách sạn thú cưng cùng hệ thống chi nhánh thuận tiện tra cứu."),
    ("pkty_pet5h", "Pet5H", "Hệ Thống Bệnh Viện Thú Y Pet5H", "https://pet5h.vn/", "Hà Nội", "Chuỗi Hiện Đại • Tone Cam Ấm Áp", "Thiết kế hiện đại, khối Hero trực diện với nút đặt lịch khám nhanh và cấu trúc gói tầm soát sức khỏe dễ quét."),
    ("pkty_cobipet", "Cobi Pet Hospital", "Bệnh Viện Thú Y Cobi Pet Hospital", "https://cobipet.com/", "TP.HCM", "Chuẩn Quốc Tế • Tinh Tế & Sạch Sẽ", "Không gian thị giác thoáng, trình bày chuyên nghiệp theo mô hình bệnh viện quốc tế, phù hợp định vị phân khúc trung – cao cấp."),
    ("pkty_vetcenter", "Vetcenter", "Bệnh Viện Thú Y Vetcenter", "https://vetcenter.vn/", "Việt Nam", "Tốc Độ Nhanh • Khung Dịch Vụ Rõ Ràng", "Tải nhanh dưới 1 giây, bố cục dịch vụ khám chữa bệnh và tiêm phòng gọn gàng, tối ưu trải nghiệm người dùng tìm kiếm khẩn cấp."),
    ("pkty_thuy215", "Bệnh Viện Thú Y 215", "Bệnh Viện Thú Y 215", "https://benhvienthuy215.com/", "TP.HCM", "Cấp Cứu Đêm • Bố Cục Thực Chiến", "Tập trung trực diện vào nhu cầu khám chữa bệnh và cấp cứu 24/7 tại TP.HCM, thông tin hotline và dịch vụ dễ thấy ngay đầu trang."),
    ("pkty_thithi", "Thi Thi Pet", "Phòng Khám Thú Y Thi Thi Pet", "https://thuythithi.com/", "TP.HCM", "Phục Vụ 24/24 • Thân Thiện Địa Phương", "Cấu trúc trang giàu thông tin dịch vụ khám tại phòng khám và tại nhà, phù hợp mô hình phòng khám thú y chạy Google Ads địa phương."),
    ("pkty_npet", "NPet", "Bệnh Viện Thú Y NPet", "https://npet.com.vn/", "Hà Nội", "Chuyên Nghiệp • Đa Dịch Vụ Thú Cưng", "Kết hợp hài hòa giữa khám chữa bệnh thú y, tiêm phòng và chăm sóc thú cưng, có cấu trúc chuyên mục chuẩn SEO bề mặt."),
    ("pkty_petvet", "PetVet", "Phòng Khám Thú Y PetVet", "https://petvet.vn/", "Việt Nam", "Gọn Gàng • Dễ Đọc & Dễ Liên Hệ", "Bố cục trực quan với điểm nhấn dịch vụ cốt lõi, bảng thông tin rõ ràng và khu vực đặt lịch tư vấn dễ tiếp cận."),
    ("pkty_drvet", "Dr.Vet", "Phòng Khám Thú Y Dr.Vet", "https://www.thuydrvet.com/", "Việt Nam", "Y Khoa Hiện Đại • Chuẩn SEO Bề Mặt", "Thiết kế sạch sẽ, làm nổi bật uy tín bác sĩ, quy trình thăm khám và các bài viết tư vấn sức khỏe thú cưng."),
    ("pkty_govet", "Go Vet", "Phòng Khám Thú Y Go Vet", "https://phongkhamthuygovet.com/", "TP.HCM", "Cấp Cứu Xuyên Đêm • Bố Cục Rõ Ràng", "Nhấn mạnh năng lực xử lý ca khẩn cấp và chẩn đoán hình ảnh, có các khối bằng chứng dịch vụ và CTA gọi ngay nổi bật."),
    ("pkty_sacomvet", "Sacomvet", "Phòng Khám Thú Y Sacomvet", "https://sacomvet.com/", "TP.HCM (Thủ Đức)", "Phòng Khám Khu Vực • Nhanh & Gọn", "Tải nhanh, cấu trúc tinh gọn giúp chủ nuôi khu vực Thủ Đức nhanh chóng xem dịch vụ, giờ mở cửa và đặt lịch khám."),
    ("pkty_goldpet", "GoldPet", "Phòng Khám Thú Y GoldPet", "https://goldpet.vn/", "TP.HCM", "Hiện Đại • Kết Hợp Clinic & Pet Care", "Màu sắc ấm áp, bố cục kết hợp phòng khám thú y với dịch vụ spa/khách sạn giúp tăng giá trị đơn hàng trên mỗi khách truy cập."),
    ("pkty_thuyhanoi", "Bệnh Viện Thú Y Hà Nội", "Bệnh Viện Thú Y Hà Nội", "https://benhvienthuyhanoi.com/", "Hà Nội", "Bệnh Viện Chuyên Khoa • Tin Cậy", "Trình bày bài bản các chuyên khoa nội – ngoại – xét nghiệm, hệ thống cơ sở rõ ràng và nút liên hệ tư vấn thuận tiện."),
]

VN_BACKUP = [
    ("pkty_thuydanang", "Thú Y 24h Đà Nẵng", "Bệnh Viện Thú Y 24h Đà Nẵng", "https://thuydanang.vn/", "Đà Nẵng", "Cấp Cứu 24/7 • Khu Vực Miền Trung", "Giao diện rõ ràng cho bệnh viện thú y cấp cứu 24/7 tại Đà Nẵng, hỗ trợ dịch vụ Pet Taxi, siêu âm và đặt lịch nhanh."),
    ("pkty_baominhchau", "Bảo Minh Châu", "Bệnh Viện Thú Y Bảo Minh Châu", "https://baominhchau.net/", "Cần Thơ", "Bệnh Viện Khu Vực • Đầy Đủ Dịch Vụ", "Thiết kế sáng rõ, giới thiệu đầy đủ dịch vụ phẫu thuật, xét nghiệm, hộ sinh và grooming tại khu vực Cần Thơ."),
    ("pkty_mypetclinic", "My Pet Clinic", "Bệnh Viện Thú Y My Pet Clinic", "https://mypetclinic.vn/", "Đà Nẵng", "Hiện Đại • Thân Thiện Chủ Nuôi", "Cấu trúc trình bày mạch lạc dịch vụ khám tổng quát, cấp cứu và lưu trú thú cưng tại Đà Nẵng."),
    ("pkty_ggpet", "GG PET", "Thú Y Đà Nẵng GG PET", "https://ggpet.online/", "Đà Nẵng", "Tốc Độ Nhanh • Cấp Cứu 24/7", "Trang tải rất nhanh, nhấn mạnh dịch vụ cấp cứu thú y 24/7, máy X-quang và siêu âm tại Đà Nẵng."),
    ("pkty_hungvuonghp", "Hùng Vương HP", "Bệnh Viện Thú Y Hùng Vương HP", "https://hungvuonganimalhospital.com/", "Hải Phòng", "Chuyên Nghiệp • Gói Khám Tổng Quát", "Giới thiệu rõ các gói khám tổng quát, xét nghiệm sinh hóa và quy trình tiếp nhận đặt lịch tại Hải Phòng."),
]

INTL_PRIMARY = [
    ("pkty_bondvet", "Bond Vet", "Bond Vet — Modern Urgent & Primary Care", "https://bondvet.com/", "Hoa Kỳ", "Global Benchmark • Editorial & CRO Đỉnh Cao", "Chuẩn mực hàng đầu thế giới về UI/UX phòng khám thú y: màu sắc tinh tế, CTA đặt lịch Book a Visit xuyên suốt và trải nghiệm người dùng xuất sắc."),
    ("pkty_smalldoorvet", "Small Door Vet", "Small Door Veterinary", "https://www.smalldoorvet.com/", "Hoa Kỳ", "Luxury Minimal • Membership Model", "Thiết kế tối giản cao cấp theo phong cách tạp chí, trình bày mô hình gói thành viên chăm sóc thú cưng minh bạch và đầy cảm xúc."),
    ("pkty_splootvets", "Sploot Vets", "Sploot Veterinary Care", "https://www.splootvets.com/", "Hoa Kỳ", "Friendly Modern • Bố Cục Chuyển Đổi Cao", "Tone màu ấm áp thân thiện, minh họa tinh tế, đánh giá Google Reviews nổi bật và luồng đặt lịch khám cực kỳ mượt mà."),
    ("pkty_junovet", "Juno Vet", "Juno Vet — Tech-Enabled Vet Clinic", "https://www.junovet.com/", "Canada", "Tech-Forward • Sạch Sẽ & Minh Bạch", "Giao diện phòng khám thế hệ mới kết hợp ứng dụng chăm sóc 24/7, typography hiện đại và khối so sánh giá trị dịch vụ rõ ràng."),
    ("pkty_heartandpaw", "Heart + Paw", "Heart + Paw — Vet, Grooming & Daycare", "https://heartandpaw.com/", "Hoa Kỳ", "Holistic Pet Care • Hình Ảnh Đẳng Cấp", "Mô hình kết hợp phòng khám thú y, grooming và daycare với nghệ thuật sắp đặt hình ảnh ấm áp và phân tách dịch vụ thông minh."),
    ("pkty_cityvet", "CityVet", "CityVet — Multi-Location Vet Clinics", "https://www.cityvet.com/", "Hoa Kỳ", "Chuỗi Đa Chi Nhánh • Tìm Cơ Sở Thông Minh", "Mẫu tiêu chuẩn cho hệ thống phòng khám nhiều chi nhánh: thanh tìm cơ sở gần nhất ngay Hero, thẻ dịch vụ sắc nét và CTA đặt hẹn nổi bật."),
    ("pkty_veg", "VEG Emergency", "Veterinary Emergency Group (VEG)", "https://www.veg.com/", "Hoa Kỳ", "Cấp Cứu 24/7 • UX Khẩn Cấp Xuất Sắc", "Bài học kinh điển về UX cho thú y cấp cứu: gọi bác sĩ trực tiếp ngay lập tức, định vị bệnh viện mở cửa 24/7 và nội dung trấn an chủ nuôi."),
    ("pkty_creaturecomforts", "Creature Comforts", "Creature Comforts Veterinary", "https://www.creaturecomforts.co.uk/", "Anh", "Boutique UK • Ấm Áp & Đầy Cảm Xúc", "Phong cách boutique châu Âu hiện đại, màu sắc dịu mắt, kể chuyện bằng ảnh thật của bác sĩ và thú cưng tạo độ tin cậy cao."),
    ("pkty_medvet", "MedVet", "MedVet — Specialty & Emergency", "https://www.medvet.com/", "Hoa Kỳ", "Bệnh Viện Chuyên Khoa • Quy Mô Lớn", "Kiến trúc thông tin chuẩn mực cho bệnh viện thú y đa chuyên khoa sâu, phân luồng rõ giữa chủ nuôi và bác sĩ giới thiệu ca bệnh."),
    ("pkty_dutch", "Dutch Vet", "Dutch — Online Veterinary Care", "https://www.dutch.com/", "Hoa Kỳ", "Telehealth CRO • Chốt Đơn Nhanh", "Chuẩn tối ưu chuyển đổi (CRO) cho dịch vụ tư vấn bác sĩ thú y trực tuyến, bảng gói dịch vụ minh bạch và bằng chứng xã hội dày đặc."),
]

INTL_BACKUP = [
    ("pkty_vetwest", "Vetwest", "Vetwest Animal Hospitals", "https://www.vetwest.com.au/", "Úc", "Hệ Thống Úc • Tin Cậy & Bài Bản", "Website chuỗi bệnh viện thú y lớn tại Úc với thanh tìm kiếm dịch vụ, đặt lịch online và kho kiến thức chăm sóc thú cưng chuẩn SEO."),
    ("pkty_urbananimal", "Urban Animal", "Urban Animal Veterinary", "https://urbananimalnw.com/", "Hoa Kỳ", "Playful Modern • Cá Tính & Nổi Bật", "Phong cách thiết kế táo bạo, giàu năng lượng, nhấn mạnh dịch vụ khám không cần hẹn trước (walk-in) và văn hóa thân thiện."),
    ("pkty_petfolk", "Petfolk", "Petfolk Veterinary Care", "https://petfolk.com/", "Hoa Kỳ", "Warm Modern • Trải Nghiệm Cao Cấp", "Thiết kế hiện đại với tone màu ấm áp, tập trung vào hành trình đặt lịch mượt mà và trải nghiệm chăm sóc cá nhân hóa."),
]

def capture_one(context, item, region):
    slug, short_name, full_name, url, loc, vibe, desc = item
    png_path = os.path.join(ANH_DIR, f"{slug}.png")
    for attempt in range(1, 3):
        page = context.new_page()
        try:
            setup_page_protection(page)
            page.set_default_timeout(35000)
            wait_until = "domcontentloaded" if attempt == 1 else "load"
            page.goto(url, wait_until=wait_until, timeout=35000)
            time.sleep(3.0 if attempt == 1 else 4.0)
            page.evaluate("""() => {
                const selectors = [
                    'button[aria-label*="Close" i]', 'button[aria-label*="accept" i]',
                    '.onetrust-close-btn-handler', '#onetrust-accept-btn-handler',
                    '#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
                    '.cky-btn-accept', '.cookie-accept', '.btn-close-popup',
                    '.popup-close', '.close-modal', '.mfp-close', '.fancybox-close-small',
                    '.elementor-popup-modal .dialog-close-button'
                ];
                selectors.forEach(sel => {
                    try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                });
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua'].includes(txt)) {
                        try { el.click(); } catch(e) {}
                    }
                });
            }""")
            time.sleep(1.0)
            capture_smart_clean(page, png_path, viewport_height=900, scroll_delay=0.35 if attempt == 1 else 0.55)
            compress_tri_layer(png_path, slug, WEBP_DIR)
            full_webp = os.path.join(WEBP_DIR, f"{slug}_full.webp")
            v_ok, v_msg = verify_captured_image(full_webp)
            page.close()
            if v_ok:
                print(f"  [OK  ] {slug:20s} | attempt={attempt} | {v_msg}", flush=True)
                return {
                    "status": "SUCCESS",
                    "region": region,
                    "slug": slug,
                    "short_name": short_name,
                    "name": full_name,
                    "url": url,
                    "domain": url.replace("https://", "").replace("http://", "").rstrip("/"),
                    "location": loc,
                    "industry": "phong-kham-thu-y",
                    "industry_name": "Phòng Khám Thú Y",
                    "vibe": vibe,
                    "desc": desc,
                    "image": f"Anh_Chup_Website/{slug}.png",
                    "img_full": f"Kho_Anh_Webp/{slug}_full.webp",
                    "thumb": f"Kho_Anh_Webp/{slug}_thumb.webp",
                    "fb_img": f"Kho_Anh_Webp/{slug}_fb.png",
                    "verify_msg": v_msg,
                }
            else:
                print(f"  [WARN] {slug:20s} | attempt={attempt} | QA FAIL: {v_msg}", flush=True)
        except Exception as e:
            print(f"  [ERR ] {slug:20s} | attempt={attempt} | {str(e)[:120]}", flush=True)
            try:
                page.close()
            except Exception:
                pass
    # Cleanup failed files
    for fp in [png_path, os.path.join(WEBP_DIR, f"{slug}_full.webp"), os.path.join(WEBP_DIR, f"{slug}_thumb.webp"), os.path.join(WEBP_DIR, f"{slug}_fb.png")]:
        if os.path.exists(fp):
            try: os.remove(fp)
            except: pass
    return {"status": "FAILED", "region": region, "slug": slug, "url": url}

def main():
    t0 = time.time()
    vn_ok = []
    intl_ok = []
    all_logs = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled", "--no-sandbox"])
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=1,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            ignore_https_errors=True,
        )

        print("=== CAPTURING VIETNAM (TARGET: 20) ===")
        for item in VN_PRIMARY + VN_BACKUP:
            if len(vn_ok) >= 20:
                break
            res = capture_one(context, item, "vn")
            all_logs.append(res)
            if res["status"] == "SUCCESS":
                vn_ok.append(res)

        print("\n=== CAPTURING INTERNATIONAL (TARGET: 10) ===")
        for item in INTL_PRIMARY + INTL_BACKUP:
            if len(intl_ok) >= 10:
                break
            res = capture_one(context, item, "intl")
            all_logs.append(res)
            if res["status"] == "SUCCESS":
                intl_ok.append(res)

        browser.close()

    curated = []
    for idx, item in enumerate(vn_ok + intl_ok, 1):
        item["id"] = f"vet{idx:02d}"
        curated.append(item)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"vn_count": len(vn_ok), "intl_count": len(intl_ok), "curated": curated, "logs": all_logs}, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    print(f"\n=== DONE in {elapsed:.1f}s: VN={len(vn_ok)}/20 | INTL={len(intl_ok)}/10 | TOTAL={len(curated)}/30 ===")

if __name__ == "__main__":
    main()
