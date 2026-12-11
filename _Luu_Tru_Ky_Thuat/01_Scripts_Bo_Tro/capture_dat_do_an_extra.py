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

with open(metadata_file, "r", encoding="utf-8") as f:
    passed_list = json.load(f)

existing_slugs = {x["slug"] for x in passed_list}

extra_pool = [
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
        "name": "Savouré Bakery — Đặt Bánh Ngọt, Bánh Kem & Bánh Mì Giao Tận Nơi",
        "short_name": "Savouré Bakery",
        "url": "https://savourebakery.com/",
        "domain": "savourebakery.com",
        "slug": "dda_savoure",
        "category": "Bakery & Dessert Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Warm Bakery UI • Ảnh Bánh Bắt Mắt • Đặt Giao Nhanh",
        "location": "TP. Hồ Chí Minh",
        "desc": "Thương hiệu tiệm bánh ngọt nổi tiếng với website đặt bánh online gọn gàng, hình ảnh sản phẩm sắc nét, phân loại rõ bánh su kem, bánh sinh nhật và nút đặt hàng trực tiếp."
    },
    {
        "name": "Bếp Hoa — Đặt Đồ Ăn Ngon & Mâm Cỗ Tiệc Giao Tận Nơi",
        "short_name": "Bếp Hoa",
        "url": "https://bephoa.vn/",
        "domain": "bephoa.vn",
        "slug": "dda_bephoa",
        "category": "Home-Style Food & Feast Delivery VN",
        "category_vn": "Đặt Sushi, Hải Sản, Cơm & Bánh — Việt Nam",
        "tag": "vn-specialty",
        "vibe": "Vietnamese Culinary E-Com • Thực Đơn Phong Phú • Đặt Tiệc Gia Đình",
        "location": "Hà Nội",
        "desc": "Thương hiệu đồ ăn và mâm tiệc giao tận nơi được yêu thích tại Hà Nội. Giao diện bán lẻ ẩm thực trực quan, danh mục món ăn gia đình phong phú và giỏ hàng đặt món nhanh gọn."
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
    }
]

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for idx, site in enumerate(extra_pool, 1):
        if site["slug"] in existing_slugs:
            continue
        site["industry"] = "dat-do-an"
        site["industry_name"] = "Website Đặt Đồ Ăn"
        raw_png = os.path.join(output_dir, f"{site['slug']}.png")
        full_webp = os.path.join(kho_webp_dir, f"{site['slug']}_full.webp")
        site["image"] = f"Anh_Chup_Website/{site['slug']}.png"
        site["thumb"] = f"Kho_Anh_Webp/{site['slug']}_thumb.webp"
        site["full"] = f"Kho_Anh_Webp/{site['slug']}_full.webp"
        site["fb"] = f"Kho_Anh_Webp/{site['slug']}_fb.png"

        print(f"\n[Extra {idx}/{len(extra_pool)}] {site['short_name']} ({site['url']})...", flush=True)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            ignore_https_errors=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        setup_page_protection(page)
        try:
            try:
                page.goto(site["url"], timeout=45000, wait_until="load")
            except Exception:
                page.goto(site["url"], timeout=45000, wait_until="domcontentloaded")
            time.sleep(5.0)
            try:
                page.evaluate("""() => {
                    document.querySelectorAll('button[aria-label*="Close" i], .onetrust-close-btn-handler, #onetrust-accept-btn-handler, .btn-close-popup, .popup-close, .close-modal').forEach(btn => { try { btn.click(); } catch(e) {} });
                }""")
            except Exception:
                time.sleep(2.0)
            time.sleep(1.0)
            capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.4)
            thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, site["slug"], kho_webp_dir)
            valid, msg = verify_captured_image(full_webp)
            print(f"  [+] QA: {'PASS' if valid else 'FAIL'} - {msg}", flush=True)
            if valid:
                site["thumb_kb"] = thumb_kb
                site["full_kb"] = full_kb
                site["fb_kb"] = fb_kb
                site["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
                site["audit_msg"] = msg
                site["status"] = "SUCCESS"
                passed_list.append(site)
            else:
                for p_clean in [raw_png, full_webp, os.path.join(kho_webp_dir, f"{site['slug']}_thumb.webp"), os.path.join(kho_webp_dir, f"{site['slug']}_fb.png")]:
                    if os.path.exists(p_clean):
                        try: os.remove(p_clean)
                        except: pass
        except Exception as e:
            print(f"  [-] Err: {e}", flush=True)
        finally:
            context.close()
    browser.close()

with open(metadata_file, "w", encoding="utf-8") as f:
    json.dump(passed_list, f, ensure_ascii=False, indent=2)

print(f"\nTOTAL PASSED IN POOL: {len(passed_list)}", flush=True)
