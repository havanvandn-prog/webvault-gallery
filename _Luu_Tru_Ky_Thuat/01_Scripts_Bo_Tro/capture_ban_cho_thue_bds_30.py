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
OUT_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "ban_cho_thue_bds_30_capture_audit.json")
os.makedirs(ANH_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)

VN_PRIMARY = [
    ("bctbds_onehousing", "OneHousing", "OneHousing — Nền Tảng Mua Bán & Chuyển Nhượng BĐS", "https://onehousing.vn/", "Toàn quốc", "PropTech #1 • Mua Bán & Định Giá", "Giao diện hiện đại chuẩn công nghệ BĐS: thanh tìm kiếm mua bán/chuyển nhượng trực quan ngay Hero, công cụ định giá nhà và giỏ hàng xác thực."),
    ("bctbds_homedy", "Homedy", "Homedy — Sàn Giao Dịch Mua Bán & Cho Thuê BĐS", "https://homedy.com/", "Toàn quốc", "Sàn Trực Quan • Bộ Lọc Thông Minh", "Cấu trúc sàn giao dịch sạch sẽ, phân tách rõ Mua Bán / Cho Thuê / Dự Án, thẻ tin hiển thị đầy đủ giá, diện tích và vị trí dễ quét."),
    ("bctbds_meeyland", "Meey Land", "Meey Land — Cổng Thông Tin BĐS Công Nghệ", "https://meeyland.com/", "Toàn quốc", "PropTech Đa Nền Tảng • Bản Đồ Số", "Nền tảng công nghệ BĐS tích hợp bản đồ quy hoạch, bộ lọc mua bán/cho thuê chi tiết và khối tin nổi bật tối ưu chuyển đổi."),
    ("bctbds_rever", "Rever", "Rever — Môi Giới Công Nghệ Mua Bán & Cho Thuê", "https://rever.vn/", "TP.HCM & Hà Nội", "Môi Giới Công Nghệ • UI Sạch Đẹp", "Thiết kế sang trọng, gọn gàng cho mô hình môi giới công nghệ: nổi bật tab Mua / Thuê, ảnh nhà thực tế chất lượng cao và nút đặt lịch xem nhà."),
    ("bctbds_mogi", "Mogi.vn", "Mogi.vn — Sàn Tìm Kiếm Nhà Đất Bán & Cho Thuê", "https://mogi.vn/", "Toàn quốc", "Sàn Giao Dịch Lớn • SEO Mạnh", "Bố cục tối ưu tìm kiếm nhà đất mua bán và cho thuê trên toàn quốc, có mục review khu vực và biểu đồ giá tham khảo tăng độ tin cậy."),
    ("bctbds_moso", "Moso", "Moso — Bản Đồ Nhà Đất Xác Thực Bán & Cho Thuê", "https://moso.vn/", "Toàn quốc", "Bản Đồ Xác Thực • Chống Tin Ảo", "Giao diện hiện đại nhấn mạnh thông điệp nhà thật giá thật, thanh tìm kiếm nhanh theo quận/huyện và danh mục bán/cho thuê mạch lạc."),
    ("bctbds_vinhomesmarket", "Vinhomes Market", "Vinhomes Market — Sàn BĐS Trực Tuyến Vinhomes", "https://market.vinhomes.vn/", "Toàn quốc", "Sàn Chủ Đầu Tư • Mua Bán & Thuê", "Chuẩn mực giao diện thương mại điện tử BĐS cho căn hộ và thấp tầng: phân loại giỏ hàng sơ cấp, chuyển nhượng và cho thuê cực kỳ rõ ràng."),
    ("bctbds_radanhadat", "Rada Nhà Đất", "Rada Nhà Đất — Định Giá & Giao Dịch BĐS", "https://radanhadat.vn/", "Toàn quốc", "PropTech Định Giá • Bộ Lọc Sâu", "Website mua bán & cho thuê kết hợp dữ liệu quy hoạch và lịch sử giá, giao diện sáng thoáng, dễ thao tác cho cả người mua ở thực và đầu tư."),
    ("bctbds_saigonluxury", "Saigon Luxury", "Saigon Luxury — Biệt Thự & Căn Hộ Hạng Sang", "https://saigonluxury.com.vn/", "TP.HCM", "Luxury Brokerage • Biệt Thự & Penthouse", "Phong cách môi giới BĐS hạng sang nổi bật hình ảnh biệt thự, penthouse cao cấp tại TP.HCM, giỏ hàng bán & cho thuê tinh tuyển và CTA tư vấn rõ."),
    ("bctbds_savillsvn", "Savills Việt Nam", "Savills Việt Nam — Mua Bán & Cho Thuê BĐS Cao Cấp", "https://www.savills.com.vn/", "TP.HCM & Hà Nội", "Chuẩn Quốc Tế • Tư Vấn & Môi Giới", "Giao diện thương hiệu tư vấn BĐS toàn cầu tại Việt Nam với cấu trúc tin cậy cao, thanh tìm kiếm BĐS mua/thuê gọn gàng và báo cáo thị trường uy tín."),
    ("bctbds_cbrevn", "CBRE Việt Nam", "CBRE Việt Nam — Tư Vấn & Cho Thuê BĐS", "https://www.cbrevietnam.com/", "TP.HCM & Hà Nội", "Doanh Nghiệp & Thương Mại • Chuẩn Global", "Thiết kế chuẩn tập đoàn BĐS quốc tế với bảng màu xanh lục nhận diện mạnh, phân tách rõ mảng văn phòng, nhà ở, công nghiệp và form liên hệ chuyên gia."),
    ("bctbds_visreal", "Visreal", "Visreal — Môi Giới Bán & Cho Thuê Căn Hộ Cao Cấp", "https://visreal.vn/", "TP.HCM", "Chuyên Căn Hộ Cao Cấp • CRO Tốt", "Bố cục thực chiến chuyên bán và cho thuê căn hộ cao cấp TP.HCM: bộ lọc theo dự án/phòng ngủ trực diện, thẻ căn hộ rõ giá và nút liên hệ nhanh."),
    ("bctbds_iqivietnam", "IQI Vietnam", "IQI Vietnam — Môi Giới BĐS Cao Cấp & Quốc Tế", "https://iqivietnam.com/", "TP.HCM & Hà Nội", "Đại Lý Quốc Tế • Thương Hiệu Mạnh", "Website sàn phân phối và môi giới BĐS quốc tế hiện đại, trình bày mạch lạc dự án, giỏ hàng chuyển nhượng và năng lực đội ngũ tư vấn."),
    ("bctbds_achievereal", "Achieve Realty VN", "Achieve Realty VN — Bán & Cho Thuê Thủ Thiêm", "https://achievereal.com/", "TP.HCM", "Chuyên Khu Đông • Song Ngữ Anh-Việt", "Thiết kế chuyên nghiệp phục vụ cả khách Việt và khách nước ngoài tìm mua/thuê căn hộ khu vực Thủ Thiêm – TP.HCM với bộ lọc rõ ràng."),
    ("bctbds_cvr", "CVR (Central Vietnam Realty)", "CVR — Mua Bán & Cho Thuê BĐS Đà Nẵng", "https://cvr.com.vn/", "Đà Nẵng & Miền Trung", "BĐS Miền Trung • Biệt Thự & Căn Hộ", "Mẫu xuất sắc cho môi giới khu vực Đà Nẵng – Hội An: thanh tìm kiếm Mua/Thuê ngay Hero, hình ảnh biệt thự biển bắt mắt và độ tin cậy cao."),
    ("bctbds_hoozing", "Hoozing", "Hoozing — Nền Tảng Cho Thuê & Mua Bán Căn Hộ", "https://hoozing.com/", "TP.HCM", "Startup PropTech • Chuyên Căn Hộ", "Giao diện trẻ trung, trực quan chuyên mảng cho thuê và mua bán căn hộ tại TP.HCM, nổi bật thanh tìm kiếm theo dự án và tiện ích đi kèm."),
    ("bctbds_havilandhouse", "Haviland House", "Haviland House — Cho Thuê Căn Hộ & Văn Phòng", "https://havilandhouse.com/", "Đà Nẵng", "Vận Hành & Cho Thuê • Giao Diện Sáng", "Website cho thuê căn hộ dịch vụ, phòng trọ cao cấp và văn phòng tại Đà Nẵng với bố cục danh mục rõ ràng, bảng giá minh bạch và CTA đặt lịch xem."),
    ("bctbds_chothuenha", "ChoThuêNhà.com.vn", "ChoThuêNhà.com.vn — Cho Thuê Nhà Nguyên Căn", "https://chothuenha.com.vn/", "TP.HCM & Hà Nội", "Chuyên Mảng Thuê • CRO Google Ads", "Cấu trúc cực kỳ hiệu quả cho từ khóa cho thuê nhà nguyên căn, mặt bằng và tòa nhà: phân chia theo quận, khoảng giá và cam kết thông tin thật."),
    ("bctbds_maisonoffice", "Maison Office", "Maison Office — Cho Thuê Văn Phòng & Tòa Nhà", "https://maisonoffice.vn/", "Hà Nội & TP.HCM", "Văn Phòng Cho Thuê • B2B Chuyên Nghiệp", "Chuẩn mực website cho thuê văn phòng và tòa nhà nguyên căn tại Hà Nội & TP.HCM: bộ lọc hạng A/B/C, diện tích, giá thuê và form nhận báo giá nhanh."),
    ("bctbds_housingsgn", "Housing Saigon", "Housing Saigon — Cho Thuê Căn Hộ & Biệt Thự", "https://housingsgn.com/", "TP.HCM", "Expat Rentals • Sạch & Tinh Tế", "Giao diện sáng thoáng chuyên cho thuê căn hộ cao cấp và biệt thự cho chuyên gia nước ngoài tại TP.HCM, hình ảnh thực tế sắc nét và bộ lọc gọn."),
]

