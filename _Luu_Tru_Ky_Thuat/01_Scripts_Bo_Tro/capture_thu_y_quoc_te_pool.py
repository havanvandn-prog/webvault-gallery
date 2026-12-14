# -*- coding: utf-8 -*-
import os, sys, time, json
import numpy as np
from PIL import Image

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
metadata_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_quoc_te_pool_audit.json")

os.makedirs(output_dir, exist_ok=True)
os.makedirs(kho_webp_dir, exist_ok=True)

def compute_orange_score(webp_path):
    try:
        im = Image.open(webp_path).convert("RGB")
        w, h = im.size
        crop_h = min(h, 1800)
        arr = np.asarray(im.crop((0, 0, w, crop_h)), dtype=np.int16)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        mask = (r >= 180) & (g >= 55) & (g <= 195) & (b <= 125) & ((r - g) >= 20) & ((r - b) >= 75)
        return round(float(mask.mean() * 100.0), 2)
    except Exception:
        return 0.0

POOL = [
    {
        "slug": "tyqt_urbananimal",
        "name": "Urban Animal — Phòng Khám Thú Y Khám Tức Thì (Walk-in Vet) Mỹ",
        "short_name": "Urban Animal Vet",
        "url": "https://urbananimalnw.com/",
        "domain": "urbananimalnw.com",
        "category": "Walk-in Vet Clinic US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Tone Ấm Năng Động • Khám Không Cần Hẹn • UI Trẻ Trung",
        "location": "Hoa Kỳ (US)",
        "desc": "Phòng khám thú y đô thị tại Seattle nổi bật với bảng màu ấm áp, thông điệp thân thiện và mô hình khám trực tiếp (walk-in) không cần đặt lịch rườm rà."
    },
    {
        "slug": "tyqt_sashvets",
        "name": "SASH Vets — Bệnh Viện Thú Y Chuyên Khoa & Cấp Cứu 24/7 Úc",
        "short_name": "SASH Vets Australia",
        "url": "https://sashvets.com/",
        "domain": "sashvets.com",
        "category": "Specialty & ER Hospital AU",
        "category_vn": "Thú Y Quốc Tế — Úc",
        "tag": "intl-au-vet",
        "vibe": "Điểm Nhấn Cam Ấm • Cấp Cứu 24/7 • Chuyên Khoa Cao Cấp",
        "location": "Úc (Australia)",
        "desc": "Hệ thống bệnh viện thú y chuyên khoa và cấp cứu 24/7 hàng đầu nước Úc. Giao diện chuyên nghiệp với điểm nhấn màu cam ấm, dễ tìm hotline cấp cứu và địa điểm."
    },
    {
        "slug": "tyqt_vetwest",
        "name": "VetWest Animal Hospitals — Chuỗi Bệnh Viện Thú Y Tây Úc",
        "short_name": "VetWest Australia",
        "url": "https://www.vetwest.com.au/",
        "domain": "vetwest.com.au",
        "category": "Animal Hospital Chain AU",
        "category_vn": "Thú Y Quốc Tế — Úc",
        "tag": "intl-au-vet",
        "vibe": "Tone Ấm Thân Thiện • Đặt Lịch Online • Chuỗi Bệnh Viện",
        "location": "Úc (Australia)",
        "desc": "Chuỗi bệnh viện thú y lớn tại Tây Úc với sắc cam/vàng ấm làm điểm nhấn, trình bày rõ gói chăm sóc sức khỏe, cấp cứu và đặt lịch trực tuyến nhanh."
    },
    {
        "slug": "tyqt_pumpkin",
        "name": "Pumpkin Pet Care — Nền Tảng Chăm Sóc & Bảo Hiểm Y Tế Thú Cưng",
        "short_name": "Pumpkin Pet Care",
        "url": "https://www.pumpkin.care/",
        "domain": "pumpkin.care",
        "category": "Pet Health Brand US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Tone Cam Bí Ngô Đậm Chất • D2C Hiện Đại • CRO Rất Mạnh",
        "location": "Hoa Kỳ (US)",
        "desc": "Thương hiệu chăm sóc sức khỏe thú cưng nổi tiếng tại Mỹ với nhận diện màu cam bí ngô đặc trưng, hình ảnh thú cưng cực sắc nét và bố cục chuyển đổi cao."
    },
    {
        "slug": "tyqt_medivet",
        "name": "Medivet UK — Mạng Lưới Hơn 300 Phòng Khám Thú Y Tại Anh Quốc",
        "short_name": "Medivet UK",
        "url": "https://www.medivetgroup.com/",
        "domain": "medivetgroup.com",
        "category": "Vet Network UK",
        "category_vn": "Thú Y Quốc Tế — Anh",
        "tag": "intl-uk-vet",
        "vibe": "Chuẩn Doanh Nghiệp Anh • Tìm Phòng Khám Nhanh • Bố Cục Thoáng",
        "location": "Anh Quốc (UK)",
        "desc": "Một trong những mạng lưới thú y lớn nhất Vương quốc Anh với thiết kế sạch sẽ, thanh tìm kiếm phòng khám theo mã vùng nổi bật ngay Hero và luồng đặt lịch rõ."
    },
    {
        "slug": "tyqt_creaturecomforts",
        "name": "Creature Comforts — Phòng Khám Thú Y Boutique Thế Hệ Mới London",
        "short_name": "Creature Comforts UK",
        "url": "https://www.creaturecomforts.co.uk/",
        "domain": "creaturecomforts.co.uk",
        "category": "Boutique Modern Vet UK",
        "category_vn": "Thú Y Quốc Tế — Anh",
        "tag": "intl-uk-vet",
        "vibe": "Boutique Luxury • Thiết Kế Đẳng Cấp • Trải Nghiệm Hiện Đại",
        "location": "Anh Quốc (UK)",
        "desc": "Thương hiệu phòng khám thú y thế hệ mới tại London với thẩm mỹ tinh tế, màu sắc ấm áp, bố cục dạng editorial sang trọng và trải nghiệm đăng ký thành viên mượt mà."
    },
    {
        "slug": "tyqt_smalldoor",
        "name": "Small Door Veterinary — Chuỗi Thú Y Hội Viên Chuẩn Y Khoa Cao Cấp",
        "short_name": "Small Door Veterinary",
        "url": "https://www.smalldoorvet.com/",
        "domain": "smalldoorvet.com",
        "category": "Membership Vet US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Human-Grade UX • Bố Cục Tinh Tế • Minh Bạch Chi Phí",
        "location": "Hoa Kỳ (US)",
        "desc": "Hình mẫu kinh điển về website thú y cao cấp tại Mỹ: không gian thoáng đãng, ảnh chụp thật cực đẹp, truyền tải mạnh sự an tâm và quy trình đặt hẹn 24/7 qua app."
    },
    {
        "slug": "tyqt_modernanimal",
        "name": "Modern Animal — Kỳ Lân Thú Y Phong Cách Lifestyle Tối Giản",
        "short_name": "Modern Animal",
        "url": "https://www.modernanimal.com/",
        "domain": "modernanimal.com",
        "category": "Lifestyle Vet Startup US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Minimalist Editorial • Typography Đẹp • Mobile-First",
        "location": "Hoa Kỳ (US)",
        "desc": "Startup thú y định hình lại chuẩn thẩm mỹ toàn ngành tại Mỹ: thiết kế tối giản như thương hiệu lifestyle cao cấp, khoảng trắng rộng và điểm nhấn CTA dứt khoát."
    },
    {
        "slug": "tyqt_modernlove",
        "name": "Modern Love Veterinary — Phòng Khám Thú Y Thấu Cảm & Ấm Cúng",
        "short_name": "Modern Love Vet",
        "url": "https://www.modernlovevet.com/",
        "domain": "modernlovevet.com",
        "category": "Boutique Vet US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Tone Ấm Thấu Cảm • Font Chữ Mềm Mại • Gần Gũi",
        "location": "Hoa Kỳ (US)",
        "desc": "Phòng khám thú y độc lập tại Mỹ nổi tiếng nhờ phong cách thiết kế ấm áp, nhân văn, tạo cảm giác nhẹ nhàng cho chủ nuôi ngay từ màn hình đầu tiên."
    },
    {
        "slug": "tyqt_greencross",
        "name": "Greencross Vets — Hệ Thống Bệnh Viện Thú Y Toàn Nước Úc",
        "short_name": "Greencross Vets AU",
        "url": "https://www.greencrossvets.com.au/",
        "domain": "greencrossvets.com.au",
        "category": "National Vet Chain AU",
        "category_vn": "Thú Y Quốc Tế — Úc",
        "tag": "intl-au-vet",
        "vibe": "Chuỗi Lớn Uy Tín • Đặt Lịch Nhanh • Cấu Trúc SEO Chuẩn",
        "location": "Úc (Australia)",
        "desc": "Mạng lưới phòng khám và bệnh viện thú y lớn tại Úc, tích hợp công cụ tìm chi nhánh, đặt lịch online 24/7 và thư viện kiến thức chăm sóc thú cưng chuẩn SEO."
    },
    {
        "slug": "tyqt_firstvet",
        "name": "FirstVet — Nền Tảng Bác Sĩ Thú Y Video Call Hàng Đầu Châu Âu",
        "short_name": "FirstVet Europe",
        "url": "https://firstvet.com/uk",
        "domain": "firstvet.com",
        "category": "Vet Telemedicine EU",
        "category_vn": "Thú Y Quốc Tế — Châu Âu",
        "tag": "intl-uk-vet",
        "vibe": "Bắc Âu Tối Giản • Tư Vấn Video • Trải Nghiệm Sạch Đẹp",
        "location": "Châu Âu / Anh (EU)",
        "desc": "Nền tảng khám thú y từ xa đến từ Thụy Điển, thiết kế theo phong cách Bắc Âu sạch sẽ, bố cục từng bước rõ ràng và tạo niềm tin y khoa cao."
    },
    {
        "slug": "tyqt_joii",
        "name": "Joii Pet Care — Ứng Dụng Bác Sĩ Thú Y & Chẩn Đoán Trực Tuyến UK",
        "short_name": "Joii Pet Care UK",
        "url": "https://www.joiipetcare.com/",
        "domain": "joiipetcare.com",
        "category": "Digital Vet App UK",
        "category_vn": "Thú Y Quốc Tế — Anh",
        "tag": "intl-uk-vet",
        "vibe": "Màu Sắc Tươi Sáng • App UI Hiện Đại • CTA Rõ Ràng",
        "location": "Anh Quốc (UK)",
        "desc": "Website dịch vụ thú y kỹ thuật số tại Anh với bố cục thẻ trực quan, làm nổi bật công cụ kiểm tra triệu chứng và đặt cuộc gọi với bác sĩ thú y."
    },
    {
        "slug": "tyqt_pawp",
        "name": "Pawp — Bác Sĩ Thú Y Trực Tuyến 24/7 & Quỹ Cấp Cứu Thú Cưng",
        "short_name": "Pawp 24/7 Vet",
        "url": "https://pawp.com/",
        "domain": "pawp.com",
        "category": "Digital Vet Startup US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Startup Hiện Đại • Tương Phản Mạnh • CRO Cao",
        "location": "Hoa Kỳ (US)",
        "desc": "Nền tảng chăm sóc thú y 24/7 phong cách tiêu dùng hiện đại (consumer-tech), bố cục mạch lạc, dẫn dắt người dùng đăng ký dùng thử cực nhanh."
    },
    {
        "slug": "tyqt_vetster",
        "name": "Vetster — Sàn Đặt Lịch Bác Sĩ Thú Y Trực Tuyến Toàn Cầu",
        "short_name": "Vetster Global",
        "url": "https://vetster.com/",
        "domain": "vetster.com",
        "category": "Vet Marketplace CA",
        "category_vn": "Thú Y Quốc Tế — Canada",
        "tag": "intl-us-vet",
        "vibe": "Marketplace UX • Đặt Lịch 24/7 • Tin Cậy Cao",
        "location": "Canada (CA)",
        "desc": "Nền tảng kết nối chủ nuôi với bác sĩ thú y có chứng chỉ qua video 24/7, giao diện sạch đẹp, trình bày rõ quy trình 3 bước và đánh giá thực tế."
    },
    {
        "slug": "tyqt_bluepearl",
        "name": "BluePearl Pet Hospital — Mạng Lưới Bệnh Viện Cấp Cứu & Chuyên Khoa",
        "short_name": "BluePearl Pet Hospital",
        "url": "https://bluepearlvet.com/",
        "domain": "bluepearlvet.com",
        "category": "ER & Specialty Vet US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Bệnh Viện Tuyến Cuối • Tìm Cấp Cứu Nhanh • Chuẩn Chuyên Khoa",
        "location": "Hoa Kỳ (US)",
        "desc": "Mạng lưới hơn 100 bệnh viện cấp cứu và chuyên khoa thú y tại Mỹ, rất đáng học hỏi cách thiết kế thanh tìm bệnh viện khẩn cấp và phân tầng chuyên khoa sâu."
    },
    {
        "slug": "tyqt_sydneyanimal",
        "name": "Sydney Animal Hospitals — Hệ Thống Bệnh Viện Thú Y Sydney",
        "short_name": "Sydney Animal Hospitals",
        "url": "https://www.sydneyanimalhospitals.com.au/",
        "domain": "sydneyanimalhospitals.com.au",
        "category": "Animal Hospital AU",
        "category_vn": "Thú Y Quốc Tế — Úc",
        "tag": "intl-au-vet",
        "vibe": "Ảnh Đội Ngũ Thật • Đa Chi Nhánh • Bố Cục Gọn Sạch",
        "location": "Úc (Australia)",
        "desc": "Hệ thống bệnh viện thú y độc lập tại Sydney gây ấn tượng với hình ảnh đội ngũ bác sĩ thật, bộ chọn chi nhánh trực quan và nút đặt lịch dễ thấy."
    },
    {
        "slug": "tyqt_petdominion",
        "name": "Pet Dominion — Bệnh Viện Thú Y & Trung Tâm Chăm Sóc Toàn Diện",
        "short_name": "Pet Dominion US",
        "url": "https://www.petdominion.com/",
        "domain": "petdominion.com",
        "category": "Full-Service Hospital US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Hero Đầy Cảm Xúc • Khoảng Trắng Thoáng • Đa Dịch Vụ",
        "location": "Hoa Kỳ (US)",
        "desc": "Mẫu website bệnh viện thú y kết hợp lưu trú và grooming được giới thiết kế đánh giá cao nhờ banner sống động, khoảng trắng rộng và phân khu dịch vụ rõ."
    },
    {
        "slug": "tyqt_casevet",
        "name": "Case Veterinary Hospital — Bệnh Viện Thú Y Lâu Đời Giao Diện Mới",
        "short_name": "Case Veterinary Hospital",
        "url": "https://www.casevet.com/",
        "domain": "casevet.com",
        "category": "Independent Hospital US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Hiện Đại Hóa Di Sản • CRO Tốt • Bố Cục Chặt Chẽ",
        "location": "Hoa Kỳ (US)",
        "desc": "Ví dụ tiêu biểu về cách nâng cấp website cho bệnh viện thú y truyền thống trở nên hiện đại, tối ưu chuyển đổi với CTA đặt lịch và giới thiệu đội ngũ nổi bật."
    },
    {
        "slug": "tyqt_thrivepet",
        "name": "Thrive Pet Healthcare — Hệ Thống Chăm Sóc Thú Y Toàn Diện Mỹ",
        "short_name": "Thrive Pet Healthcare",
        "url": "https://www.thrivepetcare.com/",
        "domain": "thrivepetcare.com",
        "category": "Enterprise Vet Network US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Enterprise UX • Tìm Bệnh Viện Theo Bản Đồ • Hiện Đại",
        "location": "Hoa Kỳ (US)",
        "desc": "Hệ thống hơn 380 bệnh viện thú y tại Mỹ với bố cục hiện đại, tích hợp công cụ tìm phòng khám theo dịch vụ (Khám thường, Khẩn cấp, Chuyên khoa)."
    },
    {
        "slug": "tyqt_vets4pets",
        "name": "Vets4Pets UK — Chuỗi Phòng Khám Thú Y Phổ Biến Nhất Anh Quốc",
        "short_name": "Vets4Pets UK",
        "url": "https://www.vets4pets.com/",
        "domain": "vets4pets.com",
        "category": "National Vet Chain UK",
        "category_vn": "Thú Y Quốc Tế — Anh",
        "tag": "intl-uk-vet",
        "vibe": "Thân Thiện Đại Chúng • Cấu Trúc Rõ Ràng • Dễ Dùng",
        "location": "Anh Quốc (UK)",
        "desc": "Chuỗi hơn 450 phòng khám thú y tại Anh với bố cục rất thân thiện, dễ quét nhanh các gói tiêm phòng, chăm sóc sức khỏe và đặt lịch trực tuyến."
    },
    {
        "slug": "tyqt_heartofchelsea",
        "name": "Heart of Chelsea Veterinary Group — Nhóm Bệnh Viện Thú Y New York",
        "short_name": "Heart of Chelsea Vet",
        "url": "https://heartofchelsea.com/",
        "domain": "heartofchelsea.com",
        "category": "Urban Vet Group US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Sang Trọng Đô Thị • Ảnh Chỉnh Chu • Đặt Hẹn Nhanh",
        "location": "Hoa Kỳ (US)",
        "desc": "Chuỗi phòng khám thú y cao cấp tại Manhattan (New York) với phong cách đô thị hiện đại, bố cục gọn gàng và nhấn mạnh chất lượng chăm sóc tận tâm."
    },
    {
        "slug": "tyqt_vetopia",
        "name": "Vetopia Animal Health — Phòng Khám Thú Y Phong Cách Startup Hiện Đại",
        "short_name": "Vetopia Animal Health",
        "url": "https://vetopiaanimalhealth.com/",
        "domain": "vetopiaanimalhealth.com",
        "category": "Modern Startup Clinic US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "UI Sáng Tạo • Thoáng Sạch • Thân Thiện Thế Hệ Mới",
        "location": "Hoa Kỳ (US)",
        "desc": "Phòng khám thú y độc lập tại Mỹ nổi tiếng trong các bảng xếp hạng thiết kế web nhờ bố cục mới mẻ, thân thiện và thoát khỏi vẻ khô khan của phòng khám cũ."
    },
    {
        "slug": "tyqt_vettriage",
        "name": "VetTriage — Dịch Vụ Phân Loại Cấp Cứu Thú Y Qua Video 24/7",
        "short_name": "VetTriage 24/7",
        "url": "https://vettriage.com/",
        "domain": "vettriage.com",
        "category": "Emergency Triage Vet US",
        "category_vn": "Thú Y Quốc Tế — Mỹ",
        "tag": "intl-us-vet",
        "vibe": "Cấp Cứu 24/7 • Quy Trình Rõ • Chuyển Đổi Tức Thì",
        "location": "Hoa Kỳ (US)",
        "desc": "Dịch vụ kết nối bác sĩ thú y cấp cứu qua video 24/7 giúp chủ nuôi xử lý tình huống khẩn cấp kịp thời, bố cục tập trung mạnh vào nút bắt đầu tư vấn ngay."
    },
    {
        "slug": "tyqt_mountpleasant",
        "name": "Mount Pleasant Veterinary Group — Hệ Thống Thú Y Hàng Đầu Singapore",
        "short_name": "Mount Pleasant Vet SG",
        "url": "https://www.mountpleasant.com.sg/",
        "domain": "mountpleasant.com.sg",
        "category": "Vet Group Asia",
        "category_vn": "Thú Y Quốc Tế — Singapore",
        "tag": "intl-asia-vet",
        "vibe": "Chuẩn Châu Á • Đa Chi Nhánh • Uy Tín Lâu Năm",
        "location": "Singapore (SG)",
        "desc": "Hệ thống bệnh viện thú y lâu đời và lớn mạnh tại Singapore, bố cục gọn gàng, trình bày rõ mạng lưới phòng khám, dịch vụ cấp cứu sau giờ hành chính và đội ngũ bác sĩ."
    },
]

