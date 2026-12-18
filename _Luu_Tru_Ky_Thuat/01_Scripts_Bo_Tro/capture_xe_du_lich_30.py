# -*- coding: utf-8 -*-
import os, sys, json, time
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import (
    setup_page_protection,
    capture_smart_clean,
    compress_tri_layer,
    verify_captured_image,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ANH_DIR = os.path.join(BASE_DIR, "Anh_Chup_Website")
WEBP_DIR = os.path.join(BASE_DIR, "Kho_Anh_Webp")
OUT_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "xe_du_lich_30_capture_audit.json")
os.makedirs(ANH_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)

VN_PRIMARY = [
    ("xdl_vielimousine", "Vie Limo", "Vie Limo — Xe Limousine Cao Cấp", "https://vielimousine.com/", "TP.HCM & Vũng Tàu", "Limousine Cao Cấp • Đặt Vé & Combo", "Giao diện sang trọng nổi bật ghế Boeing massage, thanh đặt vé/thuê xe trực quan ngay đầu trang và khối combo du lịch chuyển đổi cao."),
    ("xdl_nhieuxe", "Nhiều Xe (NhieuXe.vn)", "Nhiều Xe — Thuê Xe Du Lịch 4–45 Chỗ", "https://nhieuxe.vn/", "TP.HCM & Miền Nam", "Bố Cục Thực Chiến • CRO Google Ads", "Cấu trúc chuẩn chạy Google Ads thuê xe du lịch: phân loại rõ 4–45 chỗ & Limousine, bảng giá minh bạch và nút nhận báo giá nhanh."),
    ("xdl_mioto", "Mioto", "Mioto — Nền Tảng Thuê Xe Tự Lái & Có Tài", "https://www.mioto.vn/", "Toàn quốc", "Nền Tảng Số #1 • UX Đặt Xe Mượt", "Chuẩn mực giao diện nền tảng thuê xe Việt Nam với thanh tìm kiếm theo địa điểm/ngày, thẻ xe rõ giá và đánh giá khách hàng thật."),
    ("xdl_vexere", "Vexere", "Vexere — Đặt Vé Xe & Thuê Xe Du Lịch", "https://vexere.com/", "Toàn quốc", "Sàn Vận Tải Lớn • Tối Ưu Chuyển Đổi", "Hệ thống tìm kiếm tuyến đường, chọn xe limousine/du lịch cực kỳ trực quan, kết hợp ưu đãi nổi bật và hệ thống bằng chứng tin cậy lớn."),
    ("xdl_dichung", "Đi Chung", "Đi Chung — Đặt Xe Sân Bay & Xe Du Lịch", "https://dichung.vn/", "Toàn quốc", "Hiện Đại • Form Đặt Xe Ngay Hero", "Trình bày rõ ràng dịch vụ đưa đón sân bay, xe đi tỉnh và thuê xe du lịch trọn gói với bộ lọc đặt chuyến ngay màn hình đầu."),
    ("xdl_futabus", "FUTA Bus Lines", "FUTA Bus Lines (Phương Trang)", "https://futabus.vn/", "Toàn quốc", "Thương Hiệu Quốc Dân • Tone Cam Nổi Bật", "Giao diện thương hiệu vận tải hàng đầu Việt Nam, màu sắc nhận diện mạnh mẽ, khung tra cứu chuyến đi nhanh và số liệu quy mô uy tín."),
    ("xdl_xanhsm", "Xanh SM", "Xanh SM — Di Chuyển & Thuê Xe Điện", "https://www.xanhsm.com/", "Toàn quốc", "Thương Hiệu Mới • UI Sạch & Hiện Đại", "Thiết kế tối giản chuẩn thương hiệu hiện đại, hình ảnh đội xe điện sắc nét, truyền tải thông điệp di chuyển xanh và CTA đặt xe rõ ràng."),
    ("xdl_greenleaf", "Green Leaf Vietnam", "Green Leaf Vietnam — Thuê Xe Doanh Nghiệp", "https://greenleafvietnam.com/", "TP.HCM & Hà Nội", "B2B & Doanh Nghiệp • Chuẩn Chuyên Nghiệp", "Phong cách doanh nghiệp chuyên nghiệp phục vụ tập đoàn và đoàn khách VIP, làm rõ năng lực đội xe, tiêu chuẩn an toàn và báo giá hợp đồng."),
    ("xdl_thuexelimo", "Thuê Xe Limo", "Thuê Xe Limo — Đội Xe Hạng Sang", "https://thuexelimo.vn/", "TP.HCM", "Phân Khúc Hạng Sang • Phân Tầng Gói Xe", "Trình bày mạch lạc các hạng xe Limousine từ Standard đến Luxury & Grand 19–45 chỗ, hình ảnh nội thất đẹp và CTA tư vấn rõ ràng."),
    ("xdl_limo24h", "Limo24h", "Limo24h — Hệ Thống Xe Limousine Hợp Đồng", "https://limo24h.vn/", "Toàn quốc", "Chuyên Limousine • Đa Tỉnh Thành", "Cấu trúc danh mục thuê xe Limousine rõ ràng theo tuyến điểm du lịch lớn (Hà Nội, TP.HCM, Đà Nẵng, Phú Quốc) và quy trình đặt xe gọn."),
    ("xdl_vietnamtransport", "Vietnam Transport", "Vietnam Transport — Xe Du Lịch & MICE", "https://www.vietnam-transport.com/", "Hà Nội", "Đa Ngôn Ngữ • Khách Quốc Tế & MICE", "Bố cục phù hợp phục vụ khách du lịch quốc tế và đoàn MICE tại miền Bắc, có bảng dòng xe chi tiết và form yêu cầu báo giá trực diện."),
    ("xdl_asiatransport", "Asia Transport", "Asia Transport — Thuê Xe Limousine Hà Nội", "https://www.thuexelimousinehanoi.com/", "Hà Nội", "Chuyên Tuyến Miền Bắc • SEO Mạnh", "Trang đích tối ưu cho từ khóa thuê xe Limousine & du lịch Hà Nội, liệt kê đầy đủ tuyến Sapa, Hạ Long, Ninh Bình kèm ảnh đội xe thật."),
    ("xdl_biendongcar", "Biển Đông Car", "Biển Đông Car — Cho Thuê Xe Du Lịch", "https://biendongcar.vn/", "TP.HCM", "Sáng Sạch • Danh Mục 4–45 Chỗ Rõ Ràng", "Giao diện sáng dễ quét, chia nhóm xe du lịch theo số chỗ ngồi và nhu cầu đi tỉnh/sân bay, thuận tiện cho khách xem bảng giá và gọi đặt xe."),
    ("xdl_ihometransfer", "iHome Transfer", "iHome Transfer — Xe Du Lịch Miền Trung", "https://ihometransfer.com/", "Đà Nẵng — Hội An", "Du Lịch Miền Trung • Đặt Xe Riêng Nhanh", "Chuyên xe riêng đưa đón sân bay và tham quan Đà Nẵng – Hội An – Huế, bố cục thẻ tuyến điểm kèm giá tham khảo rõ ràng."),
    ("xdl_vyvytravel", "Vy Vy Travel", "Vy Vy Travel — Vận Tải & Xe Du Lịch", "https://vyvytravel.vn/", "TP.HCM", "Đội Xe Đa Dạng • Thông Tin Minh Bạch", "Trình bày đầy đủ các dòng xe du lịch 4–45 chỗ, xe giường nằm và Limousine tại TP.HCM với khối cam kết dịch vụ và hotline nổi bật."),
    ("xdl_kumhosamco", "Kumho Samco", "Kumho Samco Buslines — Xe Khách & Hợp Đồng", "https://kumhosamco.com.vn/", "TP.HCM", "Hãng Xe Lớn • Chuẩn Doanh Nghiệp", "Website hãng vận tải uy tín với bố cục tin cậy, nổi bật tuyến du lịch liên tỉnh, dịch vụ thuê xe hợp đồng và hệ thống tra cứu vé."),
    ("xdl_phongphulimousine", "Phong Phú Limousine", "Phong Phú Limousine — Xe Phòng Đôi Cao Cấp", "https://phongphulimousine.com/", "TP.HCM — Đà Lạt", "Limousine Phòng Đôi • Hình Ảnh Nổi Bật", "Làm nổi bật dòng xe limousine phòng đôi đi Đà Lạt với hình ảnh khoang xe trực quan, lịch trình giờ chạy và nút đặt vé online rõ ràng."),
    ("xdl_datxegiare", "Đặt Xe Giá Rẻ", "Đặt Xe Giá Rẻ — Xe Sân Bay & Hợp Đồng", "https://datxegiare.vn/", "Hà Nội", "CRO Cao • Bảng Giá Trọn Gói Rõ Ràng", "Bố cục tối ưu tìm kiếm đặt xe sân bay Nội Bài và đi tỉnh: form ước tính giá ngay đầu trang, cam kết không phí ẩn và phản hồi nhanh."),
    ("xdl_sigo", "Sigo", "Sigo — Ứng Dụng Thuê Xe Tự Lái Du Lịch", "https://sigo.vn/", "TP.HCM & Hà Nội", "Startup Hiện Đại • UI Tối Giản & Trẻ Trung", "Thiết kế hiện đại với bảng màu tươi sáng, thẻ xe tự lái gọn gàng, quy trình thuê xe minh bạch và khu vực tải ứng dụng rõ ràng."),
    ("xdl_chungxe", "Chungxe", "Chungxe — Sàn Thuê Xe Tự Lái Toàn Quốc", "https://chungxe.vn/", "Toàn quốc", "Sàn Kết Nối • Form Tìm Xe Trực Diện", "Tập trung thanh tìm kiếm xe ngay trên banner đầu trang, hiển thị lợi ích thuê xe rõ ràng và độ phủ tại nhiều điểm du lịch."),
]