VN_BACKUP = [
    ("bctbds_cityapartment", "City Apartment", "City Apartment — Cho Thuê Căn Hộ Cao Cấp", "https://cityapartment.vn/", "TP.HCM", "Chuyên Cho Thuê • Giỏ Hàng Dự Án", "Tập trung sâu mảng cho thuê căn hộ cao cấp trung tâm TP.HCM với bộ lọc theo tên dự án, số phòng ngủ và mức giá thuê trực diện."),
    ("bctbds_jinjoohome", "JinJoo Home", "JinJoo Home — Căn Hộ Cho Thuê & Co-living", "https://jinjoohome.com/", "TP.HCM", "Co-living Hiện Đại • Trẻ Trung", "Phong cách thiết kế trẻ trung cho mô hình căn hộ dịch vụ và co-living, làm nổi bật tiện ích sống và quy trình đặt phòng xem nhà nhanh."),
    ("bctbds_officesaigon", "Office Saigon", "Office Saigon — Hệ Thống Cho Thuê Văn Phòng", "https://www.officesaigon.vn/", "TP.HCM", "SEO Top #1 • Văn Phòng TP.HCM", "Bố cục giàu thông tin và tối ưu chuyển đổi cho dịch vụ cho thuê văn phòng TP.HCM, nổi bật công cụ so sánh tòa nhà và tư vấn miễn phí."),
    ("bctbds_kimquanggroup", "Kim Quang Group", "Kim Quang Group — Văn Phòng & Tòa Nhà Cho Thuê", "https://kimquanggroup.vn/", "TP.HCM", "BĐS Thương Mại • Danh Mục Rõ Ràng", "Chuyên cho thuê văn phòng, tòa nhà nguyên căn và mặt bằng kinh doanh tại TP.HCM với hệ thống phân loại quận trung tâm rõ ràng."),
    ("bctbds_houze", "Houze", "Houze — Nền Tảng Giao Dịch & Môi Giới BĐS", "https://houze.vn/", "TP.HCM", "Hệ Sinh Thái BĐS • UI Hiện Đại", "Giao diện công nghệ sạch sẽ cho hệ sinh thái môi giới, phân phối và quản lý vận hành BĐS với cấu trúc thông tin mạch lạc."),
    ("bctbds_guland", "Guland", "Guland — Bản Đồ Quy Hoạch & Mua Bán Nhà Đất", "https://guland.vn/", "Toàn quốc", "Bản Đồ Quy Hoạch • Công Cụ Tra Cứu", "Kết hợp công cụ xem bản đồ quy hoạch với sàn tin đăng mua bán nhà đất, tạo lực hút traffic tự nhiên rất mạnh cho khách đầu tư."),
    ("bctbds_cenhomes", "CenHomes", "CenHomes — Sàn Giao Dịch BĐS Cen Land", "https://cenhomes.vn/", "Toàn quốc", "Sàn Giao Dịch Lớn • Định Giá Online", "Nền tảng mua bán và chuyển nhượng BĐS của Cen Land tích hợp tra cứu giá nhà và danh mục dự án phân phối trên toàn quốc."),
    ("bctbds_datxanhservices", "Đất Xanh Services", "Đất Xanh Services — Dịch Vụ Môi Giới BĐS", "https://datxanhservices.vn/", "Toàn quốc", "Tập Đoàn BĐS • Quy Mô Toàn Quốc", "Website tập đoàn dịch vụ môi giới BĐS quy mô lớn với bố cục chuẩn doanh nghiệp, làm nổi bật hệ thống phân phối và số liệu năng lực."),
]

