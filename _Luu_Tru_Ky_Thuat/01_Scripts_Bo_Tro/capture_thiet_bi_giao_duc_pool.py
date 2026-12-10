# -*- coding: utf-8 -*-
import os, sys, time, json

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
skill_path = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
sys.path.append(skill_path)

from capture_engine import setup_page_protection, capture_smart_clean, compress_tri_layer, verify_captured_image
from playwright.sync_api import sync_playwright

output_dir = os.path.join(BASE_DIR, "Anh_Chup_Website")
kho_webp_dir = os.path.join(BASE_DIR, "Kho_Anh_Webp")
metadata_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thiet_bi_giao_duc_pool_audit.json")

os.makedirs(output_dir, exist_ok=True)
os.makedirs(kho_webp_dir, exist_ok=True)

pool = [
    # === NHÓM 1 (VN): PHÒNG HỌC THÔNG MINH, MÀN HÌNH TƯƠNG TÁC & GIẢI PHÁP CÔNG NGHỆ GIÁO DỤC ===
    {
        "name": "Sao Mai Education — Giải Pháp Phòng Học Thông Minh & Thiết Bị Giáo Dục",
        "short_name": "Sao Mai Education",
        "url": "https://saomaiedu.com/",
        "domain": "saomaiedu.com",
        "slug": "tbgd_saomaiedu",
        "category": "Smart Classroom Solutions VN",
        "category_vn": "Phòng Học Thông Minh & Màn Hình Tương Tác — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Corporate EdTech • Chuyên Nghiệp • Bố Cục Dự Án B2B",
        "location": "TP. Hồ Chí Minh & Toàn Quốc",
        "desc": "Đơn vị hàng đầu cung cấp giải pháp phòng học thông minh, màn hình tương tác và thiết bị giáo dục chuyển đổi số. Giao diện sạch hiện đại, phân tách rõ sản phẩm, giải pháp theo cấp học và hồ sơ dự án."
    },
    {
        "name": "Maxhub Việt Nam — Màn Hình Tương Tác Thông Minh Cho Giáo Dục & Hội Họp",
        "short_name": "Maxhub Việt Nam",
        "url": "https://maxhubvietnam.vn/",
        "domain": "maxhubvietnam.vn",
        "slug": "tbgd_maxhub",
        "category": "Interactive Display Brand VN",
        "category_vn": "Màn Hình Tương Tác Thông Minh — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Tech Flagship • Visual Sắc Nét • CTA Báo Giá Rõ",
        "location": "Hà Nội & TP.HCM",
        "desc": "Website đại diện thương hiệu màn hình tương tác Maxhub tại Việt Nam. Thiết kế công nghệ hiện đại, nổi bật thông số 4K/AI, khối ứng dụng giáo dục trực quan và nút nhận tư vấn nhanh chuẩn Google Ads."
    },
    {
        "name": "Kamnex — Hệ Sinh Thái Thiết Bị Giáo Dục & Phòng Học Thông Minh",
        "short_name": "Kamnex Smart Education",
        "url": "https://kamnex.com/",
        "domain": "kamnex.com",
        "slug": "tbgd_kamnex",
        "category": "AV & Smart Classroom VN",
        "category_vn": "Thiết Bị Phòng Học Thông Minh & Hội Nghị — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "B2B Tech Catalog • Danh Mục Khoa Học • Tin Cậy Cao",
        "location": "Hà Nội & TP.HCM",
        "desc": "Nhà cung cấp màn hình tương tác, camera lớp học, âm thanh giảng đường và tủ sạc thiết bị. Bố cục chuẩn B2B với thanh danh mục dễ tra cứu, nổi bật năng lực dự án và nút báo giá xuyên suốt."
    },
    {
        "name": "Starview Asia — Màn Hình Tương Tác & Giải Pháp Hiển Thị Giáo Dục",
        "short_name": "Starview Asia",
        "url": "https://starviewint.asia/",
        "domain": "starviewint.asia",
        "slug": "tbgd_starview",
        "category": "Interactive Display & AV VN",
        "category_vn": "Giải Pháp Hiển Thị & Lớp Học Thông Minh — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Modern Tech • Trình Diễn Sản Phẩm Trực Quan • Chuẩn Quốc Tế",
        "location": "Việt Nam & Châu Á",
        "desc": "Thương hiệu giải pháp hiển thị và màn hình cảm ứng khổ lớn ứng dụng mạnh trong giáo dục đào tạo. Giao diện tinh gọn, giàu hình ảnh thực tế, bố cục sản phẩm và giải pháp dễ thuyết phục khối trường học."
    },
    {
        "name": "Đại Nam Corp — Màn Hình Tương Tác & Thiết Bị Giảng Dạy Thông Minh",
        "short_name": "Đại Nam Corp",
        "url": "https://dainamcorp.net/",
        "domain": "dainamcorp.net",
        "slug": "tbgd_dainamcorp",
        "category": "Interactive Board Distributor VN",
        "category_vn": "Phân Phối Màn Hình & Bảng Tương Tác — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "E-Commerce B2B • Lọc Sản Phẩm Nhanh • Hotline Nổi Bật",
        "location": "Hà Nội & TP.HCM",
        "desc": "Đơn vị phân phối lâu năm màn hình tương tác, bảng thông minh, máy chiếu giáo dục trên toàn quốc. Website tối ưu SEO bề mặt tốt, danh mục rõ ràng và nhiều điểm chạm chuyển đổi tư vấn."
    },
    {
        "name": "VN Sup — Giải Pháp Thiết Bị Giáo Dục & Phòng Học Số Toàn Diện",
        "short_name": "VN Sup Education",
        "url": "https://vnsup.com/",
        "domain": "vnsup.com",
        "slug": "tbgd_vnsup",
        "category": "Smart Education Hardware VN",
        "category_vn": "Thiết Bị Giáo Dục Thông Minh — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Clean Corporate • Giải Pháp Chuyển Đổi Số • Trực Quan",
        "location": "Việt Nam",
        "desc": "Website cung cấp giải pháp phòng học thông minh, thiết bị tương tác và hạ tầng công nghệ cho nhà trường. Bố cục mạch lạc, trình bày lợi ích và quy trình triển khai rõ ràng."
    },
    {
        "name": "Thiết Bị Tương Tác VN — Màn Hình Cảm Ứng & Bảng Thông Minh",
        "short_name": "Thiết Bị Tương Tác",
        "url": "https://thietbituongtac.vn/",
        "domain": "thietbituongtac.vn",
        "slug": "tbgd_thietbituongtac",
        "category": "Interactive Classroom VN",
        "category_vn": "Màn Hình Tương Tác & Máy Chiếu Giáo Dục — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Product Grid Rõ Ràng • Báo Giá Nhanh • Tối Ưu CRO",
        "location": "Việt Nam",
        "desc": "Cổng thông tin và bán lẻ/dự án các dòng màn hình tương tác giáo dục. Giao diện sáng rõ, dễ so sánh kích thước 65–86 inch và thuận tiện để khách chạy Google Ads nhận báo giá."
    },
    {
        "name": "Megatechco — Giải Pháp Công Nghệ & Trường Học Thông Minh",
        "short_name": "Megatechco",
        "url": "https://megatechco.vn/",
        "domain": "megatechco.vn",
        "slug": "tbgd_megatechco",
        "category": "Smart School Tech VN",
        "category_vn": "Giải Pháp Trường Học Thông Minh — Việt Nam",
        "tag": "vn-smart-classroom",
        "vibe": "Tech Solution • Hệ Sinh Thái Thiết Bị • Dự Án Thực Tế",
        "location": "TP. Hồ Chí Minh & Hà Nội",
        "desc": "Cung cấp phòng học tương tác, hệ thống điểm danh nhận diện khuôn mặt và kiểm soát an ninh trường học. Website bài bản, giàu case study dự án thực tế giúp tăng uy tín B2B."
    },

    # === NHÓM 2 (VN): THIẾT BỊ STEM, ROBOTICS & PHÒNG THÍ NGHIỆM ===
    {
        "name": "OhStem Education — Hệ Sinh Thái Thiết Bị STEM, Robotics & IoT",
        "short_name": "OhStem Education",
        "url": "https://ohstem.vn/",
        "domain": "ohstem.vn",
        "slug": "tbgd_ohstem",
        "category": "STEM & Robotics Hardware VN",
        "category_vn": "Thiết Bị STEM, Robot Lập Trình & AIoT — Việt Nam",
        "tag": "vn-stem-lab",
        "vibe": "Modern EdTech • Tươi Sáng • Học Liệu & Thiết Bị Đồng Bộ",
        "location": "TP. Hồ Chí Minh & Toàn Quốc",
        "desc": "Thương hiệu STEM Việt Nam rất nổi bật với bộ kit lập trình, robot giáo dục và thiết bị phòng STEM Lab. Giao diện hiện đại, phân loại rõ theo độ tuổi/cấp học và có khung đăng ký tư vấn trường học rõ ràng."
    },
    {
        "name": "ROBOHUB Vietnam — Thiết Kế & Cung Cấp Thiết Bị Phòng STEAM Robotics Lab",
        "short_name": "ROBOHUB Vietnam",
        "url": "https://robohub.vn/",
        "domain": "robohub.vn",
        "slug": "tbgd_robohub",
        "category": "STEAM Lab Turnkey VN",
        "category_vn": "Giải Pháp Phòng Học STEAM Robotics — Việt Nam",
        "tag": "vn-stem-lab",
        "vibe": "Futuristic EdTech • Trình Bày Không Gian Lab • Rõ Năng Lực",
        "location": "Việt Nam",
        "desc": "Chuyên tư vấn thiết kế không gian và cung cấp trọn gói thiết bị phòng STEAM Robotics Lab cho trường học. Giao diện trẻ trung, giàu hình ảnh ứng dụng và cấu trúc giới thiệu dịch vụ mạch lạc."
    },
    {
        "name": "Hương Sơn Co — Thiết Bị Giáo Dục, STEM Lab & Phòng Thí Nghiệm",
        "short_name": "Hương Sơn Co",
        "url": "https://huongsonco.com.vn/",
        "domain": "huongsonco.com.vn",
        "slug": "tbgd_huongson",
        "category": "STEM & Science Lab VN",
        "category_vn": "Thiết Bị STEM, Máy In 3D & Phòng Thí Nghiệm — Việt Nam",
        "tag": "vn-stem-lab",
        "vibe": "B2B Catalog Chuẩn Mực • Đầy Đủ Thông Tư • Dễ Tra Cứu",
        "location": "Hà Nội & Toàn Quốc",
        "desc": "Đơn vị cung cấp thiết bị STEM, robot lập trình, máy in 3D và thiết bị thí nghiệm khoa học tự nhiên. Website trình bày hệ thống sản phẩm rõ ràng, phù hợp mô hình cung ứng trường học."
    },
    {
        "name": "VNSEA EDU — Thiết Bị Phòng Học STEAM & Công Nghệ Giáo Dục",
        "short_name": "VNSEA EDU",
        "url": "https://vnsea.edu.vn/",
        "domain": "vnsea.edu.vn",
        "slug": "tbgd_vnsea",
        "category": "STEAM Equipment VN",
        "category_vn": "Thiết Bị Phòng Học STEAM Chuẩn Quốc Tế — Việt Nam",
        "tag": "vn-stem-lab",
        "vibe": "Clean EdTech • Trình Bày Giải Pháp Trọn Gói • Hiện Đại",
        "location": "Việt Nam",
        "desc": "Cung cấp thiết bị phòng học STEAM, bộ kit thực hành và học liệu số cho các trường phổ thông. Giao diện sạch thoáng, điểm nhấn màu sắc tốt và bố cục giới thiệu dự án rõ ràng."
    },
    {
        "name": "Robot STEAM Việt Nam — Bộ Kit Robot & Thiết Bị Giảng Dạy STEM",
        "short_name": "Robot STEAM VN",
        "url": "https://robotsteam.vn/",
        "domain": "robotsteam.vn",
        "slug": "tbgd_robotsteam",
        "category": "STEM Robotics Kits VN",
        "category_vn": "Robot Giáo Dục & Thiết Bị STEM — Việt Nam",
        "tag": "vn-stem-lab",
        "vibe": "Active STEM • Danh Mục Kit Trực Quan • Thân Thiện",
        "location": "Việt Nam",
        "desc": "Phân phối các bộ robot giáo dục, mạch lập trình và dụng cụ thực hành STEM cho trường học và trung tâm. Website có cấu trúc trưng bày sản phẩm gọn gàng, dễ chốt đơn hoặc nhận báo giá."
    },

    # === NHÓM 3 (VN): THIẾT BỊ TRƯỜNG HỌC, BẢNG VIẾT & NỘI THẤT HỌC ĐƯỜNG ===
    {
        "name": "Nhà Máy Sông Việt (EEC) — Sản Xuất Thiết Bị Giáo Dục & Nội Thất Trường Học",
        "short_name": "Sông Việt EEC",
        "url": "https://thietbigiaoduc.org.vn/",
        "domain": "thietbigiaoduc.org.vn",
        "slug": "tbgd_songviet",
        "category": "School Equipment Manufacturer VN",
        "category_vn": "Nhà Máy Sản Xuất Thiết Bị Giáo Dục — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Industrial B2B • Năng Lực Nhà Máy • Chuẩn Thông Tư Bộ GD",
        "location": "Hà Nội & Toàn Quốc",
        "desc": "Đơn vị sản xuất trực tiếp nội thất trường học, phòng thí nghiệm, phòng STEAM và thiết bị dạy học tối thiểu. Website bố cục bài bản, thể hiện rõ năng lực sản xuất và dự án đã bàn giao."
    },
    {
        "name": "Bảng Tân Hà (Tân Hà Corp) — Thương Hiệu Bảng Viết & Thiết Bị Trường Học",
        "short_name": "Bảng Tân Hà",
        "url": "https://tanhacorp.vn/",
        "domain": "tanhacorp.vn",
        "slug": "tbgd_tanhacorp",
        "category": "Whiteboard & School Board VN",
        "category_vn": "Sản Xuất Bảng Viết & Thiết Bị Lớp Học — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Brand Leader • Sạch Đẹp • Hệ Thống Sản Phẩm Chuẩn Mực",
        "location": "Hà Nội & Toàn Quốc",
        "desc": "Thương hiệu dẫn đầu thị trường bảng viết trường học và văn phòng tại Việt Nam. Website mang phong cách doanh nghiệp hiện đại, hình ảnh ứng dụng lớp học chân thực và uy tín thương hiệu cao."
    },
    {
        "name": "Thế Giới Bảng — Hệ Thống Phân Phối Bảng Trường Học & Thiết Bị Lớp Học",
        "short_name": "Thế Giới Bảng",
        "url": "https://thegioibang.com/",
        "domain": "thegioibang.com",
        "slug": "tbgd_thegioibang",
        "category": "School Board E-Commerce VN",
        "category_vn": "Thương Mại Điện Tử Bảng Viết & Lớp Học — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Clean E-Commerce • Giá Minh Bạch • Tối Ưu Chuyển Đổi",
        "location": "Toàn Quốc",
        "desc": "Hệ thống bán lẻ và cung ứng dự án bảng từ chống lóa, bảng trượt thông minh, bảng di động. Giao diện thương mại điện tử rất sạch, có bộ lọc kích thước, giá bán rõ và luồng đặt hàng mượt."
    },
    {
        "name": "Bảng Từ Tốt — Bảng Viết Trường Học, Bàn Ghế & Thiết Bị Lớp Học",
        "short_name": "Bảng Từ Tốt",
        "url": "https://bangtutot.vn/",
        "domain": "bangtutot.vn",
        "slug": "tbgd_bangtutot",
        "category": "Classroom Boards & Desks VN",
        "category_vn": "Bảng Từ Chống Lóa & Thiết Bị Lớp Học — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Conversion Store • CTA Rõ • Giao Diện Sáng Sủa",
        "location": "Hà Nội & TP.HCM",
        "desc": "Website chuyên cung cấp bảng từ xanh, bảng trắng, bảng trượt cho trường học và trung tâm đào tạo. Bố cục rõ ràng, hình ảnh sản phẩm chuẩn chỉ và nổi bật chính sách bảo hành."
    },
    {
        "name": "Nội Thất Nice Life — Bàn Ghế Học Sinh & Nội Thất Trường Học",
        "short_name": "Nội Thất Nice Life",
        "url": "https://noithatnicelife.vn/",
        "domain": "noithatnicelife.vn",
        "slug": "tbgd_nicelife",
        "category": "School & Office Furniture VN",
        "category_vn": "Nội Thất Trường Học & Bàn Ghế Lớp Học — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Modern Furniture Store • Lưới Sản Phẩm Đẹp • Dễ Mua",
        "location": "Hà Nội & Toàn Quốc",
        "desc": "Cung cấp bàn ghế học sinh, tủ locker, nội thất phòng học đa năng và văn phòng. Thiết kế web gọn gàng, ảnh chụp sản phẩm sắc nét và luồng liên hệ tư vấn dự án rất thuận tiện."
    },
    {
        "name": "Thiết Bị Dạy Học Edu — Đồ Dùng & Thiết Bị Giáo Dục Các Cấp",
        "short_name": "Thiết Bị Dạy Học Edu",
        "url": "https://thietbidayhoc.edu.vn/",
        "domain": "thietbidayhoc.edu.vn",
        "slug": "tbgd_thietbidayhoc",
        "category": "Teaching Aids & Equipment VN",
        "category_vn": "Thiết Bị Dạy Học Theo Thông Tư — Việt Nam",
        "tag": "vn-school-furniture",
        "vibe": "Education Catalog • Phân Loại Theo Cấp Học • Rõ Ràng",
        "location": "Việt Nam",
        "desc": "Cung cấp thiết bị dạy học tối thiểu, đồ dùng giảng dạy từ Tiểu học đến THPT và Đại học. Bố cục danh mục khoa học giúp nhà trường tra cứu nhanh theo môn học."
    },

    # === NHÓM 4 (VN): BÀN HỌC THÔNG MINH CHỐNG GÙ & THIẾT BỊ MẦM NON / MONTESSORI ===
    {
        "name": "D'ERGO Việt Nam — Bàn Học Thông Minh Chống Gù & Nội Thất Công Thái Học",
        "short_name": "D'ERGO Việt Nam",
        "url": "https://dergo.vn/",
        "domain": "dergo.vn",
        "slug": "tbgd_dergo",
        "category": "Ergonomic Study Desks VN",
        "category_vn": "Bàn Học Thông Minh Chống Gù Cao Cấp — Việt Nam",
        "tag": "vn-preschool-ergo",
        "vibe": "Premium D2C • Visual Cao Cấp • CRO Chuẩn Mực",
        "location": "Hà Nội & TP.HCM",
        "desc": "Thương hiệu dẫn đầu phân khúc bàn học thông minh chống gù chống cận cho học sinh tại Việt Nam. Giao diện bán lẻ cực kỳ hiện đại, nhiều bằng chứng uy tín, hệ thống showroom rõ và CTA mua hàng mạnh."
    },
    {
        "name": "IK KIDS Việt Nam — Bàn Học Thông Minh & Ghế Chống Gù Cho Học Sinh",
        "short_name": "IK KIDS Việt Nam",
        "url": "https://ikkids.com/",
        "domain": "ikkids.com",
        "slug": "tbgd_ikkids",
        "category": "Kids Study Furniture VN",
        "category_vn": "Bàn Học Thông Minh & Phụ Kiện Học Tập — Việt Nam",
        "tag": "vn-preschool-ergo",
        "vibe": "High-Conversion Store • Nổi Bật Ưu Đãi • Dễ Chọn Mẫu",
        "location": "Toàn Quốc",
        "desc": "Hệ thống phân phối bàn ghế học sinh thông minh nổi tiếng với giao diện sáng sủa, phân tầng bộ sưu tập trực quan, nhiều đánh giá phụ huynh và tối ưu rất tốt cho quảng cáo Google Ads."
    },
    {
        "name": "Đồ Chơi Mầm Non Vân Anh — Thiết Bị Sân Chơi & Nội Thất Mầm Non",
        "short_name": "Mầm Non Vân Anh",
        "url": "https://dochoimamnon.vn/",
        "domain": "dochoimamnon.vn",
        "slug": "tbgd_dochoivananh",
        "category": "Preschool Equipment VN",
        "category_vn": "Thiết Bị & Đồ Chơi Mầm Non Trọn Gói — Việt Nam",
        "tag": "vn-preschool-ergo",
        "vibe": "Friendly Preschool • Danh Mục Phong Phú • Xưởng Sản Xuất",
        "location": "TP. Hồ Chí Minh & Toàn Quốc",
        "desc": "Xưởng sản xuất và lắp đặt thiết bị mầm non, cầu trượt liên hoàn, bàn ghế và đồ chơi giáo dục. Website thân thiện, phân nhóm rõ trong nhà/ngoài trời và có nút nhận báo giá xưởng."
    },
    {
        "name": "Nội Thất Mầm Non Hoa Mai — Bàn Ghế, Kệ Tủ & Thiết Bị Trường Mầm Non",
        "short_name": "Mầm Non Hoa Mai",
        "url": "https://noithatmamnonhoamai.com/",
        "domain": "noithatmamnonhoamai.com",
        "slug": "tbgd_hoamai",
        "category": "Preschool Furniture VN",
        "category_vn": "Nội Thất & Thiết Bị Mầm Non — Việt Nam",
        "tag": "vn-preschool-ergo",
        "vibe": "Warm Kids Tone • Trình Bày Dự Án Setup Trường • Gọn Gàng",
        "location": "Việt Nam",
        "desc": "Chuyên sản xuất nội thất lớp học mầm non, kệ đồ chơi, giường ngủ và thiết bị vận động. Website gọn gàng, nhiều hình ảnh công trình bàn giao thực tế cho các trường mầm non."
    },

    # === NHÓM 5 (QUỐC TẾ): CHUẨN UI/UX HIỆN ĐẠI — NỘI THẤT TRƯỜNG HỌC, EDTECH & STEM GLOBAL ===
    {
        "name": "SMART Technologies — Màn Hình Tương Tác & Hệ Sinh Thái Lớp Học Số Global",
        "short_name": "SMART Technologies",
        "url": "https://www.smarttech.com/",
        "domain": "smarttech.com",
        "slug": "tbgd_smarttech",
        "category": "Global Interactive Display Leader",
        "category_vn": "Thương Hiệu Màn Hình Tương Tác Hàng Đầu — Canada",
        "tag": "global-benchmark",
        "vibe": "Enterprise Tech UI • Editorial Sạch • Storytelling Đỉnh Cao",
        "location": "Canada & Toàn Cầu",
        "desc": "Hãng tiên phong toàn cầu về bảng và màn hình tương tác giáo dục. Website là hình mẫu UI/UX B2B hiện đại với bố cục thoáng, phân luồng theo đối tượng (K-12, Đại học, Doanh nghiệp) và CTA đặt lịch Demo cực mượt."
    },
    {
        "name": "LEGO Education — Thiết Bị Học Tập STEAM & Robotics Chuẩn Toàn Cầu",
        "short_name": "LEGO Education",
        "url": "https://education.lego.com/en-us/",
        "domain": "education.lego.com",
        "slug": "tbgd_lego_edu",
        "category": "Global STEAM Hardware",
        "category_vn": "Hệ Sinh Thái Thiết Bị STEAM — Đan Mạch",
        "tag": "global-benchmark",
        "vibe": "Playful Premium • Visual Kể Chuyện • Điều Hướng Theo Cấp Học",
        "location": "Đan Mạch & Toàn Cầu",
        "desc": "Chuẩn mực quốc tế về thiết kế website thiết bị giáo dục. Gây ấn tượng bằng hệ màu tươi sáng có kiểm soát, ảnh thực tế học sinh tương tác giàu cảm xúc và cấu trúc chọn bộ kit theo độ tuổi cực dễ hiểu."
    },
    {
        "name": "Makeblock Education — Robot Giáo Dục, Máy Cắt Laser & Giải Pháp STEAM Lab",
        "short_name": "Makeblock Education",
        "url": "https://www.makeblock.com/",
        "domain": "makeblock.com",
        "slug": "tbgd_makeblock",
        "category": "Global STEM & Makerspace",
        "category_vn": "Thiết Bị Robotics & Makerspace — Toàn Cầu",
        "tag": "global-benchmark",
        "vibe": "Sleek Hardware Brand • Bố Cục Apple-Style • Chuyển Đổi Cao",
        "location": "Toàn Cầu",
        "desc": "Thương hiệu phần cứng STEAM và máy chế tạo giáo dục hàng đầu. Website trình diễn sản phẩm công nghệ cực kỳ sắc nét theo phong cách flagship, kết hợp giữa bán lẻ trực tuyến và gói giải pháp nhà trường."
    },
    {
        "name": "Sphero Education — Robot Lập Trình & Thiết Bị Thực Hành STEM",
        "short_name": "Sphero Education",
        "url": "https://sphero.com/",
        "domain": "sphero.com",
        "slug": "tbgd_sphero",
        "category": "Global EdTech Robotics",
        "category_vn": "Robot Lập Trình Giáo Dục — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Vibrant Modern D2C • Typography Đẹp • CRO Mạnh",
        "location": "Colorado, Mỹ",
        "desc": "Thương hiệu robot giáo dục nổi tiếng tại Mỹ với giao diện trẻ trung, phông chữ hiện đại, nút hành động nổi bật và cấu trúc phân chia rõ ràng giữa phụ huynh mua lẻ và nhà trường đặt số lượng lớn."
    },
    {
        "name": "Pitsco Education — Hệ Sinh Thái Thiết Bị STEM, Robotics & Phòng Lab",
        "short_name": "Pitsco Education",
        "url": "https://www.pitsco.com/",
        "domain": "pitsco.com",
        "slug": "tbgd_pitsco",
        "category": "Global STEM Supply Leader",
        "category_vn": "Cung Ứng Thiết Bị STEM Toàn Diện — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Modern B2B2C Catalog • Mega Menu Khoa Học • Uy Tín",
        "location": "Kansas, Mỹ",
        "desc": "Một trong những nhà cung cấp thiết bị STEM lớn nhất nước Mỹ. Mẫu tham khảo tuyệt vời cho website có hàng nghìn mã sản phẩm nhưng vẫn giữ giao diện thoáng, dễ lọc theo cấp học và ngân sách."
    },
    {
        "name": "PASCO Scientific — Thiết Bị Thí Nghiệm Khoa Học & Cảm Biến Số",
        "short_name": "PASCO Scientific",
        "url": "https://www.pasco.com/",
        "domain": "pasco.com",
        "slug": "tbgd_pasco",
        "category": "Global Science Lab Hardware",
        "category_vn": "Thiết Bị Phòng Thí Nghiệm Số — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Scientific Precision • Sạch Sẽ • Danh Mục Môn Học Rõ",
        "location": "California, Mỹ",
        "desc": "Hãng thiết bị thí nghiệm Vật lý, Hóa học, Sinh học chuẩn quốc tế. Giao diện mang tính học thuật hiện đại, trình bày rõ từng bộ cảm biến, phần mềm thu thập dữ liệu và tài liệu giảng dạy đi kèm."
    },
    {
        "name": "Vernier Science Education — Cảm Biến Thí Nghiệm & Thiết Bị STEM",
        "short_name": "Vernier Science",
        "url": "https://www.vernier.com/",
        "domain": "vernier.com",
        "slug": "tbgd_vernier",
        "category": "Global Science Education",
        "category_vn": "Thiết Bị Thí Nghiệm Khoa Học — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Clean Academic UI • Bộ Lọc Môn Học • Bố Cục Chắc Chắn",
        "location": "Oregon, Mỹ",
        "desc": "Website thiết bị khoa học giáo dục hàng đầu Mỹ với bố cục cực kỳ khoa học, thanh tìm kiếm mạnh, phân tách rõ sản phẩm, giải pháp phòng lab và các chứng nhận tiêu chuẩn giáo dục."
    },
    {
        "name": "Smith System — Nội Thất Trường Học & Không Gian Lớp Học Linh Hoạt",
        "short_name": "Smith System",
        "url": "https://smithsystem.com/",
        "domain": "smithsystem.com",
        "slug": "tbgd_smithsystem",
        "category": "Global School Furniture",
        "category_vn": "Nội Thất Lớp Học Công Thái Học — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Architectural School UI • Ảnh Không Gian Đẹp • Cao Cấp",
        "location": "Texas, Mỹ",
        "desc": "Thương hiệu nội thất học đường hàng đầu Mỹ. Website nổi bật với phong cách kiến trúc sạch đẹp, trình diễn không gian lớp học thực tế theo từng khu vực (Thư viện, STEM, Mầm non, Phòng học chung)."
    },
    {
        "name": "Guidecraft — Nội Thất Lớp Học Mầm Non & Giáo Cụ Gỗ Cao Cấp",
        "short_name": "Guidecraft",
        "url": "https://guidecraft.com/",
        "domain": "guidecraft.com",
        "slug": "tbgd_guidecraft",
        "category": "Global Early Learning Furniture",
        "category_vn": "Nội Thất Mầm Non & Giáo Cụ Gỗ — Mỹ",
        "tag": "global-benchmark",
        "vibe": "Warm Editorial E-Com • Tông Gỗ Tự Nhiên • Tinh Tế",
        "location": "Mỹ",
        "desc": "Hình mẫu chuẩn đẹp cho mảng nội thất mầm non và giáo cụ Montessori. Giao diện ấm áp, tinh tế với ảnh studio ánh sáng tự nhiên, bố cục thoáng và trải nghiệm mua sắm cao cấp."
    },
    {
        "name": "Meteor Education — Thiết Kế Không Gian Học Tập & Thiết Bị Trường Học",
        "short_name": "Meteor Education",
        "url": "https://meteoreducation.com/",
        "domain": "meteoreducation.com",
        "slug": "tbgd_meteor",
        "category": "Global Learning Environments",
        "category_vn": "Giải Pháp Không Gian Học Tập — Mỹ",
        "tag": "global-benchmark",
        "vibe": "B2B Storytelling • Case Study Ấn Tượng • Modern Grid",
        "location": "Florida, Mỹ",
        "desc": "Đơn vị hàng đầu về giải pháp thiết kế và trang bị không gian học tập hiện đại. Website mạnh về kể chuyện dự án, hình ảnh không gian trường học ấn tượng và khối CTA đặt lịch tư vấn B2B chuẩn mực."
    },
    {
        "name": "VS Furniture — Nội Thất Trường Học Ergonomic Chuẩn Đức",
        "short_name": "VS Furniture (Đức)",
        "url": "https://www.vs.de/en/",
        "domain": "vs.de",
        "slug": "tbgd_vs_furniture",
        "category": "German Ergonomic School Furniture",
        "category_vn": "Nội Thất Học Đường Chuẩn Đức — Châu Âu",
        "tag": "global-benchmark",
        "vibe": "Bauhaus Minimalism • Grid Chính Xác • Sang Trọng",
        "location": "Đức & Châu Âu",
        "desc": "Hãng nội thất trường học danh tiếng của Đức với triết lý thiết kế tối giản, chính xác và công thái học. Giao diện lưới hiện đại, đậm chất thiết kế công nghiệp Châu Âu."
    }
]