VN_BACKUP = [
    ("xdl_hoamaicar", "Hoa Mai Limousine", "Hoa Mai Limousine — Xe Du Lịch Vũng Tàu", "https://hoamaicar.com/", "TP.HCM — Vũng Tàu", "Thương Hiệu Lâu Đời • Tuyến Vũng Tàu", "Website nhà xe lâu đời chuyên tuyến TP.HCM – Vũng Tàu, thông tin giá vé, điểm đón trả và hotline đặt chỗ hiển thị rõ ràng."),
    ("xdl_xedongduong", "Xe Đông Dương", "Xe Đông Dương — Thuê Xe Du Lịch 7–45 Chỗ", "https://xedongduong.vn/", "Hà Nội", "Chuyên Xe Đoàn • Doanh Nghiệp & Tour", "Tập trung phân khúc thuê xe du lịch đoàn 16–45 chỗ tại Hà Nội, bố cục rõ loại xe, dịch vụ đưa đón chuyên gia và form liên hệ."),
    ("xdl_greentour", "Green Tour", "Green Tour — Thuê Xe Du Lịch Đà Nẵng", "https://greentour.vn/", "Đà Nẵng", "Thuê Xe Miền Trung • Dễ Xem Giá", "Cung cấp dịch vụ thuê xe du lịch 4–45 chỗ tại Đà Nẵng phục vụ tour Bà Nà, Hội An, Huế với cấu trúc danh mục rõ ràng."),
    ("xdl_xevietnam", "Xe Việt Nam", "Xe Việt Nam — Cho Thuê Xe & Limousine", "https://xevietnam.com/", "Hà Nội", "Đội Xe Đời Mới • Bố Cục Rõ Ràng", "Trình bày đầy đủ phân khúc từ xe 4 chỗ đến 45 chỗ và xe sang tại Hà Nội, có bảng thông tin dịch vụ và CTA gọi nhanh."),
    ("xdl_thuexehuydat", "Thuê Xe Huy Đạt", "Thuê Xe Huy Đạt — Hệ Thống Xe Du Lịch", "https://thuexehuydat.com/", "Toàn quốc", "Đa Chi Nhánh • SEO Địa Phương Mạnh", "Hệ thống cho thuê xe du lịch phủ nhiều tỉnh thành, cấu trúc bài viết bảng giá chi tiết hỗ trợ tốt cho chiến dịch tìm kiếm."),
    ("xdl_thuexevanan", "Xe Vạn An", "Xe Vạn An — Cho Thuê Xe Du Lịch Hà Nội", "https://thuexevanan.com/", "Hà Nội", "Dịch Vụ Xe Đoàn • Thông Tin Đầy Đủ", "Giới thiệu rõ các dòng xe du lịch 4–45 chỗ đời mới phục vụ tour và lễ hội miền Bắc kèm hotline tư vấn trực tiếp."),
    ("xdl_thaiduonglimousine", "Thái Dương Limousine", "Thái Dương Limousine — Xe Du Lịch & Quốc Tế", "https://thaiduonglimousine.com/", "TP.HCM", "Chuyên Tuyến Campuchia & Du Lịch", "Chuyên xe du lịch và limousine tuyến TP.HCM – Phnom Penh – Siem Reap cùng dịch vụ thuê xe hợp đồng."),
]