INTL_PRIMARY = [
    ("bctbds_compass", "Compass", "Compass — Modern Buy, Rent & Sell Platform", "https://www.compass.com/", "Hoa Kỳ", "Global Benchmark • UI/UX Buy & Rent #1", "Chuẩn mực hàng đầu thế giới về thiết kế nền tảng mua bán & cho thuê BĐS: tối giản sang trọng, chuyển đổi tab Buy/Rent tức thì và ảnh kiến trúc sắc nét."),
    ("bctbds_blueground", "Blueground", "Blueground — Furnished Apartments for Rent", "https://www.theblueground.com/", "Toàn cầu", "Modern Rentals • UX Đặt Thuê Mượt", "Siêu phẩm UI/UX cho mảng cho thuê căn hộ full nội thất toàn cầu: thanh tìm kiếm theo thành phố & ngày nhận nhà cực gọn, hình ảnh không gian ấm cúng."),
    ("bctbds_rightmove", "Rightmove", "Rightmove — UK Property Portal (Buy & Rent)", "https://www.rightmove.co.uk/", "Anh Quốc", "Portal #1 Anh Quốc • Tốc Độ & Tiện Dụng", "Cổng thông tin mua bán & cho thuê BĐS lớn nhất nước Anh: Hero tối giản tập trung tuyệt đối vào 2 nút For Sale / To Rent giúp giảm tối đa ma sát tìm kiếm."),
    ("bctbds_pacaso", "Pacaso", "Pacaso — Luxury Vacation Home Co-Ownership", "https://www.pacaso.com/", "Hoa Kỳ", "PropTech Hạng Sang • Kể Chuyện Trực Quan", "Thiết kế PropTech hiện đại cho biệt thự nghỉ dưỡng cao cấp, kết hợp ảnh không gian điện ảnh, giải thích mô hình sở hữu trực quan và CTA chốt lead sắc nét."),
    ("bctbds_flyhomes", "Flyhomes", "Flyhomes — AI-Powered Home Search & Buying", "https://www.flyhomes.com/", "Hoa Kỳ", "AI PropTech • Giao Diện Sáng & Hiện Đại", "Nền tảng tìm kiếm và mua nhà ứng dụng AI tại Mỹ với giao diện tươi mới, bố cục thẻ tính năng sạch sẽ và cách trình bày lợi ích người mua cực kỳ thuyết phục."),
    ("bctbds_ninetynineco", "99.co", "99.co — Modern Property Search Buy & Rent", "https://www.99.co/", "Singapore", "PropTech Đông Nam Á • UX Bản Đồ Đỉnh", "Mẫu tham khảo cực gần thị trường Việt Nam từ Singapore: giao diện mua/thuê căn hộ siêu sạch, bộ lọc thông minh và thẻ tin đăng trực quan dễ đọc."),
    ("bctbds_engelvoelkers", "Engel & Völkers", "Engel & Völkers — Global Luxury Real Estate", "https://www.engelvoelkers.com/", "Đức / Toàn cầu", "Luxury Brokerage • Chuẩn Châu Âu", "Thương hiệu môi giới BĐS hạng sang toàn cầu của Đức: bố cục sang trọng, điểm nhấn đỏ-trắng đặc trưng, thanh tìm kiếm Mua/Thuê tinh tế và độ uy tín cao."),
    ("bctbds_elliman", "Douglas Elliman", "Douglas Elliman — Luxury Homes & Rentals", "https://www.elliman.com/", "Hoa Kỳ", "New York Luxury • Editorial & Listing", "Phong cách môi giới BĐS cao cấp New York kết hợp hoàn hảo giữa ảnh tạp chí kiến trúc và bộ lọc tìm kiếm nhà bán/cho thuê sắc nét."),
    ("bctbds_knightfrank", "Knight Frank", "Knight Frank — Global Residential & Commercial", "https://www.knightfrank.com/", "Anh / Toàn cầu", "Global Advisory • Sang Trọng & Đẳng Cấp", "Website hãng tư vấn & môi giới BĐS hàng đầu Anh Quốc: typography tinh tế, phân nhánh rõ Residential/Commercial và khối báo cáo nghiên cứu tạo niềm tin."),
    ("bctbds_inigo", "Inigo", "Inigo — Historic & Architectural Homes", "https://inigo.com/", "Anh Quốc", "Boutique Editorial • Gu Thẩm Mỹ Đỉnh Cao", "Nguồn cảm hứng thẩm mỹ nghệ thuật cho website môi giới BĐS boutique: trình bày từng ngôi nhà như một tác phẩm kiến trúc với nhịp khoảng trắng cực đẹp."),
]

