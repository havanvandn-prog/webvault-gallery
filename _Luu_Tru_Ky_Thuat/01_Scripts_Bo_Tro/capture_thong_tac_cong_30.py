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
OUT_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thong_tac_cong_30_capture_audit.json")
os.makedirs(ANH_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)

VN_PRIMARY = [
    ("ttc_alothongtac", "Alo Thông Tắc", "Alo Thông Tắc — Hệ Thống Thông Tắc & Hút Bể Phốt Toàn Quốc", "https://alothongtac.com/", "Toàn quốc", "Hệ Thống Toàn Quốc • CRO Rõ", "Giao diện sáng sạch chuyên nghiệp cho chuỗi dịch vụ thông tắc cống, bồn cầu và hút bể phốt phủ sóng nhiều tỉnh thành, nổi bật hotline 24/7 và bảng giá minh bạch."),
    ("ttc_thongconghutbephot", "Trung Hiếu", "Trung Hiếu — Thông Cống & Hút Bể Phốt 24/7", "https://thongconghutbephot.vn/", "Hà Nội & TP.HCM", "Khẩn Cấp 24/7 • Bảo Hành Dài", "Bố cục trực diện tối ưu Google Ads: nhấn mạnh cam kết có mặt sau 15 phút, công nghệ không đục phá bằng máy lò xo và phiếu bảo hành rõ ràng."),
    ("ttc_hutbephothoangcuong", "Hoàng Cường", "Hoàng Cường — Môi Trường Thoát Nước & Hút Bể Phốt", "https://hutbephothoangcuong.vn/", "Hà Nội, Bắc Ninh & Toàn quốc", "Thương Hiệu Lớn • Chuẩn SEO", "Website môi trường thoát nước đầu ngành với hệ thống chi nhánh phủ rộng miền Bắc, phân tách rõ từng dịch vụ hút bể phốt, thông tắc bồn cầu và nạo vét hố ga."),
    ("ttc_huthamcauthongnghet", "Hút Hầm Cầu Thông Nghẹt", "Hút Hầm Cầu Thông Nghẹt — Dịch Vụ Vệ Sinh Đô Thị", "https://huthamcauthongnghet.vn/", "TP.HCM & Miền Nam", "Chuyên Miền Nam • Báo Giá Rõ", "Cấu trúc dịch vụ mạch lạc cho khu vực TP.HCM và miền Nam: khối dịch vụ trọng tâm, quy trình thi công 5 bước và CTA gọi nhanh dễ thao tác."),
    ("ttc_thongcongnghetuytin", "Thông Cống Nghẹt Uy Tín", "Thông Cống Nghẹt Uy Tín — Hút Hầm Cầu Chuyên Nghiệp", "https://thongcongnghetuytin.com.vn/", "TP.HCM & Miền Nam", "SEO Mạnh • Quy Trình Chuẩn", "Thiết kế tối ưu chuyển đổi với dải cam kết không đục phá ngay Hero, minh họa trang thiết bị xe bồn chuyên dụng và bảng giá tham khảo dễ quét."),
    ("ttc_moitruongdothanh", "Môi Trường Đô Thành", "Môi Trường Đô Thành — Hút Hầm Cầu & Nạo Vét Hố Ga", "https://moitruongdothanh.com/", "TP.HCM & Miền Nam", "Doanh Nghiệp & KCN • Uy Tín", "Mẫu tiêu biểu hướng đến cả hộ gia đình và nhà xưởng/khu công nghiệp: trình bày rõ năng lực xe hút, dịch vụ nạo vét hố ga và xuất hóa đơn VAT."),
    ("ttc_moitruongdothixanh", "Môi Trường Đô Thị Xanh", "Môi Trường Đô Thị Xanh — Hút Bể Phốt & Thông Cống", "https://moitruongdothixanh.com.vn/", "Toàn quốc", "Phủ Sóng Toàn Quốc • UI Gọn", "Nhận diện xanh lá đồng bộ ngành môi trường, danh mục dịch vụ thông tắc cống, bồn cầu và hút bể phốt chia khối rõ ràng kèm tư vấn miễn phí."),
    ("ttc_thongcongnghethhc", "Thông Cống Nghẹt HHC", "Thông Cống Nghẹt Hút Hầm Cầu — Dịch Vụ TP.HCM", "https://thongcongnghethuthamcau.com/", "TP.HCM", "Nội Thành TP.HCM • Chốt Gọi Nhanh", "Trang dịch vụ tập trung cao cho từ khóa hút hầm cầu và thông cống nghẹt tại TP.HCM, làm nổi bật ưu điểm xe hút chân không và cam kết đúng khối lượng."),
    ("ttc_huthamcaulelinh", "Lê Linh", "Hút Hầm Cầu Lê Linh — Thông Nghẹt Sài Gòn", "https://huthamcaulelinh.com/", "TP.HCM", "Dịch Vụ Địa Phương • CTA Nổi", "Bố cục thực chiến cho đội thợ địa phương tại Sài Gòn: hotline tương phản mạnh ngay đầu trang, danh sách quận hỗ trợ và phản hồi khách hàng thực tế."),
    ("ttc_huthamcau247", "Hút Hầm Cầu 247", "Hút Hầm Cầu 247 — Phục Vụ Đồng Nai & Phía Nam", "https://huthamcau247.vn/", "Đồng Nai & Miền Nam", "Khu Vực Đông Nam Bộ • 24/7", "Thiết kế sạch sẽ chuyên khu vực Biên Hòa, Long Thành, Nhơn Trạch với cấu trúc trang chuẩn SEO địa phương và bảng giá hút hầm cầu trực quan."),
    ("ttc_vietanhgroup24h", "Việt Anh Group 24h", "Việt Anh Group 24h — Thông Tắc & Hút Bể Phốt", "https://vietanhgroup24h.com/", "Hà Nội & Miền Bắc", "Đội Ngũ Lớn • Cam Kết Minh Bạch", "Website thương hiệu Việt Anh nhấn mạnh tính minh bạch giá trước khi làm, máy móc hiện đại không đục phá và hệ thống văn phòng rõ ràng tại Hà Nội."),
    ("ttc_hutbephotvietphat24h", "Việt Phát 24h", "Việt Phát 24h — Hút Bể Phốt & Thông Tắc Cống", "https://hutbephotvietphat24h.com/", "Toàn quốc", "Dịch Vụ Đa Tỉnh • Form Nhanh", "Cấu trúc cân đối gồm banner khẩn cấp, khối 6 dịch vụ chính (thông tắc cống, bồn cầu, chậu rửa, hút bể phốt), quy trình thi công và form đặt lịch."),
    ("ttc_dichvumoitruongxanh", "Dịch Vụ Môi Trường Xanh", "Dịch Vụ Môi Trường Xanh — Thông Tắc & Hút Hầm Cầu", "https://dichvumoitruongxanh.com/", "Toàn quốc", "Chuẩn SEO • Nội Dung Chuyên Sâu", "Trang web mạnh về SEO toàn quốc, kết hợp khối dịch vụ cấp tốc với thư viện hướng dẫn xử lý tắc nghẽn tại nhà giúp tăng độ tin cậy thương hiệu."),
    ("ttc_hutbephothaiphongvn", "Hút Bể Phốt Hải Phòng", "Hút Bể Phốt Hải Phòng — Thông Tắc Cống 24/7", "https://hutbephothaiphongvn.com/", "Hải Phòng", "Local SEO Mạnh • Rõ Bảng Giá", "Mẫu dịch vụ địa phương hiệu quả tại Hải Phòng: phân tách rõ dịch vụ hộ gia đình và công ty, nổi bật số hotline trực tuyến và ảnh thi công thực tế."),
    ("ttc_moitruongminhtam", "Môi Trường Minh Tâm", "Môi Trường Minh Tâm — Hút Bể Phốt & Thông Tắc Cống", "https://moitruongminhtam.vn/", "Toàn quốc", "Thương Hiệu Rõ • Bố Cục Sạch", "Website vệ sinh môi trường có độ hoàn thiện tốt với hệ thống thẻ dịch vụ đồng đều, nhấn mạnh chế độ bảo hành dài hạn và đội xe chuyên dụng đa dung tích."),
    ("ttc_ctymoitruonghanoi", "Môi Trường Hà Nội", "Công Ty Môi Trường Hà Nội — Hút Bể Phốt Uy Tín", "https://ctymoitruonghanoi.net/", "Hà Nội", "Chuyên Hà Nội • Quy Trình 5 Bước", "Bố cục quen thuộc và dễ dùng cho khách Hà Nội đang gặp sự cố gấp: tiêu đề nêu rõ cam kết xử lý triệt để, chi nhánh theo quận và bảng giá tham khảo."),
    ("ttc_thongtaccongnet", "Hoàng Long", "Hút Bể Phốt Hoàng Long — Thông Tắc Cống & Hút Bể Phốt", "https://thongtaccong.net.vn/", "Hà Nội & Miền Bắc", "SEO Top • Thiết Bị Hiện Đại", "Một trong những website hút bể phốt – thông tắc cống có thứ hạng tốt tại miền Bắc, nổi bật hình ảnh xe hút chân không, máy lò xo và số liệu công trình."),
    ("ttc_tanphatenvico", "Tấn Phát Envico", "Tấn Phát Envico — Vệ Sinh Môi Trường Toàn Quốc", "https://tanphatenvico.com/", "Toàn quốc", "Phủ 3 Miền • Năng Lực B2B", "Thiết kế gọn gàng cho công ty môi trường hoạt động khắp Hà Nội, Đà Nẵng và TP.HCM, kết hợp phục vụ dân dụng với gói xử lý chất thải công nghiệp."),
    ("ttc_thongcongnghetgiarevn", "Thông Cống Nghẹt Giá Rẻ VN", "Thông Cống Nghẹt Giá Rẻ VN — Vệ Sinh Môi Trường", "https://thongcongnghetgiarevn.com/", "TP.HCM & Miền Nam", "CRO Thực Dụng • Dễ Gọi", "Cấu trúc landing dịch vụ rõ ràng với bảng giá theo mét dài và dung tích xe hút, cam kết bảo hành và danh sách khu vực hỗ trợ nhanh chóng."),
    ("ttc_huthamcaunghet", "Môi Trường 365", "Môi Trường 365 — Hút Hầm Cầu & Thông Cống Nghẹt", "https://huthamcau-thongcongnghet.com/", "Miền Nam", "Miền Nam • Phục Vụ 365 Ngày", "Nhấn mạnh khả năng phục vụ xuyên suốt lễ Tết tại các tỉnh phía Nam, trình bày ngắn gọn lợi ích không đục phá và tư vấn khảo sát miễn phí."),
]

