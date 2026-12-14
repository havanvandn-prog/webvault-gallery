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
metadata_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_tone_cam_pool_audit.json")

os.makedirs(output_dir, exist_ok=True)
os.makedirs(kho_webp_dir, exist_ok=True)

def compute_orange_score(webp_path):
    """Đo tỷ lệ pixel màu cam / ấm trên vùng Hero + đầu trang (0..1800px) để nhận diện chuẩn tone màu cam."""
    try:
        im = Image.open(webp_path).convert("RGB")
        w, h = im.size
        crop_h = min(h, 1800)
        arr = np.asarray(im.crop((0, 0, w, crop_h)), dtype=np.int16)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        # Orange / warm amber / coral / terracotta:
        # R high (>=180), G medium (55..195), B low (<=125), R > G + 20, R - B >= 75
        mask = (r >= 180) & (g >= 55) & (g <= 195) & (b <= 125) & ((r - g) >= 20) & ((r - b) >= 75)
        pct = float(mask.mean() * 100.0)
        return round(pct, 2)
    except Exception:
        return 0.0

POOL = [
    # ================= VIỆT NAM (25 ứng viên -> chọn Top 20) =================
    {
        "region": "VN",
        "slug": "tyc_procare",
        "name": "Bệnh Viện Thú Y Procare — Chăm Sóc Sức Khỏe Toàn Diện Chó Mèo",
        "short_name": "Bệnh Viện Thú Y Procare",
        "url": "https://thuyprocare.com/",
        "domain": "thuyprocare.com",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Tone Ấm Thân Thiện • Khối Dịch Vụ Rõ Ràng • Hotline Nổi Bật",
        "location": "TP.HCM (VN)",
        "desc": "Hệ thống bệnh viện thú y lâu năm tại TP.HCM với đầy đủ chuyên khoa nội, ngoại, siêu âm và xét nghiệm. Bố cục phân nhóm dịch vụ trực quan, dễ tra cứu và chuyển đổi tốt cho quảng cáo tìm kiếm."
    },
    {
        "region": "VN",
        "slug": "tyc_solpet",
        "name": "Bệnh Viện Thú Y Solpet — Hệ Thống Đa Chuyên Khoa & Cấp Cứu 24/7",
        "short_name": "Bệnh Viện Thú Y Solpet",
        "url": "https://solpet.vn/",
        "domain": "solpet.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Tone Cam Vàng Năng Động • Đặt Lịch Nhanh • Chuỗi Chi Nhánh",
        "location": "Hà Nội (VN)",
        "desc": "Chuỗi bệnh viện thú y hiện đại tại Hà Nội nổi bật với sắc cam ấm áp, danh mục dịch vụ khám chữa bệnh - spa - khách sạn rành mạch và nút đặt lịch hẹn rõ ràng ngay đầu trang."
    },
    {
        "region": "VN",
        "slug": "tyc_pethealth",
        "name": "Bệnh Viện Thú Y PetHealth — Hệ Thống Bệnh Viện Thú Y Toàn Quốc",
        "short_name": "Bệnh Viện Thú Y PetHealth",
        "url": "https://pethealth.vn/",
        "domain": "pethealth.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Chuỗi Lớn Uy Tín • Nút CTA Cam Nổi Bật • Form Đặt Hẹn Rõ",
        "location": "Hà Nội & Toàn Quốc (VN)",
        "desc": "Một trong những hệ thống bệnh viện thú y lớn nhất miền Bắc với 20+ năm hoạt động. Giao diện nhấn mạnh độ tin cậy y khoa, mạng lưới chi nhánh phủ rộng và điểm nhấn CTA màu cam bắt mắt."
    },
    {
        "region": "VN",
        "slug": "tyc_hungvuong",
        "name": "Bệnh Viện Thú Y Hùng Vương — Cấp Cứu 24/24 & Chẩn Đoán Hình Ảnh",
        "short_name": "Bệnh Viện Thú Y Hùng Vương",
        "url": "https://bvtyhungvuong.com/",
        "domain": "bvtyhungvuong.com",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Tone Cam Nổi Bật • Cấp Cứu 24/24 • Bố Cục Chuyển Đổi",
        "location": "Hà Nội (VN)",
        "desc": "Bệnh viện thú y khu vực Thanh Xuân (Hà Nội) có điểm nhấn màu cam ấm dễ nhận diện, nổi bật dịch vụ cấp cứu 24/24, siêu âm X-quang và thông tin liên hệ rõ ràng trên màn hình đầu."
    },
    {
        "region": "VN",
        "slug": "tyc_tropicpet",
        "name": "Bệnh Viện Thú Y Tropicpet — Chăm Sóc & Cấp Cứu Thú Cưng 24/24",
        "short_name": "Bệnh Viện Thú Y Tropicpet",
        "url": "https://tropicpet.vn/",
        "domain": "tropicpet.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Hiện Đại & Thân Thiện • Ảnh Thật Sắc Nét • Bố Cục Thoáng",
        "location": "Hà Nội (VN)",
        "desc": "Hệ thống bệnh viện thú y có giao diện sạch đẹp, hình ảnh không gian phòng khám thực tế chỉn chu, trình bày rõ dịch vụ cấp cứu 24/24, tiêm phòng và đội ngũ bác sĩ."
    },
    {
        "region": "VN",
        "slug": "tyc_petvet",
        "name": "Bệnh Viện Thú Y Pet Vet — Khám Chữa Bệnh, Phẫu Thuật & Lưu Trú",
        "short_name": "Bệnh Viện Thú Y Pet Vet",
        "url": "https://petvet.vn/",
        "domain": "petvet.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Tone Ấm Thân Thiện • Đa Chi Nhánh • Dịch Vụ Toàn Diện",
        "location": "Vũng Tàu (VN)",
        "desc": "Hệ thống 3 chi nhánh bệnh viện thú y tại Vũng Tàu với bố cục hiện đại, trình bày mạch lạc các gói khám tổng quát, phẫu thuật, nha khoa và spa thú cưng."
    },
    {
        "region": "VN",
        "slug": "tyc_petcare",
        "name": "Bệnh Viện Thú Y PetCare — Chuẩn Y Khoa Thú Y Hàng Đầu TP.HCM",
        "short_name": "Bệnh Viện Thú Y PetCare",
        "url": "https://petcare.vn/",
        "domain": "petcare.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Chuyên Nghiệp Y Khoa • Tin Cậy Cao • Đa Ngôn Ngữ",
        "location": "TP.HCM (VN)",
        "desc": "Thương hiệu bệnh viện thú y tiên phong tại TP.HCM với giao diện gọn gàng, truyền tải mạnh uy tín chuyên môn, quy trình khám chữa bệnh và đội ngũ bác sĩ."
    },
    {
        "region": "VN",
        "slug": "tyc_govet",
        "name": "Phòng Khám Thú Y Govet — Cấp Cứu Thú Cưng 24/24 Gò Vấp",
        "short_name": "Phòng Khám Thú Y Govet",
        "url": "https://phongkhamthuygovet.com/",
        "domain": "phongkhamthuygovet.com",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Cấp Cứu 24/24 • Bố Cục Rõ Ràng • Dễ Chuyển Đổi",
        "location": "TP.HCM (VN)",
        "desc": "Phòng khám thú y tập trung mạnh vào dịch vụ cấp cứu 24/24, siêu âm, X-quang và phẫu thuật tại TP.HCM. Cấu trúc trang dễ quét nhanh thông tin dịch vụ và hotline."
    },
    {
        "region": "VN",
        "slug": "tyc_thuydanang",
        "name": "Bệnh Viện Thú Y Đà Nẵng — Khám Chữa Bệnh & Cấp Cứu Chó Mèo",
        "short_name": "Thú Y Đà Nẵng",
        "url": "https://thuydanang.vn/",
        "domain": "thuydanang.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Tone Ấm Thân Thiện • Dịch Vụ Địa Phương • CTA Rõ",
        "location": "Đà Nẵng (VN)",
        "desc": "Website phòng khám thú y uy tín khu vực miền Trung với danh mục dịch vụ khám, tiêm phòng, phẫu thuật và chăm sóc thú cưng dễ theo dõi."
    },
    {
        "region": "VN",
        "slug": "tyc_mypetclinic",
        "name": "My Pet Clinic Đà Nẵng — Bệnh Viện Thú Y 24h & Chẩn Đoán Chuyên Sâu",
        "short_name": "My Pet Clinic Đà Nẵng",
        "url": "https://mypetclinic.vn/",
        "domain": "mypetclinic.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Hiện Đại • Trực Cấp Cứu 24h • Trang Thiết Bị Rõ",
        "location": "Đà Nẵng (VN)",
        "desc": "Bệnh viện thú y tại Đà Nẵng giới thiệu rõ hệ thống máy móc chẩn đoán, đội ngũ bác sĩ và khung giờ hỗ trợ cấp cứu thú cưng linh hoạt."
    },
    {
        "region": "VN",
        "slug": "tyc_2vet",
        "name": "Hệ Thống Bệnh Viện Thú Y 2Vet — Đa Chuyên Khoa & Trực Cấp Cứu",
        "short_name": "Hệ Thống Thú Y 2Vet",
        "url": "https://2vet.vn/",
        "domain": "2vet.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Chuỗi Hiện Đại • Điểm Nhấn Cam Ấm • Đa Chuyên Khoa",
        "location": "Hà Nội & TP.HCM (VN)",
        "desc": "Chuỗi bệnh viện thú y quy mô lớn với thiết kế sáng thoáng, kết hợp sắc cam ấm nổi bật các nút đặt lịch và hệ thống chuyên khoa khám chữa bệnh bài bản."
    },
    {
        "region": "VN",
        "slug": "tyc_vpets",
        "name": "Bệnh Viện Thú Y VPet's — Cấp Cứu 24/24 & Phẫu Thuật Chỉnh Hình",
        "short_name": "Bệnh Viện Thú Y VPet's",
        "url": "https://vpets.vn/",
        "domain": "vpets.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Sạch Sẽ Hiện Đại • Chuyên Khoa Ngoại • Cấp Cứu 24/24",
        "location": "TP.HCM (VN)",
        "desc": "Bệnh viện thú y chuyên sâu phẫu thuật mô mềm, chỉnh hình và trực cấp cứu 24/24 tại TP.HCM. Bố cục website khoa học, nổi bật thế mạnh trang thiết bị phòng mổ."
    },
    {
        "region": "VN",
        "slug": "tyc_vetcenter",
        "name": "Hệ Thống Thú Y Vetcenter — Đặt Lịch Khám & Bảng Giá Minh Bạch",
        "short_name": "Hệ Thống Thú Y Vetcenter",
        "url": "https://vetcenter.vn/",
        "domain": "vetcenter.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Minh Bạch Dịch Vụ • Bố Cục Gọn • Dễ Đặt Lịch",
        "location": "Hà Nội (VN)",
        "desc": "Website phòng khám thú y thiết kế mạch lạc, hỗ trợ tra cứu dịch vụ khám chữa bệnh, tiêm phòng và đặt lịch hẹn nhanh chóng."
    },
    {
        "region": "VN",
        "slug": "tyc_petone",
        "name": "Bệnh Viện Thú Y Pet One — Chẩn Đoán CT Scan, Nội Soi & ICU",
        "short_name": "Bệnh Viện Thú Y Pet One",
        "url": "https://benhvienpetone.vn/",
        "domain": "benhvienpetone.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Bệnh Viện Kỹ Thuật Cao • Tone Ấm Nổi Bật • Chuỗi Cơ Sở",
        "location": "Hà Nội (VN)",
        "desc": "Hệ thống bệnh viện thú y quy mô lớn tại Hà Nội đầu tư CT Scan, siêu âm tim và phòng ICU. Giao diện trình bày rõ năng lực chuyên khoa và danh sách chi nhánh."
    },
    {
        "region": "VN",
        "slug": "tyc_baominhchau",
        "name": "Bệnh Viện Thú Y Bảo Minh Châu — Trung Tâm Y Tế Thú Cưng Cần Thơ",
        "short_name": "Thú Y Bảo Minh Châu",
        "url": "https://baominhchau.net/",
        "domain": "baominhchau.net",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Quy Mô Khu Vực • Trực Quan • Thông Tin Đầy Đủ",
        "location": "Cần Thơ (VN)",
        "desc": "Bệnh viện thú y hàng đầu khu vực miền Tây với bố cục rõ ràng, trình bày đầy đủ các hạng mục khám bệnh, xét nghiệm, tiêm phòng và chăm sóc thú cưng."
    },
    {
        "region": "VN",
        "slug": "tyc_tenlua",
        "name": "Phòng Khám Thú Y Tên Lửa — Đặt Hẹn Khám & Spa Thú Cưng Bình Tân",
        "short_name": "Phòng Khám Thú Y Tên Lửa",
        "url": "https://phongkhamthuytenlua.vn/",
        "domain": "phongkhamthuytenlua.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Thân Thiện • Đặt Hẹn Nhanh • CRO Địa Phương",
        "location": "TP.HCM (VN)",
        "desc": "Phòng khám thú y khu vực Bình Tân (TP.HCM) với bố cục gọn nhẹ, làm nổi bật dịch vụ khám chữa bệnh, spa thú cưng và nút gọi đặt lịch nhanh."
    },
    {
        "region": "VN",
        "slug": "tyc_thithi",
        "name": "Phòng Khám Thú Y Thi Thi Pet — Cấp Cứu 24/24 & Điều Trị Chuyên Sâu",
        "short_name": "Thú Y Thi Thi Pet",
        "url": "https://thuythithi.com/",
        "domain": "thuythithi.com",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Tốc Độ Nhanh • Cấp Cứu 24/24 • Rõ Dịch Vụ",
        "location": "TP.HCM (VN)",
        "desc": "Phòng khám thú y uy tín tại TP.HCM với tốc độ tải nhanh, cấu trúc danh mục điều trị - xét nghiệm - cấp cứu 24/24 rất dễ theo dõi."
    },
    {
        "region": "VN",
        "slug": "tyc_npet",
        "name": "Bệnh Viện Thú Y NPet — Khám Bệnh, Phẫu Thuật & Khách Sạn Thú Cưng",
        "short_name": "Bệnh Viện Thú Y NPet",
        "url": "https://npet.com.vn/",
        "domain": "npet.com.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Hiện Đại • Dịch Vụ Trọn Gói • Hình Ảnh Sạch Đẹp",
        "location": "Hà Nội (VN)",
        "desc": "Hệ thống bệnh viện thú y và chăm sóc thú cưng tại Hà Nội, thiết kế sáng sủa, cân bằng tốt giữa nội dung y khoa và dịch vụ spa - khách sạn thú cưng."
    },
    {
        "region": "VN",
        "slug": "tyc_goldpet",
        "name": "Bệnh Viện Thú Y Gold Pet — Cấp Cứu 24/7 & Bác Sĩ Khám Tại Nhà",
        "short_name": "Bệnh Viện Thú Y Gold Pet",
        "url": "https://goldpet.vn/",
        "domain": "goldpet.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Tone Vàng Cam Ấm • Cấp Cứu 24/7 • Khám Tại Nhà",
        "location": "Hà Nội (VN)",
        "desc": "Bệnh viện thú y nổi bật với tone vàng cam ấm áp, nhấn mạnh dịch vụ cấp cứu 24/7 và đội ngũ bác sĩ hỗ trợ khám chữa bệnh tận nhà."
    },
    {
        "region": "VN",
        "slug": "tyc_thuyhanoi",
        "name": "Bệnh Viện Thú Y Hà Nội — Chuyên Khoa Nội Ngoại & Nội Soi",
        "short_name": "Bệnh Viện Thú Y Hà Nội",
        "url": "https://benhvienthuyhanoi.com/",
        "domain": "benhvienthuyhanoi.com",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Chuyên Môn Cao • Cấu Trúc Bệnh Viện • Rõ Chuyên Khoa",
        "location": "Hà Nội (VN)",
        "desc": "Bệnh viện thú y chuyên điều trị các ca nội ngoại khoa phức tạp tại Hà Nội, trình bày rõ thế mạnh chuyên môn và dịch vụ chăm sóc thú cưng."
    },
    {
        "region": "VN",
        "slug": "tyc_hanoipetcare",
        "name": "Bệnh Viện Thú Y Hải Đăng (Hanoi Petcare) — Công Khai Bảng Giá",
        "short_name": "Hanoi Petcare",
        "url": "https://hanoipetcare.vn/",
        "domain": "hanoipetcare.vn",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Minh Bạch Bảng Giá • Đa Chi Nhánh • Dễ Chuyển Đổi",
        "location": "Hà Nội (VN)",
        "desc": "Hệ thống bệnh viện thú y có cấu trúc thân thiện với người chạy quảng cáo Google Ads nhờ bảng giá dịch vụ rõ ràng và điểm chạm đặt lịch thuận tiện."
    },
    {
        "region": "VN",
        "slug": "tyc_anipet",
        "name": "Bệnh Viện Thú Y AniPet — Cấp Cứu 24/7 & Điều Trị Nội Trú Thủ Đức",
        "short_name": "Bệnh Viện Thú Y AniPet",
        "url": "https://benhvienthuyanipet.com/",
        "domain": "benhvienthuyanipet.com",
        "category": "Veterinary Hospital VN",
        "category_vn": "Bệnh Viện Thú Y — Việt Nam",
        "tag": "vn-benh-vien-thu-y",
        "vibe": "Hiện Đại • Cấp Cứu 24/7 • Chăm Sóc Toàn Diện",
        "location": "TP. Thủ Đức (VN)",
        "desc": "Trung tâm y tế thú cưng quy mô lớn khu vực TP. Thủ Đức, trình bày rõ dịch vụ cấp cứu 24/7, phẫu thuật và lưu trú điều trị."
    },
    {
        "region": "VN",
        "slug": "tyc_samyang",
        "name": "Samyang Animal Clinic — Phòng Khám Thú Y Tiêu Chuẩn Hàn Quốc",
        "short_name": "Samyang Animal Clinic",
        "url": "https://www.samyanganimalclinic.com.vn/",
        "domain": "samyanganimalclinic.com.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Chuẩn Hàn Quốc • Giao Diện Sạch Đẹp • Hình Ảnh Chỉnh Chu",
        "location": "Hà Nội (VN)",
        "desc": "Phòng khám thú y tiêu chuẩn Hàn Quốc tại Hà Nội với phong cách thiết kế sạch sẽ, tinh tế, ảnh thực tế sắc nét và bố cục dễ đọc."
    },
    {
        "region": "VN",
        "slug": "tyc_pethealthcentre",
        "name": "Pet Health Centre — Trung Tâm Chăm Sóc Sức Khỏe Thú Cưng",
        "short_name": "Pet Health Centre",
        "url": "https://pethealthcentre.vn/",
        "domain": "pethealthcentre.vn",
        "category": "Veterinary Clinic VN",
        "category_vn": "Phòng Khám Thú Y — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Hiện Đại • Hệ Thống Chi Nhánh • Chuẩn CRO",
        "location": "TP.HCM & Đồng Nai (VN)",
        "desc": "Trung tâm y tế thú cưng với thiết kế hiện đại, phân chia rõ nhóm dịch vụ khám chữa bệnh, chẩn đoán hình ảnh và đặt lịch hẹn trực tuyến."
    },
    {
        "region": "VN",
        "slug": "tyc_pet5h",
        "name": "Pet5H (FiveVet) — Dịch Vụ Khám Chữa Bệnh Thú Cưng Tại Nhà",
        "short_name": "Pet5H FiveVet",
        "url": "https://pet5h.vn/",
        "domain": "pet5h.vn",
        "category": "Home Vet Service VN",
        "category_vn": "Thú Y Tại Nhà — Việt Nam",
        "tag": "vn-phong-kham-thu-y",
        "vibe": "Khám Tại Nhà • Bố Cục Gọn • CTA Đặt Lịch Nhanh",
        "location": "Việt Nam",
        "desc": "Mô hình dịch vụ bác sĩ thú y thăm khám tại nhà tiện lợi, giao diện gọn gàng tập trung vào nhu cầu đặt lịch nhanh và tư vấn trực tuyến."
    },

    # ================= QUỐC TẾ (13 ứng viên -> chọn Top 10, ưu tiên tone cam & UI/UX chuẩn gu) =================
    {
        "region": "INTL",
        "slug": "tyc_veg",
        "name": "VEG (Veterinary Emergency Group) — Bệnh Viện Cấp Cứu Thú Y 24/7",
        "short_name": "VEG Emergency Vet",
        "url": "https://www.veg.com/",
        "domain": "veg.com",
        "category": "Emergency Vet Hospital US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Tone Cam/San Hô",
        "tag": "intl-orange-vet",
        "vibe": "Tone Cam San Hô Nổi Bật • Cấp Cứu 24/7 • CRO Đỉnh Cao",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Chuỗi bệnh viện cấp cứu thú y 24/7 đình đám tại Mỹ. Nổi bật với bảng màu cam san hô rực rỡ, năng lượng tích cực, nút gọi cấp cứu và tìm cơ sở gần nhất ngay màn hình đầu."
    },
    {
        "region": "INTL",
        "slug": "tyc_petfolk",
        "name": "Petfolk — Chuỗi Phòng Khám Thú Y Hiện Đại Tone Cam Đất & Kem Ấm",
        "short_name": "Petfolk Veterinary",
        "url": "https://petfolk.com/",
        "domain": "petfolk.com",
        "category": "Modern Vet Brand US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Tone Cam Đất",
        "tag": "intl-orange-vet",
        "vibe": "Tone Cam Đất & Kem Ấm • UI/UX Đẳng Cấp • Thân Thiện",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Hình mẫu chuẩn mực về thiết kế website thú y tone ấm (cam đất terracotta kết hợp nền kem đào mềm mại). Phá bỏ hoàn toàn cảm giác lạnh lẽo của bệnh viện truyền thống."
    },
    {
        "region": "INTL",
        "slug": "tyc_banfield",
        "name": "Banfield Pet Hospital — Hệ Thống Bệnh Viện Thú Y Hàng Đầu Mỹ",
        "short_name": "Banfield Pet Hospital",
        "url": "https://www.banfield.com/",
        "domain": "banfield.com",
        "category": "Enterprise Vet Chain US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Tone Cam Chuẩn",
        "tag": "intl-orange-vet",
        "vibe": "Điểm Nhấn Cam Đậm • Tìm Chi Nhánh & Đặt Lịch • Chuẩn Chuỗi Lớn",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Chuỗi hơn 1.000 bệnh viện thú y lớn nhất nước Mỹ với nhận diện màu cam năng động, thanh đặt lịch hẹn trực tuyến nổi bật và cấu trúc gói chăm sóc sức khỏe cực kỳ bài bản."
    },
    {
        "region": "INTL",
        "slug": "tyc_heartandpaw",
        "name": "Heart + Paw — Trung Tâm Thú Y, Grooming & Chăm Sóc Toàn Diện",
        "short_name": "Heart + Paw",
        "url": "https://heartandpaw.com/",
        "domain": "heartandpaw.com",
        "category": "Modern Vet & Grooming US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Tone Ấm Hiện Đại",
        "tag": "intl-orange-vet",
        "vibe": "Tone Ấm Thân Thiện • Ảnh Thật Cảm Xúc • Booking Mượt",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Chuỗi trung tâm thú y kết hợp spa - lưu trú theo phong cách hiếu khách. Sử dụng màu nhấn cam ấm, typography mềm mại và bố cục dẫn dắt khách đặt lịch cực mượt."
    },
    {
        "region": "INTL",
        "slug": "tyc_sploot",
        "name": "Sploot Veterinary Care — Phòng Khám Thú Y Mở Cửa 365 Ngày",
        "short_name": "Sploot Veterinary Care",
        "url": "https://www.splootvets.com/",
        "domain": "splootvets.com",
        "category": "Modern Vet Brand US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Chuẩn UI/UX",
        "tag": "intl-orange-vet",
        "vibe": "Brand Editorial • Tone Ấm & Xanh Ngọc • Rating 4.9★ Nổi Bật",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Một trong những website thú y có UI/UX đẹp nhất nước Mỹ: kết hợp tinh tế giữa sắc ấm thân thiện, ảnh bác sĩ chân thực, đánh giá khách hàng và CTA đặt lịch rõ ràng."
    },
    {
        "region": "INTL",
        "slug": "tyc_bondvet",
        "name": "Bond Vet — Chuỗi Phòng Khám Thú Y Công Nghệ Cao & Khám Khẩn Cấp",
        "short_name": "Bond Vet",
        "url": "https://bondvet.com/",
        "domain": "bondvet.com",
        "category": "Tech-Enabled Vet US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Chuẩn UI/UX",
        "tag": "intl-modern-vet",
        "vibe": "Startup Tech Vet • Bố Cục Thoáng • CTA Đặt Lịch Trong Ngày",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Chuỗi phòng khám thú y đô thị nổi tiếng với trải nghiệm đặt lịch trong ngày mượt mà, phân tách rõ khám định kỳ và khám khẩn cấp cùng hệ thống icon minh họa hiện đại."
    },
    {
        "region": "INTL",
        "slug": "tyc_medvet",
        "name": "MedVet — Hệ Thống Bệnh Viện Chuyên Khoa & Cấp Cứu Thú Y",
        "short_name": "MedVet Hospitals",
        "url": "https://www.medvet.com/",
        "domain": "medvet.com",
        "category": "Specialty & ER Vet US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Chuyên Khoa",
        "tag": "intl-orange-vet",
        "vibe": "Điểm Nhấn Cam Ấm • Chuẩn Bệnh Viện Chuyên Khoa • Tìm Cơ Sở Nhanh",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Hệ thống bệnh viện thú y chuyên khoa và cấp cứu lớn tại Mỹ, kết hợp sắc cam ấm làm điểm nhấn CTA trên nền trắng sạch, rất đáng học hỏi về kiến trúc thông tin y khoa."
    },
    {
        "region": "INTL",
        "slug": "tyc_felixandfido",
        "name": "Felix & Fido — Phòng Khám Thú Y Boutique Phong Cách Hiện Đại",
        "short_name": "Felix & Fido Vet",
        "url": "https://felixandfido.com/",
        "domain": "felixandfido.com",
        "category": "Boutique Vet Clinic US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Boutique",
        "tag": "intl-modern-vet",
        "vibe": "Boutique Modern • Khoảng Trắng Thoáng • Cảm Xúc Gần Gũi",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Mẫu website phòng khám thú y boutique được giới thiết kế đánh giá cao nhờ bố cục thoáng, hình ảnh thú cưng đầy cảm xúc và nút đặt lịch hẹn nổi bật."
    },
    {
        "region": "INTL",
        "slug": "tyc_cityvet",
        "name": "CityVet — Hệ Thống Chăm Sóc Sức Khỏe, Tiêm Phòng & Grooming",
        "short_name": "CityVet",
        "url": "https://www.cityvet.com/",
        "domain": "cityvet.com",
        "category": "Full-Service Vet Chain US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Chuỗi Dịch Vụ",
        "tag": "intl-modern-vet",
        "vibe": "Năng Động & Sạch Sẽ • Đa Dịch Vụ • Bố Cục Chuyển Đổi",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Hệ thống bệnh viện thú y đa dịch vụ tại Mỹ với giao diện tươi sáng, phân khu rõ Khám bệnh - Cấp cứu - Grooming - Lưu trú giúp khách dễ chọn dịch vụ cần tìm."
    },
    {
        "region": "INTL",
        "slug": "tyc_trussvet",
        "name": "Truss Vet — Trung Tâm Thú Y Khẩn Cấp (Urgent Care) Hiện Đại",
        "short_name": "Truss Vet Urgent Care",
        "url": "https://www.trussvet.com/",
        "domain": "trussvet.com",
        "category": "Urgent Care Vet US",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Cấp Cứu Khẩn",
        "tag": "intl-modern-vet",
        "vibe": "Urgent Care UX • Typography Sắc Nét • Đặt Chỗ Tức Thì",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Website thú y khẩn cấp chuẩn UX hiện đại, tập trung giải quyết tâm lý lo lắng của chủ nuôi bằng thông tin thời gian chờ minh bạch và nút đặt chỗ ngay lập tức."
    },
    {
        "region": "INTL",
        "slug": "tyc_dutch",
        "name": "Dutch — Nền Tảng Bác Sĩ Thú Y Trực Tuyến & Kê Đơn Từ Xa",
        "short_name": "Dutch Online Vet",
        "url": "https://www.dutch.com/",
        "domain": "dutch.com",
        "category": "Vet Telehealth US",
        "category_vn": "Thú Y Công Nghệ Quốc Tế",
        "tag": "intl-modern-vet",
        "vibe": "D2C HealthTech • CRO Cực Mạnh • Bố Cục Gói Dịch Vụ Đẹp",
        "location": "Hoa Kỳ (Quốc Tế)",
        "desc": "Nền tảng tư vấn thú y trực tuyến thiết kế chuẩn D2C HealthTech với khối bảng giá gói thành viên, đánh giá khách hàng và luồng đăng ký tối ưu chuyển đổi cao."
    },
    {
        "region": "INTL",
        "slug": "tyc_junovet",
        "name": "Juno Vet — Phòng Khám Thú Y Thành Viên Phong Cách Sang Trọng",
        "short_name": "Juno Vet",
        "url": "https://www.junovet.com/",
        "domain": "junovet.com",
        "category": "Membership Vet Clinic CA",
        "category_vn": "Bệnh Viện Thú Y Quốc Tế — Cao Cấp",
        "tag": "intl-modern-vet",
        "vibe": "Premium Minimal • Không Gian Ấm Cúng • UI/UX Tinh Tế",
        "location": "Canada (Quốc Tế)",
        "desc": "Chuỗi phòng khám thú y thế hệ mới tại Canada với thẩm mỹ tinh tế, tập trung vào trải nghiệm không căng thẳng cho thú cưng và giao diện đặt lịch siêu mượt."
    },
    {
        "region": "INTL",
        "slug": "tyc_veshospital",
        "name": "VES Hospital Singapore — Bệnh Viện Cấp Cứu & Chuyên Khoa Châu Á",
        "short_name": "VES Hospital Singapore",
        "url": "https://www.veshospital.com.sg/",
        "domain": "veshospital.com.sg",
        "category": "Specialty Vet Asia",
        "category_vn": "Bệnh Viện Thú Y Châu Á",
        "tag": "intl-modern-vet",
        "vibe": "Chuẩn Quốc Tế Châu Á • Cấp Cứu 24/7 • Uy Tín Chuyên Khoa",
        "location": "Singapore (Quốc Tế)",
        "desc": "Bệnh viện thú y chuyên khoa và cấp cứu hàng đầu Singapore, giao diện chuyên nghiệp, nhấn mạnh đội ngũ bác sĩ chuyên sâu và quy trình tiếp nhận cấp cứu 24/7."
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
                print(f"[{idx:02d}/{len(POOL)}] SKIP (cached): {slug} | orange={done_map[slug].get('orange_pct', 0)}%")
                results.append(done_map[slug])
                continue

            print(f"\n[{idx:02d}/{len(POOL)}] Capturing {slug} -> {item['url']}")
            rec = dict(item)
            rec["industry"] = "thu-y-tone-cam"
            rec["industry_name"] = "Website Thú Y (Tone Cam)"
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
                        if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua'].includes(txt)) {
                            try { el.click(); } catch(e) {}
                        }
                    });
                }""")
                time.sleep(1.0)
                capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.35)
                thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, slug, kho_webp_dir)
                valid, msg = verify_captured_image(full_webp)
                print(f"  [+] QA Vòng 1: {'PASS' if valid else 'FAIL'} - {msg}")

                if not valid:
                    print("  [!] Self-Healing Vòng 2: Chụp lại với networkidle + delay 0.55s...")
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
                    print(f"  [+] QA Vòng 2: {'PASS' if valid else 'FAIL'} - {msg}")

                if valid:
                    orange_pct = compute_orange_score(full_webp)
                    rec["orange_pct"] = orange_pct
                    rec["thumb_kb"] = thumb_kb
                    rec["full_kb"] = full_kb
                    rec["fb_kb"] = fb_kb
                    rec["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
                    rec["audit_msg"] = msg
                    rec["status"] = "SUCCESS"
                    print(f"  [OK] {slug} | orange={orange_pct}% | full={full_kb}KB")
                else:
                    rec["audit_msg"] = msg
                    for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{slug}_thumb.webp"), os.path.join(kho_webp_dir, f"{slug}_fb.png")]:
                        if os.path.exists(p_clean):
                            try: os.remove(p_clean)
                            except: pass
            except Exception as e:
                print(f"  [-] Error {slug}: {str(e)[:120]}")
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

    ok_vn = [r for r in results if r["region"] == "VN" and r["status"] == "SUCCESS"]
    ok_intl = [r for r in results if r["region"] == "INTL" and r["status"] == "SUCCESS"]
    print(f"\n=== CAPTURE POOL DONE: VN={len(ok_vn)}/25 PASS | INTL={len(ok_intl)}/13 PASS ===")
    for r in sorted(results, key=lambda x: (x["region"] != "VN", x["status"] != "SUCCESS", -x.get("orange_pct", 0))):
        print(f"  [{r['region']:4s}] [{r['status']:7s}] orange={r.get('orange_pct', 0):5.2f}% | {r['slug']:22s} | {r.get('audit_msg', '')[:60]}")

if __name__ == "__main__":
    main()