INTL_PRIMARY = [
    ("xdl_charterup", "CharterUP", "CharterUP — Charter Bus Marketplace", "https://www.charterup.com/", "Hoa Kỳ", "Global Benchmark • Sàn Thuê Xe Bus #1", "Chuẩn mực hàng đầu thế giới về UX thuê xe du lịch đoàn: báo giá tức thì, so sánh đội xe minh bạch, khối bằng chứng khách hàng cực mạnh."),
    ("xdl_blacklane", "Blacklane", "Blacklane — Global Chauffeur Service", "https://www.blacklane.com/", "Đức / Toàn cầu", "Luxury Executive • Đặt Xe Riêng Toàn Cầu", "Thiết kế đẳng cấp quốc tế với form đặt xe có tài xế ngay màn hình đầu, hình ảnh xe sang tinh tế và cấu trúc niềm tin doanh nghiệp."),
    ("xdl_welcomepickups", "Welcome Pickups", "Welcome Pickups — Personalized Transfers", "https://www.welcomepickups.com/", "Châu Âu / Toàn cầu", "CRO Xuất Sắc • Đưa Đón Sân Bay Du Lịch", "Mẫu xuất sắc về chuyển đổi cho dịch vụ đưa đón khách du lịch: hành trình đặt xe 3 bước đơn giản, đánh giá Trustpilot nổi bật và hình ảnh ấm áp."),
    ("xdl_zeelo", "Zeelo", "Zeelo — Smart Bus & Shuttle Platform", "https://zeelo.co/", "Anh & Hoa Kỳ", "Modern SaaS Mobility • UI/UX Hiện Đại", "Giao diện công nghệ vận tải cực kỳ sắc nét, kết hợp giải pháp xe bus đưa đón sự kiện/doanh nghiệp với biểu đồ, số liệu và CTA đặt demo rõ ràng."),
    ("xdl_wheely", "Wheely", "Wheely — Luxury Chauffeur Service", "https://wheely.com/", "Anh / Châu Âu", "Ultra Luxury • Tối Giản & Điện Ảnh", "Phong cách thẩm mỹ siêu sang tối giản chuẩn châu Âu, typography thanh lịch và nghệ thuật kể chuyện bằng ảnh tạo định vị cao cấp tuyệt đối."),
    ("xdl_busdotcom", "Bus.com", "Bus.com — Charter Bus & Group Travel", "https://www.bus.com/", "Canada & Hoa Kỳ", "Group Travel • Bố Cục Thân Thiện & Rõ Ràng", "Trình bày trực quan các dòng xe khách du lịch từ Minibus đến Motorcoach 56 chỗ, phân chia rõ tình huống sử dụng (sự kiện, tour, cưới hỏi)."),
    ("xdl_gogocharters", "GOGO Charters", "GOGO Charters — Charter Bus Rental", "https://gogocharters.com/", "Hoa Kỳ", "Lead-Gen Mạnh • Chuẩn Chạy Google Ads", "Bài học thực chiến về trang đích chốt lead thuê xe bus: hotline 24/7 nổi bật, bảng sức chứa từng loại xe và khối FAQ giải đáp mọi băn khoăn."),
    ("xdl_transfeero", "Transfeero", "Transfeero — Private Chauffeur & Transfers", "https://www.transfeero.com/", "Châu Âu", "Sạch Đẹp • Form Đặt Xe Sân Bay Thông Minh", "Giao diện sáng thoáng chuẩn châu Âu, công cụ đặt xe điểm-đến-điểm hoặc theo giờ rất trực quan, phân hạng xe Standard/First Class rõ ràng."),
    ("xdl_swoop", "Swoop", "Swoop — Modern Group Transportation", "https://www.swoopapp.com/", "Hoa Kỳ", "Brand Hiện Đại • Xe Sự Kiện & Doanh Nghiệp", "Thiết kế năng động, trẻ trung với bảng màu nổi bật, hình ảnh nhóm khách du lịch chân thực và quy trình báo giá thuê xe đoàn tinh gọn."),
    ("xdl_murrays", "Murrays Coaches", "Murrays Coaches — Luxury Coach Hire", "https://www.murrays.com.au/", "Úc", "Hãng Xe Lớn Úc • Chuyên Nghiệp & Tin Cậy", "Website hãng xe du lịch quy mô lớn tại Úc, phân tách rõ mảng thuê xe đoàn (Charter) và tuyến du lịch, hình ảnh đội xe 5 sao đồng bộ."),
]