VN_BACKUP = [
    ("ttc_moitruongxanh24h", "Môi Trường Xanh 24h", "Môi Trường Xanh 24h — Vệ Sinh Đô Thị", "https://moitruongxanh24h.vn/", "Toàn quốc", "Toàn Quốc • Xử Lý Mùi & Cống", "Giao diện sáng, bảng màu xanh dương – xanh lá sạch sẽ cho dịch vụ thông tắc cống, hút hầm cầu và khử mùi hôi nhà vệ sinh 24/7."),
    ("ttc_thonghutbephotvn", "Môi Trường Số 1 (T&T)", "Môi Trường Đô Thị Số 1 (T&T) — Hút Bể Phốt & Thông Tắc", "https://thonghutbephot.vn/", "Hà Nội & Miền Bắc", "Hà Nội • Khẩn Cấp Không Đục Phá", "Mẫu dịch vụ lâu năm tại Hà Nội với đầy đủ thông tin công ty, cam kết xử lý nhanh cống nghẹt, bồn cầu và chậu rửa bát."),
    ("ttc_moitruongthanhdo", "Môi Trường Thành Đô", "Môi Trường Thành Đô — Hút Hầm Cầu & Thông Cống Nghẹt", "https://moitruongthanhdo.com/", "TP.HCM, Bình Dương, Đồng Nai", "Tam Giác Công Nghiệp • KCN", "Tập trung phục vụ khu vực TP.HCM, Bình Dương và Đồng Nai với thế mạnh nạo vét hố ga và hút hầm cầu cho nhà máy, chung cư."),
    ("ttc_hutbephotbinhminh", "Hút Bể Phốt Bình Minh", "Hút Bể Phốt Bình Minh — Thông Hút Chuyên Nghiệp", "https://hutbephotbinhminh.com/", "Hà Nội & Miền Bắc", "Miền Bắc • Bảng Giá Minh Bạch", "Bố cục sạch sẽ chuyên thông hút bể phốt và thông tắc đường ống, làm nổi bật chính sách báo giá rõ ràng và phiếu bảo hành chính hãng."),
    ("ttc_hutcong", "Môi Trường Quyết Thắng", "Môi Trường Quyết Thắng — Hút Hầm Cầu & Thông Cống", "https://hutcong.com/", "Toàn quốc", "Mạng Lưới Chi Nhánh Rộng", "Hệ thống dịch vụ có chi nhánh từ Bắc Ninh, Bình Dương đến Cần Thơ, trình bày rõ từng khu vực phục vụ và hạng mục thông tắc."),
    ("ttc_thongtachutbephotcom", "Thông Tắc Hút Bể Phốt", "Thông Tắc Hút Bể Phốt — Hệ Thống 24/7", "https://thongtachutbephot.com/", "Hà Nội & Miền Bắc", "Có Mặt 15 Phút • Gọi Nhanh", "Cấu trúc landing dịch vụ súc tích nhấn mạnh tốc độ điều phối thợ sau 15 phút và giải pháp không làm hỏng kết cấu nền nhà."),
    ("ttc_moitruonguytin247", "Môi Trường Gia Huy", "Môi Trường Đô Thị Gia Huy — Hút Hầm Cầu & Thông Tắc", "https://dichvumoitruonguytin247.com/", "Đà Nẵng & Miền Trung", "Đà Nẵng • Dịch Vụ 24/7", "Đại diện khu vực Đà Nẵng – Quảng Nam với giao diện dễ đọc, thông tin liên hệ nổi bật và danh sách dịch vụ thông tắc cống, bồn cầu đầy đủ."),
    ("ttc_urenco", "URENCO Hà Nội", "URENCO Hà Nội — Môi Trường Đô Thị Hà Nội", "https://urenco.com.vn/", "Hà Nội", "Đơn Vị Nhà Nước • Chuẩn Uy Tín", "Website chính thức của Công ty TNHH MTV Môi trường Đô thị Hà Nội — nguồn tham khảo chuẩn mực về phong cách cổng thông tin doanh nghiệp môi trường lớn."),
    ("ttc_ctymoitruongvesinh", "Công Ty Môi Trường Vệ Sinh", "Công Ty Môi Trường Vệ Sinh — Hút Bể Phốt & Thông Tắc", "https://ctymoitruongvesinh.com/", "Toàn quốc", "Đa Dịch Vụ • Xe Bồn Lớn", "Giới thiệu rõ đội xe hút chân không từ 1–20 khối, quy trình khảo sát miễn phí và hỗ trợ xuất hóa đơn đỏ cho cơ quan, doanh nghiệp."),
    ("ttc_hutbephot24hvn", "Hút Bể Phốt 24h VN", "Hút Bể Phốt 24h VN — Dịch Vụ Vệ Sinh Nhanh", "https://hutbephot24h.vn/", "Hà Nội & Toàn quốc", "Hỗ Trợ 24/7 • Đơn Giản Rõ Ràng", "Website dịch vụ tốc độ tải nhanh, bố cục gọn tập trung vào chuyển đổi cuộc gọi cho sự cố đầy bể phốt và nghẹt bồn cầu."),
]