INTL_BACKUP = [
    ("bctbds_savillsglobal", "Savills Global", "Savills Global — Property Sales & Lettings", "https://www.savills.com/", "Anh / Toàn cầu", "Global Portal • Mua Bán & Cho Thuê", "Phiên bản toàn cầu của Savills với hệ thống tìm kiếm BĐS bán và cho thuê đa quốc gia, bố cục gọn gàng và nhận diện thương hiệu vàng-đen kinh điển."),
    ("bctbds_themodernhouse", "The Modern House", "The Modern House — Architectural Homes", "https://www.themodernhouse.com/", "Anh Quốc", "Minimalist Architecture • Editorial #1", "Website môi giới nhà kiến trúc hiện đại nổi tiếng thế giới với phong cách tối giản, ảnh lớn tràn viền và trải nghiệm duyệt danh sách như tạp chí."),
    ("bctbds_corcoran", "Corcoran", "Corcoran — Residential Sales & Rentals", "https://www.corcoran.com/", "Hoa Kỳ", "Luxury Residential • Tìm Kiếm Trực Diện", "Thương hiệu môi giới nhà ở lớn tại Mỹ với thanh tìm kiếm Buy/Rent/New Developments tinh gọn ngay đầu trang và bộ lọc khu vực cực mượt."),
    ("bctbds_barnes", "BARNES International", "BARNES International — Luxury Real Estate", "https://www.barnes-international.com/", "Pháp / Toàn cầu", "French Luxury • Biệt Thự & Căn Hộ", "Phong cách môi giới BĐS hạng sang kiểu Pháp thanh lịch, lưới hiển thị bất động sản cân đối và tối ưu trải nghiệm cho khách hàng thượng lưu."),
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
                    '.elementor-popup-modal .dialog-close-button', '.ant-modal-close',
                    'button[data-testid*="cookie" i]', 'button[id*="accept" i]'
                ];
                selectors.forEach(sel => {
                    try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                });
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua', 'allow all', 'accept & continue'].includes(txt)) {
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
                    "industry": "ban-cho-thue-bat-dong-san",
                    "industry_name": "Bán & Cho Thuê BĐS",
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
        item["id"] = f"bct{idx:02d}"
        curated.append(item)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"vn_count": len(vn_ok), "intl_count": len(intl_ok), "curated": curated, "logs": all_logs}, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    print(f"\n=== DONE in {elapsed:.1f}s: VN={len(vn_ok)}/20 | INTL={len(intl_ok)}/10 | TOTAL={len(curated)}/30 ===", flush=True)

if __name__ == "__main__":
    main()