print(f"=== CHỤP & KIỂM ĐỊNH POOL {len(pool)} WEBSITE THIẾT BỊ GIÁO DỤC ===")
passed_list = []
results = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for idx, site in enumerate(pool, 1):
        site["industry"] = "thiet-bi-giao-duc"
        site["industry_name"] = "Thiết Bị Giáo Dục"

        print(f"\n[Pool {idx:02d}/{len(pool)}] {site['name']} ({site['url']})...")
        raw_png = os.path.join(output_dir, f"{site['slug']}.png")
        full_webp = os.path.join(kho_webp_dir, f"{site['slug']}_full.webp")

        site["image"] = f"Anh_Chup_Website/{site['slug']}.png"
        site["thumb"] = f"Kho_Anh_Webp/{site['slug']}_thumb.webp"
        site["full"] = f"Kho_Anh_Webp/{site['slug']}_full.webp"
        site["fb"] = f"Kho_Anh_Webp/{site['slug']}_fb.png"

        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            ignore_https_errors=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        setup_page_protection(page)
        try:
            page.goto(site['url'], timeout=40000, wait_until="domcontentloaded")
            time.sleep(3.5)
            page.evaluate("""() => {
                const selectors = [
                    'button[aria-label*="Close" i]', 'button[aria-label*="accept" i]',
                    '.onetrust-close-btn-handler', '#onetrust-accept-btn-handler',
                    '#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
                    '.didomi-continue-without-agreeing', '#didomi-notice-agree-button',
                    '.cky-btn-accept', '.cookie-accept', '.btn-close-popup',
                    '.popup-close', '.close-modal', '.mfp-close', '.fancybox-close-small',
                    '.elementor-popup-modal .dialog-close-button'
                ];
                selectors.forEach(sel => {
                    try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                });
                // Click cookie buttons by text
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý'].includes(txt)) {
                        try { el.click(); } catch(e) {}
                    }
                });
            }""")
            time.sleep(1.0)
            capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.35)
            thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, site['slug'], kho_webp_dir)
            valid, msg = verify_captured_image(full_webp)
            print(f"  [+] QA Vòng 1: {'PASS' if valid else 'FAIL'} - {msg}")

            if not valid:
                print("  [!] Self-Healing Vòng 2: Chụp lại với networkidle + delay 0.55s...")
                try:
                    page.goto(site['url'], timeout=50000, wait_until="networkidle")
                except Exception:
                    page.goto(site['url'], timeout=45000, wait_until="load")
                time.sleep(4.0)
                page.evaluate("""() => {
                    document.querySelectorAll('[id*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [id*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="onetrust" i], [id*="onetrust" i], .modal-backdrop, .popup-overlay, [role="dialog"]:not(:has(main)):not(.dialog-off-canvas-main-canvas)').forEach(el => {
                        el.style.setProperty('display', 'none', 'important');
                        el.style.setProperty('visibility', 'hidden', 'important');
                    });
                }""")
                capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.55)
                thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, site['slug'], kho_webp_dir)
                valid, msg = verify_captured_image(full_webp)
                print(f"  [+] QA Vòng 2: {'PASS' if valid else 'FAIL'} - {msg}")

            if valid:
                site["thumb_kb"] = thumb_kb
                site["full_kb"] = full_kb
                site["fb_kb"] = fb_kb
                site["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
                site["audit_msg"] = msg
                site["status"] = "SUCCESS"
                passed_list.append(site)
                results.append((site["slug"], site["domain"], "PASS", msg))
            else:
                for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{site['slug']}_thumb.webp"), os.path.join(kho_webp_dir, f"{site['slug']}_fb.png")]:
                    if os.path.exists(p_clean):
                        try: os.remove(p_clean)
                        except: pass
                results.append((site["slug"], site["domain"], "SKIP-FAIL", msg))
        except Exception as e:
            print(f"  [-] Error {site['domain']}: {e}")
            for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{site['slug']}_thumb.webp"), os.path.join(kho_webp_dir, f"{site['slug']}_fb.png")]:
                if os.path.exists(p_clean):
                    try: os.remove(p_clean)
                    except: pass
            results.append((site["slug"], site["domain"], "SKIP-ERR", str(e)[:80]))
        finally:
            context.close()
    browser.close()

with open(metadata_file, "w", encoding="utf-8") as f:
    json.dump(passed_list, f, ensure_ascii=False, indent=2)

print(f"\n=== TỔNG KẾT QA: ĐẠT {len(passed_list)}/{len(pool)} MẪU ===")
for r in results:
    print(f"  {r[0]:24s} | {r[1]:28s} | {r[2]:9s} | {r[3]}")