INTL_PRIMARY = [
    ("ttc_jimsplumbing", "Jim's Plumbing", "Jim's Plumbing — Emergency Drain & Toilet Clearing", "https://www.jimsplumbing.com.au/", "Úc", "AU Franchise #1 • CRO Đỉnh", "Chuẩn mực chuyển đổi ngành dịch vụ khẩn cấp tại Úc: nổi bật cam kết có mặt trong 1 giờ, giá cố định minh bạch, đánh giá khách hàng và đặt lịch trực tuyến."),
    ("ttc_metrorod", "Metro Rod", "Metro Rod — Drain Unblocking & Tank Emptying", "https://www.metrorod.co.uk/", "Anh Quốc", "UK Leader • Tanker & Jetting", "Thương hiệu thông cống và hút hầm chứa hàng đầu Vương quốc Anh: điều hướng theo vấn đề cực thông minh, tách rõ khách gia đình và doanh nghiệp."),
    ("ttc_rotorooterca", "Roto-Rooter Canada", "Roto-Rooter Canada — Drain & Sewer Specialists", "https://www.rotorooter.ca/", "Canada", "North America Benchmark • Booking UI", "Phiên bản Canada của thương hiệu thông tắc cống kinh điển: hero tối giản tập trung ô nhập mã vùng, hotline 24/7 lớn và lưới dịch vụ thoát nước sắc nét."),
    ("ttc_unitedsewerseptic", "United Sewer & Septic", "United Sewer & Septic — Hydro Jetting & Septic", "https://unitedsewerseptic.com/", "Hoa Kỳ", "US Septic Specialist • Modern UI", "Giao diện hiện đại chuyên sâu cho thông cống áp lực cao (Hydro Jetting) và hút bể phốt tại Mỹ, nổi bật dải uy tín, ảnh xe chuyên dụng và CTA gọi gấp."),
    ("ttc_patersonseptic", "Paterson Septic", "Paterson Septic Service — Tank Pumping & Jetting", "https://www.patersonsepticservice.com/", "Canada", "Clean Trade UI • Septic Focus", "Mẫu thiết kế sạch đẹp dành riêng cho dịch vụ hút bể phốt và bảo trì hệ thống xử lý nước thải: phân cấp chữ rõ ràng, dễ tạo niềm tin ngay màn hình đầu."),
    ("ttc_plumblondon", "Plumb London", "Plumb London — Drain Unblocking & Plumbing", "https://www.plumblondon.com/", "Anh Quốc", "London Local #1 • UX Tối Giản", "Thiết kế tối giản chuẩn Anh Quốc, tách bạch rõ sửa chữa khẩn cấp với lịch bảo trì định kỳ, tích hợp khu vực phục vụ từng quận và bảng giá minh bạch."),
    ("ttc_aucklanddrains", "Auckland Drains", "Auckland Drains — 24/7 Drainage & CCTV", "https://www.aucklanddrains.co.nz/", "New Zealand", "Specialist Drain • Hiện Đại", "Website chuyên gia thoát nước New Zealand nổi bật ảnh thực tế máy nội soi cống CCTV, xe hút áp lực cao và quy trình xử lý rõ ràng từng bước."),
    ("ttc_drainageuk", "Drainage.co.uk", "Drainage.co.uk — Emergency Drain Clearance", "https://www.drainage.co.uk/", "Anh Quốc", "Exact Domain • CRO Rõ Ràng", "Cấu trúc trang đích chuẩn SEO & chuyển đổi cao cho dịch vụ thông cống khẩn cấp tại Anh, hiển thị chứng nhận an toàn và khu vực phục vụ chi tiết."),
    ("ttc_metropolitanplumbing", "Metropolitan Plumbing", "Metropolitan Plumbing — Blocked Drains 24/7 AU", "https://www.metropolitanplumbing.com.au/", "Úc", "AU Powerhouse • High-Trust UI", "Mạng lưới dịch vụ thông cống nghẹt 24/7 lớn tại Úc với bố cục tương phản mạnh, thanh gọi khẩn cấp cố định và danh mục dịch vụ trực quan."),
    ("ttc_lanesfordrains", "Lanes for Drains", "Lanes for Drains — UK Drainage & Wastewater", "https://www.lanesfordrains.co.uk/", "Anh Quốc", "Enterprise Drainage • B2B & B2C", "Chuẩn mực giao diện tập đoàn thoát nước và xử lý chất thải lỏng hàng đầu Anh Quốc: năng lực xe bồn quy mô lớn, độ tin cậy cao và điều hướng mượt."),
]