INTL_BACKUP = [
    ("xdl_metropolitanshuttle", "Metropolitan Shuttle", "Metropolitan Shuttle — Charter Bus Services", "https://www.metropolitanshuttle.com/", "Hoa Kỳ", "B2B Charter • Báo Giá Nhanh", "Chuyên thuê xe bus du lịch và hội nghị tại Mỹ với form báo giá nổi bật, danh mục dòng xe rõ ràng và đánh giá khách hàng xác thực."),
    ("xdl_empirecls", "EmpireCLS", "EmpireCLS — Worldwide Chauffeured Services", "https://www.empirecls.com/", "Hoa Kỳ", "Dark Luxury • Xe Sang Toàn Cầu", "Phong cách nền tối sang trọng dành cho dịch vụ xe limousine và chauffeur hạng sang phục vụ giới doanh nhân và VIP."),
    ("xdl_suntransfers", "Suntransfers", "Suntransfers — Airport & Resort Transfers", "https://www.suntransfers.com/", "Tây Ban Nha / Châu Âu", "Du Lịch Nghỉ Dưỡng • Đặt Xe Nhanh", "Chuyên dịch vụ xe đưa đón sân bay đến khu nghỉ dưỡng tại châu Âu, form tìm chuyến rõ ràng và mức giá cố định minh bạch."),
    ("xdl_coachhire", "CoachHire.com", "CoachHire.com — UK Coach & Minibus Hire", "https://www.coachhire.com/", "Anh", "UK Coach Hire • CRO Rõ Ràng", "Giao diện sáng sạch chuyên thuê xe khách và minibus có tài xế tại Anh, tập trung trực diện vào form nhận báo giá nhanh."),
    ("xdl_shofur", "Shofur", "Shofur — Nationwide Charter Bus Service", "https://www.shofur.com/", "Hoa Kỳ", "Charter Bus • Đa Tuyến Toàn Quốc", "Nền tảng đặt xe bus du lịch toàn nước Mỹ với trải nghiệm chọn loại xe trực quan và nội dung tư vấn lịch trình đoàn chi tiết."),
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
            time.sleep(3.0 if attempt == 1 else 4.5)
            page.evaluate("""() => {
                const selectors = [
                    'button[aria-label*="Close" i]', 'button[aria-label*="accept" i]',
                    '.onetrust-close-btn-handler', '#onetrust-accept-btn-handler',
                    '#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
                    '.cky-btn-accept', '.cookie-accept', '.btn-close-popup',
                    '.popup-close', '.close-modal', '.mfp-close', '.fancybox-close-small',
                    '.elementor-popup-modal .dialog-close-button', '.ant-modal-close'
                ];
                selectors.forEach(sel => {
                    try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                });
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua', 'allow all'].includes(txt)) {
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
                print(f"  [OK  ] {slug:24s} | attempt={attempt} | {v_msg}", flush=True)
                return {
                    "status": "SUCCESS",
                    "region": region,
                    "slug": slug,
                    "short_name": short_name,
                    "name": full_name,
                    "url": url,
                    "domain": url.replace("https://", "").replace("http://", "").rstrip("/"),
                    "location": loc,
                    "industry": "xe-du-lich",
                    "industry_name": "Xe Du Lịch",
                    "vibe": vibe,
                    "desc": desc,
                    "image": f"Anh_Chup_Website/{slug}.png",
                    "img_full": f"Kho_Anh_Webp/{slug}_full.webp",
                    "thumb": f"Kho_Anh_Webp/{slug}_thumb.webp",
                    "fb_img": f"Kho_Anh_Webp/{slug}_fb.png",
                    "verify_msg": v_msg,
                }
            else:
                print(f"  [WARN] {slug:24s} | attempt={attempt} | QA FAIL: {v_msg}", flush=True)
        except Exception as e:
            print(f"  [ERR ] {slug:24s} | attempt={attempt} | {str(e)[:120]}", flush=True)
            try:
                page.close()
            except Exception:
                pass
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

        print("=== CAPTURING VIETNAM (TARGET: 20) ===", flush=True)
        for item in VN_PRIMARY + VN_BACKUP:
            if len(vn_ok) >= 20:
                break
            res = capture_one(context, item, "vn")
            all_logs.append(res)
            if res["status"] == "SUCCESS":
                vn_ok.append(res)

        print("\n=== CAPTURING INTERNATIONAL (TARGET: 10) ===", flush=True)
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
        item["id"] = f"xdl{idx:02d}"
        curated.append(item)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"vn_count": len(vn_ok), "intl_count": len(intl_ok), "curated": curated, "logs": all_logs}, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    print(f"\n=== DONE in {elapsed:.1f}s: VN={len(vn_ok)}/20 | INTL={len(intl_ok)}/10 | TOTAL={len(curated)}/30 ===", flush=True)

if __name__ == "__main__":
    main()