def main():
    results = []
    done_map = {}
    if os.path.exists(metadata_file):
        try:
            with open(metadata_file, "r", encoding="utf-8") as f:
                prev = json.load(f)
            for item in prev:
                if item.get("status") == "SUCCESS" and os.path.exists(os.path.join(kho_webp_dir, f"{item['slug']}_full.webp")):
                    done_map[item["slug"]] = item
        except Exception:
            pass

    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled", "--no-sandbox"]
        )
        for idx, item in enumerate(POOL, 1):
            slug = item["slug"]
            if slug in done_map:
                print(f"[{idx:02d}/{len(POOL)}] SKIP (cached): {slug} | orange={done_map[slug].get('orange_pct', 0)}%", flush=True)
                results.append(done_map[slug])
                continue

            print(f"\n[{idx:02d}/{len(POOL)}] Capturing {slug} -> {item['url']}", flush=True)
            rec = dict(item)
            rec["industry"] = "thu-y-quoc-te"
            rec["industry_name"] = "Website Thú Y Quốc Tế"
            rec["status"] = "FAIL"
            rec["audit_msg"] = ""
            rec["image"] = f"Anh_Chup_Website/{slug}.png"
            rec["thumb"] = f"Kho_Anh_Webp/{slug}_thumb.webp"
            rec["full"] = f"Kho_Anh_Webp/{slug}_full.webp"
            rec["fb"] = f"Kho_Anh_Webp/{slug}_fb.png"

            raw_png = os.path.join(output_dir, f"{slug}.png")
            full_webp = os.path.join(kho_webp_dir, f"{slug}_full.webp")

            context = browser.new_context(
                viewport={"width": 1440, "height": 900},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                ignore_https_errors=True
            )
            page = context.new_page()
            setup_page_protection(page)
            try:
                page.goto(item["url"], timeout=40000, wait_until="domcontentloaded")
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
                    document.querySelectorAll('button, a').forEach(el => {
                        const txt = (el.innerText || '').trim().toLowerCase();
                        if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'allow all', 'dismiss', 'close'].includes(txt)) {
                            try { el.click(); } catch(e) {}
                        }
                    });
                }""")
                time.sleep(1.0)
                capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.35)
                thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, slug, kho_webp_dir)
                valid, msg = verify_captured_image(full_webp)
                print(f"  [+] QA Vòng 1: {'PASS' if valid else 'FAIL'} - {msg}", flush=True)

                if not valid:
                    print("  [!] Self-Healing Vòng 2: Chụp lại với networkidle + delay 0.55s...", flush=True)
                    try:
                        page.goto(item["url"], timeout=50000, wait_until="networkidle")
                    except Exception:
                        page.goto(item["url"], timeout=45000, wait_until="load")
                    time.sleep(4.0)
                    page.evaluate("""() => {
                        document.querySelectorAll('[id*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [id*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), [class*="onetrust" i], [id*="onetrust" i], .modal-backdrop, .popup-overlay, [role="dialog"]:not(:has(main)):not(.dialog-off-canvas-main-canvas)').forEach(el => {
                            el.style.setProperty('display', 'none', 'important');
                            el.style.setProperty('visibility', 'hidden', 'important');
                        });
                    }""")
                    capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.55)
                    thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, slug, kho_webp_dir)
                    valid, msg = verify_captured_image(full_webp)
                    print(f"  [+] QA Vòng 2: {'PASS' if valid else 'FAIL'} - {msg}", flush=True)

                if valid:
                    orange_pct = compute_orange_score(full_webp)
                    rec["orange_pct"] = orange_pct
                    rec["thumb_kb"] = thumb_kb
                    rec["full_kb"] = full_kb
                    rec["fb_kb"] = fb_kb
                    rec["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
                    rec["audit_msg"] = msg
                    rec["status"] = "SUCCESS"
                    print(f"  [OK] {slug} | orange={orange_pct}% | full={full_kb}KB", flush=True)
                else:
                    rec["audit_msg"] = msg
                    for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{slug}_thumb.webp"), os.path.join(kho_webp_dir, f"{slug}_fb.png")]:
                        if os.path.exists(p_clean):
                            try: os.remove(p_clean)
                            except: pass
            except Exception as e:
                print(f"  [-] Error {slug}: {str(e)[:120]}", flush=True)
                rec["audit_msg"] = str(e)[:120]
                for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{slug}_thumb.webp"), os.path.join(kho_webp_dir, f"{slug}_fb.png")]:
                    if os.path.exists(p_clean):
                        try: os.remove(p_clean)
                        except: pass
            finally:
                context.close()

            results.append(rec)
            with open(metadata_file, "w", encoding="utf-8") as f:
                json.dump(results, f, ensure_ascii=False, indent=2)

        browser.close()

    ok_list = [r for r in results if r["status"] == "SUCCESS"]
    print(f"\n=== INTL CAPTURE POOL DONE: {len(ok_list)}/{len(POOL)} PASS ===", flush=True)
    for r in sorted(results, key=lambda x: (x["status"] != "SUCCESS", -x.get("orange_pct", 0))):
        print(f"  [{r['status']:7s}] orange={r.get('orange_pct', 0):5.2f}% | {r['slug']:22s} | {r.get('audit_msg', '')[:60]}", flush=True)

if __name__ == "__main__":
    main()