INTL_BACKUP = [
    ("ttc_dyno", "Dyno-Rod", "Dyno-Rod — Drain Clearance & Plumbing UK", "https://www.dyno.com/", "Anh Quốc", "National Brand • Bold Orange UI", "Thương hiệu thông cống nổi tiếng nhất Anh Quốc với tông cam nhận diện mạnh, khối Trustpilot rating ngay đầu trang và công cụ tìm thợ theo bưu chính."),
    ("ttc_cleanaway", "Cleanaway", "Cleanaway — Waste & Septic Liquid Management", "https://www.cleanaway.com.au/", "Úc", "Corporate Waste • Modern Design", "Tập đoàn quản lý chất thải và hút chất thải lỏng số 1 Úc với UI doanh nghiệp hiện đại, khoảng trắng thoáng và cách kể chuyện dịch vụ thuyết phục."),
    ("ttc_christheplumber", "Chris The Plumber", "Chris The Plumber — Emergency Drain & Septic", "https://www.christheplumber.co/", "Hoa Kỳ", "Boutique Local • Conversion UI", "Mẫu website nhà thầu địa phương hiện đại tại Mỹ: tập trung mạnh vào sự cố khẩn cấp, đánh giá 5 sao và nút đặt lịch nhanh thân thiện di động."),
    ("ttc_plumbuilt", "Plumbuilt", "Plumbuilt — Civil & Residential Drainage NZ", "https://www.plumbuilt.co.nz/", "New Zealand", "Clean Industrial • Editorial", "Thiết kế công nghiệp gọn đẹp cho đơn vị thoát nước dân dụng và hạ tầng tại New Zealand, hình ảnh thi công thật sắc nét và cấu trúc rõ ràng."),
    ("ttc_wecoseptic", "WeCo Septic", "WeCo Septic — Tank Pumping & Excavation", "https://www.wecoseptic.com/", "Hoa Kỳ", "Local Septic • High Contrast", "Bố cục thực chiến cho công ty hút bể phốt và xử lý đường ống tại Mỹ với các khối dịch vụ cô đọng, ảnh đội xe thật và form liên hệ nhanh."),
    ("ttc_drainrescueplumbers", "Drain Rescue", "Drain Rescue Plumbers — Blocked Drain & Sewer", "https://www.drainrescueplumbers.com/", "Canada", "Canada Leader • Clear Offer", "Nổi bật ưu đãi kiểm tra camera và cam kết xử lý tắc cống triệt để tại Canada, sử dụng màu sắc tương phản mạnh giúp tăng tỷ lệ bấm gọi."),
    ("ttc_benjaminfranklin", "Benjamin Franklin", "Benjamin Franklin Plumbing — Punctual Plumbers", "https://www.benjaminfranklinplumbing.com/", "Hoa Kỳ", "US Franchise • Brand Story", "Thương hiệu nổi tiếng Mỹ với cam kết đúng giờ tuyệt đối, cấu trúc phân nhánh dịch vụ cống/bồn cầu khoa học và biểu mẫu tìm chi nhánh tiện lợi."),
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
                    'button[data-testid*="cookie" i]', 'button[id*="accept" i]',
                    '.pum-close', '.popmake-close'
                ];
                selectors.forEach(sel => {
                    try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                });
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua', 'allow all', 'accept & continue', 'i accept'].includes(txt)) {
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
                    "domain": url.replace("https://", "").replace("http://", "").replace("www.", "").rstrip("/"),
                    "location": loc,
                    "industry": "thong-tac-cong-hut-be-phot",
                    "industry_name": "Thông Tắc Cống & Hút Bể Phốt",
                    "vibe": vibe,
                    "desc": desc,
                    "image": f"Anh_Chup_Website/{slug}.png",
                    "full": f"Kho_Anh_Webp/{slug}_full.webp",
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
        item["id"] = f"ttc{idx:02d}"
        curated.append(item)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"vn_count": len(vn_ok), "intl_count": len(intl_ok), "curated": curated, "logs": all_logs}, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - t0
    print(f"\n=== DONE in {elapsed:.1f}s: VN={len(vn_ok)}/20 | INTL={len(intl_ok)}/10 | TOTAL={len(curated)}/30 ===", flush=True)

if __name__ == "__main__":
    main()
