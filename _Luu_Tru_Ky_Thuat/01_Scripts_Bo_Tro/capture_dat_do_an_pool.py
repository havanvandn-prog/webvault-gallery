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
metadata_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "dat_do_an_pool_audit.json")

os.makedirs(output_dir, exist_ok=True)
os.makedirs(kho_webp_dir, exist_ok=True)

pool = [
    # === NHÓM 1 (VN): SÀN ĐẶT ĐỒ ĂN & CHUỖI PIZZA ĐẶT ONLINE ===
    {
        "name": "GrabFood Việt Nam — Sàn Đặt Đồ Ăn Giao Nhanh Trực Tuyến",
        "short_name": "GrabFood Việt Nam",
        "url": "https://food.grab.com/vn/vi/",
        "domain": "food.grab.com",
        "slug": "dda_grabfood",
        "category": "Food Delivery Platform VN",
        "category_vn": "Sàn Đặt Đồ Ăn Trực Tuyến — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "SuperApp UI • Tìm Quán Theo Địa Chỉ • CTA Chuyển Đổi Cao",
        "location": "Toàn Quốc (VN)",
        "desc": "Nền tảng đặt đồ ăn trực tuyến hàng đầu Việt Nam. Màn hình đầu nổi bật ô nhập địa chỉ giao hàng, phân nhóm món ăn trực quan và hệ thống thẻ quán ăn tối ưu tỷ lệ đặt đơn."
    },
    {
        "name": "Capichi Food Delivery — Nền Tảng Đặt Đồ Ăn Đa Ngôn Ngữ Tại VN",
        "short_name": "Capichi Delivery",
        "url": "https://www.order.capichiapp.com/en",
        "domain": "order.capichiapp.com",
        "slug": "dda_capichi",
        "category": "Food Delivery Platform VN",
        "category_vn": "Sàn Đặt Đồ Ăn Trực Tuyến — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "Modern Delivery App • Sạch Sẽ • Ưu Đãi Rõ Ràng",
        "location": "TP.HCM, Hà Nội & Đà Nẵng",
        "desc": "Nền tảng đặt đồ ăn hướng đến giới văn phòng và khách quốc tế tại Việt Nam. Bố cục tối giản, phân loại ẩm thực Nhật - Hàn - Việt rõ ràng kèm bộ lọc giao hàng nhanh."
    },
    {
        "name": "Pizza 4P's Delivery — Đặt Pizza Thủ Công Cao Cấp Giao Tận Nơi",
        "short_name": "Pizza 4P's Delivery",
        "url": "https://delivery.pizza4ps.com/",
        "domain": "delivery.pizza4ps.com",
        "slug": "dda_pizza4ps",
        "category": "Artisan Pizza Delivery VN",
        "category_vn": "Đặt Pizza & Món Ý Online — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "Editorial Food Ordering • Ảnh Món Ăn Sắc Nét • Trải Nghiệm Tinh Tế",
        "location": "TP.HCM, Hà Nội & Đà Nẵng",
        "desc": "Cổng đặt hàng trực tuyến riêng của thương hiệu Pizza 4P's. Thiết kế tinh giản đậm chất Nhật, nổi bật tính năng đặt pizza nửa-nửa, ảnh món ăn kích thích vị giác và luồng giỏ hàng mượt."
    },
    {
        "name": "Domino's Pizza Việt Nam — Đặt Pizza Online Giao Nhanh 30 Phút",
        "short_name": "Domino's Pizza VN",
        "url": "https://dominos.vn/",
        "domain": "dominos.vn",
        "slug": "dda_dominos",
        "category": "QSR Pizza Ordering VN",
        "category_vn": "Đặt Pizza & Món Ý Online — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "High-Conversion QSR • Chọn Giao Hàng/Mang Về Ngay Hero • Voucher Nổi Bật",
        "location": "Toàn Quốc (VN)",
        "desc": "Website đặt pizza chuẩn CRO với thanh chọn Giao tận nơi / Đến lấy ngay đầu trang. Trình bày rõ combo ưu đãi mua 1 tặng 1, tùy chỉnh đế bánh và theo dõi đơn hàng trực tiếp."
    },
    {
        "name": "The Pizza Company Việt Nam — Đặt Pizza & Combo Tiệc Giao Nóng",
        "short_name": "The Pizza Company VN",
        "url": "https://thepizzacompany.vn/",
        "domain": "thepizzacompany.vn",
        "slug": "dda_pizzacompany",
        "category": "QSR Pizza Ordering VN",
        "category_vn": "Đặt Pizza & Món Ý Online — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "Brand Color Nổi Bật • Menu Lưới 4 Cột • Nút Mua Ngay Rõ Ràng",
        "location": "Toàn Quốc (VN)",
        "desc": "Hệ thống đặt món trực tuyến của The Pizza Company với nhận diện xanh lá đặc trưng. Thực đơn chia tab khoa học (Pizza, Khai vị, Mỳ Ý, Combo), giá niêm yết và nút chọn size nhanh."
    },
    {
        "name": "Pizza Hut Việt Nam — Đặt Pizza, Mỳ Ý & Gà Rán Giao Tận Nhà",
        "short_name": "Pizza Hut VN",
        "url": "https://pizzahut.vn/",
        "domain": "pizzahut.vn",
        "slug": "dda_pizzahut",
        "category": "QSR Pizza Ordering VN",
        "category_vn": "Đặt Pizza & Món Ý Online — Việt Nam",
        "tag": "vn-platform-pizza",
        "vibe": "Fast Ordering UX • Tab Khuyến Mãi Đậm • Thao Tác 1 Chạm",
        "location": "Toàn Quốc (VN)",
        "desc": "Cổng đặt món online của Pizza Hut Việt Nam tối ưu tốc độ chọn combo gia đình và tiệc tại gia. Giao diện hiện đại, ưu tiên thanh nhập địa chỉ và danh mục khuyến mãi ngay phía trên."
    },

    # === NHÓM 2 (VN): CHUỖI GÀ RÁN, BURGER & FAST FOOD ĐẶT TRỰC TUYẾN ===
    {
        "name": "Al Fresco's Việt Nam — Đặt Pizza, Sườn Nướng & Burger Giao Tận Nơi",
        "short_name": "Al Fresco's Việt Nam",
        "url": "https://alfrescos.com.vn/",
        "domain": "alfrescos.com.vn",
        "slug": "dda_alfrescos",
        "category": "Casual Dining Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Warm Dining UI • Hình Ảnh Món Âu Hấp Dẫn • Đặt Hàng Dễ Dàng",
        "location": "TP.HCM, Hà Nội & Đà Nẵng",
        "desc": "Website đặt món của chuỗi nhà hàng Âu Al Fresco's. Bố cục kết hợp khéo léo giữa hình ảnh món ăn đậm chất ẩm thực, thực đơn đặt giao tận nơi rõ ràng và khu vực ưu đãi thành viên."
    },
    {
        "name": "Jollibee Việt Nam — Đặt Gà Giòn Vui Vẻ & Mỳ Ý Giao Tận Nơi",
        "short_name": "Jollibee Việt Nam",
        "url": "https://jollibee.com.vn/",
        "domain": "jollibee.com.vn",
        "slug": "dda_jollibee",
        "category": "Fast Food Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Playful Brand UI • Màu Đỏ Kích Thích Vị Giác • CTA Đặt Ngay Lớn",
        "location": "Toàn Quốc (VN)",
        "desc": "Website đặt hàng chính thức của Jollibee Việt Nam với thiết kế trẻ trung, màu sắc thương hiệu rực rỡ. Làm nổi bật các combo bán chạy, dịch vụ đặt tiệc sinh nhật và hotline đặt nhanh."
    },
    {
        "name": "Popeyes Việt Nam — Đặt Gà Rán Cajun Louisiana Trực Tuyến",
        "short_name": "Popeyes Việt Nam",
        "url": "https://popeyes.vn/",
        "domain": "popeyes.vn",
        "slug": "dda_popeyes",
        "category": "Fast Food Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Bold Orange QSR • Menu Trực Quan • Tối Ưu Đặt Combo Nhanh",
        "location": "TP.HCM & Hà Nội",
        "desc": "Giao diện đặt gà rán trực tuyến đậm năng lượng với tông cam đặc trưng của Popeyes. Trình bày thực đơn theo dạng thẻ lớn kèm giá rõ ràng, thuận tiện chọn combo và thanh toán nhanh."
    },
    {
        "name": "KFC Việt Nam — Hệ Thống Đặt Gà Rán & Combo Trực Tuyến",
        "short_name": "KFC Việt Nam",
        "url": "https://kfcvietnam.com.vn/",
        "domain": "kfcvietnam.com.vn",
        "slug": "dda_kfc",
        "category": "Fast Food Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Clean Card Grid • Thanh Bắt Đầu Đặt Hàng Cố Định • UX Mượt",
        "location": "Toàn Quốc (VN)",
        "desc": "Website đặt hàng KFC Việt Nam thiết kế theo chuẩn quốc tế với thanh bắt đầu đặt hàng nổi bật. Danh mục món ăn phân tầng rõ ràng từ Combo 1 người, Combo nhóm đến Gà rán và Burger."
    },
    {
        "name": "Lotteria Việt Nam — Đặt Gà Rán, Burger & Cơm Trưa Online",
        "short_name": "Lotteria Việt Nam",
        "url": "https://www.lotteria.vn/",
        "domain": "lotteria.vn",
        "slug": "dda_lotteria",
        "category": "Fast Food Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Compact Menu Grid • Ưu Đãi Bestseller • Tối Ưu Khách Văn Phòng",
        "location": "Toàn Quốc (VN)",
        "desc": "Cổng đặt món nhanh của Lotteria Việt Nam với bố cục gọn gàng, tốc độ tải nhanh. Hiển thị trực diện danh mục Bestseller, khuyến mãi ngày và nút thêm vào giỏ hàng rõ nét."
    },
    {
        "name": "Bonchon Chicken VN — Đặt Gà Rán Sốt Hàn Quốc Giao Tận Nơi",
        "short_name": "Bonchon Chicken VN",
        "url": "https://bonchon.com.vn/",
        "domain": "bonchon.com.vn",
        "slug": "dda_bonchon",
        "category": "Korean Fried Chicken VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Modern Dark/Red Accent • Visual Món Ăn Đậm Chất • CTA Rõ",
        "location": "TP.HCM & Hà Nội",
        "desc": "Website thương hiệu gà rán Hàn Quốc Bonchon tại Việt Nam. Sử dụng nhiếp ảnh ẩm thực cận cảnh đầy thu hút, bố cục hiện đại kết hợp nút đặt hàng online và tìm chi nhánh thuận tiện."
    },
    {
        "name": "Burger King Việt Nam — Đặt Burger Bò Nướng Lửa Giao Miễn Phí",
        "short_name": "Burger King VN",
        "url": "https://www.burgerking.vn/",
        "domain": "burgerking.vn",
        "slug": "dda_burgerking",
        "category": "Burger Delivery VN",
        "category_vn": "Gà Rán, Burger & Fast Food — Việt Nam",
        "tag": "vn-qsr",
        "vibe": "Classic Fast Food • Banner Combo Giá Sốc • Chọn Món Nhanh",
        "location": "TP.HCM, Hà Nội & Đà Nẵng",
        "desc": "Cổng đặt burger trực tuyến của Burger King Việt Nam. Tập trung thẳng vào banner khuyến mãi combo và lưới thực đơn giúp khách chọn nhanh Whopper, gà rán và đặt giao hàng."
    },

    # === NHÓM 3 (VN): ĐẶT ĐỒ ĂN HEALTHY, EAT CLEAN & SALAD GIAO TẬN NƠI ===
    {
        "name": "Fitfood Vietnam — Đặt Gói Ăn Healthy & Eat Clean Theo Tuần",
        "short_name": "Fitfood Vietnam",
        "url": "https://fitfood.vn/",
        "domain": "fitfood.vn",
        "slug": "dda_fitfood",
        "category": "Healthy Meal Prep VN",
        "category_vn": "Đặt Đồ Ăn Healthy & Eat Clean — Việt Nam",
        "tag": "vn-healthy",
        "vibe": "Subscription Meal Prep • Quy Trình 3 Bước Rõ • Chuẩn CRO Google Ads",
        "location": "TP. Hồ Chí Minh",
        "desc": "Website chuẩn mực nhất tại Việt Nam về mô hình đặt gói ăn Eat Clean theo tuần/tháng. Trình bày mạch lạc cách thức đặt hàng, thực đơn xoay vòng tính sẵn calories và đánh giá khách hàng."
    },
    {
        "name": "I'm Salad — Đặt Salad Tươi & Gói Ăn Healthy Dân Văn Phòng",
        "short_name": "I'm Salad",
        "url": "https://iamsalad.com/",
        "domain": "iamsalad.com",
        "slug": "dda_iamsalad",
        "category": "Salad & Healthy Delivery VN",
        "category_vn": "Đặt Đồ Ăn Healthy & Eat Clean — Việt Nam",
        "tag": "vn-healthy",
        "vibe": "Fresh Green Aesthetic • Tinh Gọn Hiện Đại • Ảnh Salad Bắt Mắt",
        "location": "TP. Hồ Chí Minh",
        "desc": "Thương hiệu salad và bữa ăn lành mạnh có giao diện xanh mát, thoáng đãng. Bố cục tập trung giới thiệu thực đơn salad, gói ăn theo tuần và thông điệp sống khỏe đầy thuyết phục."
    },
    {
        "name": "Lala Salad — Đặt Salad & Cơm Tấm Healthy Giao Tận Nơi",
        "short_name": "Lala Salad",
        "url": "https://lalasalad.com/",
        "domain": "lalasalad.com",
        "slug": "dda_lalasalad",
        "category": "Healthy Food Ordering VN",
        "category_vn": "Đặt Đồ Ăn Healthy & Eat Clean — Việt Nam",
        "tag": "vn-healthy",
        "vibe": "Clean E-Commerce • Tông Xanh Tươi Mát • Menu Dễ Chọn",
        "location": "TP. Hồ Chí Minh",
        "desc": "Website đặt món Eat Clean nổi bật với các dòng salad trộn và cơm gạo lứt ít béo. Thiết kế gọn gàng, ảnh chụp món ăn thật rõ ràng và tích hợp giỏ hàng đặt trực tiếp trên web."
    },
    {
        "name": "Mr.Eco Healthy Food — Đặt Thực Đơn Eat Clean Giao Nóng Hà Nội",
        "short_name": "Mr.Eco Healthy Food",
        "url": "https://mrecohealthy.com/",
        "domain": "mrecohealthy.com",
        "slug": "dda_mreco",
        "category": "Healthy Meal Delivery VN",
        "category_vn": "Đặt Đồ Ăn Healthy & Eat Clean — Việt Nam",
        "tag": "vn-healthy",
        "vibe": "Natural Brand Palette • Phân Gói Theo Mục Tiêu • Thân Thiện",
        "location": "Hà Nội",
        "desc": "Hệ thống đặt bữa ăn Eat Clean tại Hà Nội với giao diện thân thiện, dễ đọc. Chia gói thực đơn rõ ràng theo nhu cầu giảm cân, tăng cơ và bữa trưa văn phòng."
    },
    {
        "name": "Healthy Eating VN — Bếp Ăn Giảm Cân & Gói Eat Clean Giao Hàng Ngày",
        "short_name": "Healthy Eating VN",
        "url": "https://healthyeating.shop/",
        "domain": "healthyeating.shop",
        "slug": "dda_healthyeating",
        "category": "Eat Clean Subscription VN",
        "category_vn": "Đặt Đồ Ăn Healthy & Eat Clean — Việt Nam",
        "tag": "vn-healthy",
        "vibe": "Direct Conversion • Bảng Giá Gói Ăn Rõ • Tối Ưu Chốt Đơn",
        "location": "TP. Hồ Chí Minh",
        "desc": "Bếp ăn Eat Clean thiết kế tối ưu chuyển đổi với danh sách gói ăn giảm cân, bảng giá minh bạch và thực đơn tuần trực quan giúp khách hàng dễ dàng chọn gói và đặt ngay."
    },

    # === NHÓM 4 (VN): ĐẶT SUSHI, HẢI SẢN, CƠM TẤM, SET LẨU & BÁNH GIAO NÓNG ===
    {
        "name": "Đảo Hải Sản — Đặt Hải Sản, Sushi & Sashimi Giao Nhanh 2H",
        "short_name": "Đảo Hải Sản",
        "url": "https://daohaisan.vn/",
        "domain": "daohaisan.vn",
        "slug": "dda_daohaisan",
        "category": "Seafood & Sashimi Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "High-Speed Food E-Com • Cam Kết Giao 2H • Lưới Sản Phẩm Chặt Chẽ",
        "location": "TP. Hồ Chí Minh",
        "desc": "Website thương mại điện tử đặt hải sản chế biến sẵn, sushi và sashimi hàng đầu TP.HCM. Tốc độ tải cực nhanh, nổi bật cam kết giao 2H, 1 đổi 1 và nút thêm giỏ hàng chuẩn CRO."
    },
    {
        "name": "Hải Sản Hoàng Gia — Đặt Hải Sản Chế Biến Sẵn Giao Tận Nhà",
        "short_name": "Hải Sản Hoàng Gia",
        "url": "https://haisanhoanggia.com/",
        "domain": "haisanhoanggia.com",
        "slug": "dda_haisanhoanggia",
        "category": "Premium Seafood Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Premium E-Commerce • Danh Mục Món Chế Biến Sẵn • Tín Hiệu Uy Tín Cao",
        "location": "TP. Hồ Chí Minh",
        "desc": "Hệ thống đặt hải sản cao cấp chế biến sẵn giao nóng tận nơi. Giao diện sang trọng, phân rõ món ăn liền và hải sản tươi sống, đầy đủ cam kết nguồn gốc và hotline tư vấn."
    },
    {
        "name": "Let's Sushi — Đặt Set Sushi, Sashimi & Cơm Nhật Giao Tận Nơi",
        "short_name": "Let's Sushi",
        "url": "https://letsushi.vn/",
        "domain": "letsushi.vn",
        "slug": "dda_letsushi",
        "category": "Japanese Sushi Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Japanese Minimalist • Ảnh Set Sushi Sắc Nét • Menu Dễ Chọn",
        "location": "Hà Nội",
        "desc": "Thương hiệu đặt sushi giao tận nơi nổi tiếng tại Hà Nội. Thiết kế tối giản chuẩn Nhật, trình bày các set sushi gia đình và combo văn phòng trực quan, dễ bấm đặt món."
    },
    {
        "name": "Tokyo Deli Home — Đặt Món Nhật & Bento Giao Hàng Tận Nơi",
        "short_name": "Tokyo Deli Home",
        "url": "https://tokyodelihome.com.vn/",
        "domain": "tokyodelihome.com.vn",
        "slug": "dda_tokyodelihome",
        "category": "Japanese Food Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Clean Retail Menu • Combo Gia Đình & Bento • Trải Nghiệm Quen Thuộc",
        "location": "TP.HCM & Hà Nội",
        "desc": "Kênh đặt món giao tận nhà chính thức của chuỗi Tokyo Deli. Bố cục sáng rõ, phân loại khoa học theo Sashimi, Sushi, Bento và Combo giúp khách dễ dàng chọn bữa ăn nhanh."
    },
    {
        "name": "Cơm Tấm Phúc Lộc Thọ — Đặt Cơm Tấm Truyền Thống Giao Tận Nơi",
        "short_name": "Cơm Tấm Phúc Lộc Thọ",
        "url": "https://comtamphucloctho.vn/",
        "domain": "comtamphucloctho.vn",
        "slug": "dda_comtamphucloctho",
        "category": "Vietnamese Rice Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Warm Heritage Brand • Menu Cơm Tấm Trực Quan • Nhận Diện Độc Đáo",
        "location": "TP. Hồ Chí Minh",
        "desc": "Chuỗi cơm tấm hàng đầu TP.HCM với website mang đậm bản sắc Việt hiện đại. Thực đơn món chính, món thêm và combo đặt online trình bày sắc nét, dễ tạo cảm giác thèm ăn."
    },
    {
        "name": "Gofood — Đặt Set Lẩu, Nướng BBQ & Sashimi Giao Tận Nhà",
        "short_name": "Gofood",
        "url": "https://gofood.vn/",
        "domain": "gofood.vn",
        "slug": "dda_gofood",
        "category": "Hotpot & BBQ Box Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Structured Food Store • Combo Tiệc Tại Gia • SEO & Danh Mục Mạnh",
        "location": "Hà Nội & TP.HCM",
        "desc": "Hệ thống cung cấp set lẩu, thịt nướng BBQ cắt sẵn và sashimi giao tận nhà. Giao diện bán lẻ thực phẩm bài bản, tối ưu SEO bề mặt tốt và phân mục sản phẩm cực kỳ rõ ràng."
    },
    {
        "name": "Bánh Mì Huynh Hoa — Đặt Bánh Mì Đặc Sản Sài Gòn Trực Tuyến",
        "short_name": "Bánh Mì Huynh Hoa",
        "url": "https://banhmihuynhhoa.vn/",
        "domain": "banhmihuynhhoa.vn",
        "slug": "dda_banhmihuynhhoa",
        "category": "Artisan Banh Mi Ordering VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Storytelling + Direct Order • Nhận Diện Thương Hiệu Mạnh • Gọn Gàng",
        "location": "TP. Hồ Chí Minh",
        "desc": "Website thương hiệu Bánh Mì Huynh Hoa kết hợp câu chuyện ẩm thực Sài Gòn với luồng đặt hàng trực tuyến tiện lợi. Thiết kế ấm áp, sạch sẽ và nổi bật sản phẩm chủ lực."
    },
    {
        "name": "The Coffee House Delivery — Đặt Đồ Uống & Bánh Ngọt Giao Nhanh",
        "short_name": "The Coffee House",
        "url": "https://thecoffeehouse.com/",
        "domain": "thecoffeehouse.com",
        "slug": "dda_thecoffeehouse",
        "category": "F&B Beverage & Pastry Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Modern Lifestyle F&B • Bố Cục Thoáng Đẹp • Tốc Độ Tải Nhanh",
        "location": "Toàn Quốc (VN)",
        "desc": "Website đặt món và đồ uống chuẩn mực của The Coffee House. Thẩm mỹ hiện đại, khoảng trắng tinh tế, ảnh sản phẩm đồng bộ và trải nghiệm xem menu mượt mà."
    },

    # === NHÓM 5 (QUỐC TẾ): CHUẨN UI/UX & CRO ĐẶT ĐỒ ĂN TOÀN CẦU ===
    {
        "name": "Wolt — Nền Tảng Đặt Đồ Ăn & Giao Hàng Chuẩn Bắc Âu",
        "short_name": "Wolt",
        "url": "https://wolt.com/",
        "domain": "wolt.com",
        "slug": "dda_wolt",
        "category": "Global Food Delivery Platform",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Scandinavian Minimalism • Hero Nhập Địa Chỉ Sắc Nét • UX Đỉnh Cao",
        "location": "Phần Lan & Châu Âu",
        "desc": "Biểu tượng thiết kế UI/UX toàn cầu trong ngành giao đồ ăn. Phong cách tối giản Bắc Âu, điểm nhấn xanh ngọc tinh tế, thanh nhập địa chỉ ngay trung tâm và hình ảnh ẩm thực sống động."
    },
    {
        "name": "Glovo — Nền Tảng Đặt Đồ Ăn Giao Nhanh Đa Quốc Gia",
        "short_name": "Glovo",
        "url": "https://glovoapp.com/en",
        "domain": "glovoapp.com",
        "slug": "dda_glovo",
        "category": "Global Food Delivery Platform",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Vibrant Yellow Branding • Hero Tương Tác Mạnh • Tối Ưu Chuyển Đổi",
        "location": "Tây Ban Nha & Châu Âu",
        "desc": "Nền tảng giao đồ ăn hàng đầu Châu Âu với nhận diện vàng rực rỡ đầy năng lượng. Màn hình đầu tập trung tuyệt đối vào hành động nhập địa chỉ đặt món, kết hợp khối lợi ích dễ quét."
    },
    {
        "name": "Sweetgreen — Đặt Salad & Grain Bowls Chuẩn Thiết Kế Mỹ",
        "short_name": "Sweetgreen",
        "url": "https://www.sweetgreen.com/",
        "domain": "sweetgreen.com",
        "slug": "dda_sweetgreen",
        "category": "Fast-Casual Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Editorial Fast-Casual • Typography Sang Trọng • Nhiếp Ảnh Ẩm Thực Đỉnh",
        "location": "Hoa Kỳ",
        "desc": "Hình mẫu toàn cầu cho website đặt đồ ăn healthy cao cấp. Typography tinh tế, bố cục tạp chí kết hợp nút Order Now nổi bật và ảnh nguyên liệu tươi sống đạt chuẩn nghệ thuật."
    },
    {
        "name": "Dig Inn — Đặt Bữa Ăn Theo Mùa & Catering Trực Tuyến",
        "short_name": "Dig Inn",
        "url": "https://www.diginn.com/",
        "domain": "diginn.com",
        "slug": "dda_diginn",
        "category": "Seasonal Food Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Warm Organic UI • Bố Cục Grid Đẹp • Đa Kênh Delivery/Pickup/Catering",
        "location": "New York, Hoa Kỳ",
        "desc": "Thương hiệu đặt bữa ăn theo mùa nổi tiếng tại New York. Thiết kế ấm cúng, gần gũi với bảng màu tự nhiên, phân rõ lựa chọn giao tận nơi, đến lấy và đặt tiệc văn phòng."
    },
    {
        "name": "Shake Shack — Đặt Burger & Đồ Ăn Nhanh Cao Cấp Trực Tuyến",
        "short_name": "Shake Shack",
        "url": "https://shakeshack.com/",
        "domain": "shakeshack.com",
        "slug": "dda_shakeshack",
        "category": "Premium Burger Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Modern QSR Icon • Clean White & Green • Visual Món Ăn Cực Đẹp",
        "location": "Hoa Kỳ & Toàn Cầu",
        "desc": "Chuỗi burger cao cấp với website đặt món hiện đại, sạch sẽ. Cân bằng hoàn hảo giữa không gian trắng thoáng đãng, hình ảnh burger hấp dẫn và nút Order Now xuyên suốt."
    },
    {
        "name": "Tender Greens — Đặt Bữa Ăn Chef-Driven Giao Tận Nơi",
        "short_name": "Tender Greens",
        "url": "https://www.tendergreens.com/",
        "domain": "tendergreens.com",
        "slug": "dda_tendergreens",
        "category": "Chef-Driven Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Fresh Editorial • Storytelling Nguyên Liệu • CTA Đặt Hàng Mượt",
        "location": "California, Hoa Kỳ",
        "desc": "Website đặt món của chuỗi nhà hàng California nổi tiếng. Giao diện sáng tạo, nhấn mạnh độ tươi ngon của nguyên liệu nông trại và tối ưu trải nghiệm đặt món online lẫn catering."
    },
    {
        "name": "Thistle — Đặt Bữa Ăn Dinh Dưỡng Giao Hàng Tuần Chuẩn D2C",
        "short_name": "Thistle",
        "url": "https://www.thistle.co/",
        "domain": "thistle.co",
        "slug": "dda_thistle",
        "category": "D2C Meal Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "High-CRO Subscription • Phễu Onboarding Rõ • Social Proof Mạnh",
        "location": "Hoa Kỳ",
        "desc": "Mẫu website D2C đặt bữa ăn dinh dưỡng có phễu chuyển đổi cực tốt. Trình bày trực quan lợi ích sức khỏe, thực đơn mẫu hàng tuần, đánh giá thực tế và nút bắt đầu chọn gói nổi bật."
    },
    {
        "name": "Methodology — Đặt Bữa Ăn Healthy Cao Cấp Chuẩn Luxury Wellness",
        "short_name": "Methodology",
        "url": "https://www.gomethodology.com/",
        "domain": "gomethodology.com",
        "slug": "dda_methodology",
        "category": "Luxury Meal Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Luxury Wellness UI • Đóng Gói Hũ Thủy Tinh • Thẩm Mỹ Tinh Tế",
        "location": "California, Hoa Kỳ",
        "desc": "Dịch vụ giao bữa ăn dinh dưỡng phân khúc cao cấp. Giao diện tối giản sang trọng, bảng màu thanh lịch, nhấn mạnh tiêu chuẩn nguyên liệu sạch và bằng chứng khoa học."
    },
    {
        "name": "Marley Spoon — Đặt Hộp Nguyên Liệu & Công Thức Nấu Ăn Tại Nhà",
        "short_name": "Marley Spoon",
        "url": "https://marleyspoon.com/",
        "domain": "marleyspoon.com",
        "slug": "dda_marleyspoon",
        "category": "Meal Kit Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Warm Culinary Grid • Menu Hàng Tuần Trực Quan • CRO Tối Ưu",
        "location": "Hoa Kỳ & Châu Âu",
        "desc": "Nền tảng đặt meal kit hợp tác cùng Martha Stewart. Bố cục ấm cúng, trình bày thực đơn hàng chục món mỗi tuần kèm thời gian nấu và luồng chọn gói 3 bước rất dễ thao tác."
    },
    {
        "name": "Sakara Life — Đặt Chương Trình Dinh Dưỡng Thực Vật Cao Cấp",
        "short_name": "Sakara Life",
        "url": "https://www.sakara.com/",
        "domain": "sakara.com",
        "slug": "dda_sakara",
        "category": "Luxury Plant-Based Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "High-Fashion Editorial • Font Serif Sang • Visual Đẳng Cấp",
        "location": "New York, Hoa Kỳ",
        "desc": "Website đặt bữa ăn organic định vị cao cấp như tạp chí thời trang. Thiết kế cực kỳ tinh tế với typography serif, hình ảnh món ăn nghệ thuật và khu vực bằng chứng truyền thông uy tín."
    },
    {
        "name": "Tovala — Đặt Bữa Ăn Chế Biến Sẵn Kết Hợp Lò Nướng Thông Minh",
        "short_name": "Tovala",
        "url": "https://www.tovala.com/",
        "domain": "tovala.com",
        "slug": "dda_tovala",
        "category": "Smart Meal Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Tech-Forward Food D2C • Giải Thích Quy Trình Mượt • Review Khủng",
        "location": "Chicago, Hoa Kỳ",
        "desc": "Mô hình giao bữa ăn công nghệ với trang chủ giải thích cực kỳ thuyết phục cơ chế quét mã nấu ăn 1 chạm. Bố cục rõ ràng, điểm nhấn màu sắc tốt và khối review khách hàng giàu sức nặng."
    },
    {
        "name": "PizzaExpress UK — Đặt Pizza & Tiệc Tại Nhà Phong Cách Anh Quốc",
        "short_name": "PizzaExpress UK",
        "url": "https://www.pizzaexpress.com/",
        "domain": "pizzaexpress.com",
        "slug": "dda_pizzaexpress",
        "category": "Casual Pizza Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "British Modern Brand • Bố Cục Đa Nhiệm (Đặt Bàn/Giao Hàng) • Rõ Nét",
        "location": "Vương Quốc Anh",
        "desc": "Thương hiệu pizza lâu đời tại Anh với giao diện hiện đại, sắc nét. Cân bằng tốt giữa đặt giao hàng, đặt bàn và ưu đãi thành viên Club cùng hình ảnh món ăn chất lượng cao."
    },
    {
        "name": "MOD Pizza — Đặt Pizza Tùy Chỉnh Topping Không Giới Hạn",
        "short_name": "MOD Pizza",
        "url": "https://modpizza.com/",
        "domain": "modpizza.com",
        "slug": "dda_modpizza",
        "category": "Custom Pizza Ordering Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Bold Street-Style Brand • Năng Động • CTA Đặt Online Nổi Bật",
        "location": "Hoa Kỳ",
        "desc": "Chuỗi pizza tùy biến nổi tiếng tại Mỹ với phong cách đồ họa mạnh mẽ, cá tính. Trang chủ nhấn mạnh trải nghiệm tự chọn topping và nút Order Now kích thích bấm ngay lập tức."
    },
    {
        "name": "Purple Carrot — Đặt Bữa Ăn Thuần Chay & Plant-Based Giao Tận Nhà",
        "short_name": "Purple Carrot",
        "url": "https://www.purplecarrot.com/",
        "domain": "purplecarrot.com",
        "slug": "dda_purplecarrot",
        "category": "Plant-Based Meal Delivery Global",
        "category_vn": "Chuẩn UI/UX Đặt Đồ Ăn — Quốc Tế",
        "tag": "global-benchmark",
        "vibe": "Playful Purple Brand • Bố Cục Sạch Thoáng • Menu Tuần Hấp Dẫn",
        "location": "Hoa Kỳ",
        "desc": "Dịch vụ giao bữa ăn thuần chay hàng đầu Mỹ. Sử dụng tông tím nhận diện độc đáo, khoảng trắng thoáng, trình bày rõ cả 2 lựa chọn bữa ăn nấu sẵn và hộp nguyên liệu."
    }
]

print(f"=== CHỤP & KIỂM ĐỊNH POOL {len(pool)} WEBSITE ĐẶT ĐỒ ĂN ===")
passed_list = []
results = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for idx, site in enumerate(pool, 1):
        site["industry"] = "dat-do-an"
        site["industry_name"] = "Website Đặt Đồ Ăn"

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
                document.querySelectorAll('button, a').forEach(el => {
                    const txt = (el.innerText || '').trim().toLowerCase();
                    if (['accept all', 'accept all cookies', 'accept cookies', 'agree', 'got it', 'chấp nhận', 'chấp nhận tất cả', 'đồng ý', 'đóng', 'bỏ qua'].includes(txt)) {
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
