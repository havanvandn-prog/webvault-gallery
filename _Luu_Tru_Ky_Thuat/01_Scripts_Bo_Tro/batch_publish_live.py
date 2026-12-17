# -*- coding: utf-8 -*-
"""Batch publish live landing pages to Portfolio (position=bottom) and WebVault."""
import asyncio
import json
import os
import re
import shutil
import sys
import traceback

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\dang-len-portfolio\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

import publish_to_portfolio as ptp
import publish_to_webvault as ptw

PROJECTS = [
    # (slug, url, title, industry, badge)
    ("lac-hong-vien", "https://landing.havanvan.id.vn/lac-hong-vien", "Công Viên Tâm Linh Lạc Hồng Viên — Bất Động Sản Nghĩa Trang", "finance", "Landing Page BĐS"),
    ("ilive-vtvcab", "https://Ilive.vtvcab.online", "DeepCore AI Livestream — Giải Pháp Livestream Bán Hàng KOL/KOC", "ai_media", "Landing Page AI"),
    ("carefreego-jp", "https://www.carefreegojp.com/", "CarefreeGo — Tour Du Lịch Nhật Bản Thiết Kế Riêng", "business", "Landing Page Du Lịch"),
    ("livestream-happyglobal", "https://livestream.happyglobal.click/", "Happy Global — Giải Pháp AI Livestream Bán Hàng", "ai_media", "Landing Page AI"),
    ("niko-garden", "https://www.nikogarden.vn/", "NIKO Garden Linh Đàm — Nhà Phố Liền Kề Cao Cấp", "finance", "Landing Page BĐS"),
    ("niko-tower", "https://www.nikotower.vn/", "NIKO Tower Linh Đàm — Căn Hộ Cao Cấp Tây Nam Linh Đàm", "finance", "Landing Page BĐS"),
    ("palm-xay-nha-da-nang", "https://landing.havanvan.id.vn/palm", "Palm Architecture — Xây Nhà Trọn Gói Đà Nẵng", "finance", "Landing Page Xây Dựng"),
    ("fec-explorer", "https://explorer.fec.edu.vn", "FEC Explorer — Trại Hè Quốc Tế & Du Học Ngắn Hạn", "education", "Landing Page Giáo Dục"),
    ("amor-spa-da-nang", "https://amorspadanang.com/", "Amor Spa Đà Nẵng — Dịch Vụ Spa & Massage Cao Cấp", "health", "Landing Page Làm Đẹp"),
    ("phan-than-so-youtube", "https://landing.havanvan.id.vn/phan-than-so", "Xây Kênh YouTube Chuyển Đổi Bằng Phân Thân Số AI", "ai_media", "Landing Page AI"),
    ("sale-master-pfn", "https://salemaster.pfn.vn/", "Sale Master PFN — Khóa Học Kỹ Năng Bán Hàng", "education", "Landing Page Đào Tạo"),
    ("thao-eyelash-danang", "https://eyelashdanang.com/", "Thảo Eyelash Đà Nẵng — Dịch Vụ Nối Mi Cao Cấp", "health", "Landing Page Làm Đẹp"),
    ("3m-pro-shop", "https://3mproshops.vn/", "3M Pro Shop — Phim Cách Nhiệt Ô Tô Chính Hãng", "business", "Landing Page Ô Tô"),
    ("global-gate-demo", "https://landing.havanvan.id.vn/globalgatedemo", "Vinhomes Global Gate Hạ Long — Dự Án BĐS Cao Cấp", "finance", "Landing Page BĐS"),
    ("x2-doanh-so-nha-thuoc", "https://khoahoc.dotphadoanhsonhathuoc.com/", "Khóa Học X2 Doanh Số Nhà Thuốc — Đào Tạo Dược Sĩ", "education", "Landing Page Đào Tạo"),
    ("ghe-tua-oto-bkt", "https://landing.havanvan.id.vn/ghe-tua-oto-2", "Gối Tựa Lưng Ô Tô BKT — Phụ Kiện Chăm Sóc Sức Khỏe", "business", "Landing Page Bán Hàng"),
    ("vinhomes-ha-long-info", "https://www.vinhomeshalong.info/", "Vinhomes Hạ Long Xanh — Siêu Đô Thị Biển Bảng Giá Đợt 1", "finance", "Landing Page BĐS"),
    ("sunam-nail-spa", "https://www.sunamdanang.com/", "Sunam Nail & Spa Đà Nẵng — Chăm Sóc Móng & Thư Giãn", "health", "Landing Page Làm Đẹp"),
    ("blanca-city-vung-tau", "https://landing.havanvan.id.vn/cloneclanca", "Blanca City Vũng Tàu — Dự Án Bất Động Sản Nghỉ Dưỡng", "finance", "Landing Page BĐS"),
    ("vinhomes-pearl-bay", "https://landing.havanvan.id.vn/democlone", "Vinhomes Pearl Bay — Dự Án Bất Động Sản Cao Cấp", "finance", "Landing Page BĐS"),
    ("ikes-ielts-cap-toc", "https://landing.havanvan.id.vn/demokesielts", "IKES — Lộ Trình Học IELTS Cấp Tốc", "education", "Landing Page Giáo Dục"),
    ("ipos-quan-ly-fnb", "https://landing.havanvan.id.vn/van-ipos-2", "iPOS.vn — Phần Mềm Quản Lý F&B SaaS", "digital_product", "Landing Page SaaS"),
    ("ban-hang-dot-pha-mmt", "https://landing.havanvan.id.vn/ban-hang-dot-pha", "8 Bước Chốt Sale Đột Phá M.M.T — Khóa Học Bán Hàng", "education", "Landing Page Đào Tạo"),
    ("happy-global-tiktok-ads", "https://landing.havanvan.id.vn/happy-global", "Happy Global — Vận Hành TikTok Shop & Thuê TKQC", "digital_product", "Landing Page B2B"),
    ("ha-long-xanh-quang-ninh", "https://halongxanh.quangninh.vn", "Vinhomes Hạ Long Xanh — Bảng Giá & Ưu Đãi Booking", "finance", "Landing Page BĐS"),
    ("greatest-fitness", "https://www.wearegreatest.com/", "Greatest Fitness Culture — Huấn Luyện Thể Hình", "health", "Landing Page Sức Khỏe"),
    ("ego-pure-thai-doc", "https://landing.havanvan.id.vn/ege-pure", "Ego Pure — Viên Thải Độc Ruột Tự Nhiên", "health", "Landing Page Sức Khỏe"),
    ("poppers-tay-ninh", "https://www.poppertayninh.vn/", "Poppers Tây Ninh — Sản Phẩm Hỗ Trợ Sinh Lý", "health", "Landing Page Bán Hàng"),
    ("dreamlands-bds", "https://dreamlands.com.vn", "Dreamlands — Dự Án BĐS DreamGardenCity", "finance", "Landing Page BĐS"),
    ("personal-content-ai", "https://landing.havanvan.id.vn/personal-ver2", "Social Persona AI — Dịch Vụ Content Xây Dựng THCN", "ai_media", "Landing Page AI"),
    ("mt-eastmark-city-1", "https://landing.havanvan.id.vn/mt1", "MT EastMark City — Remarketing Căn Hộ Quận 9", "finance", "Landing Page BĐS"),
    ("mt-eastmark-city-2", "https://landing.havanvan.id.vn/mt2", "MT EastMark City — Căn Hộ Từ 5X Triệu/m2", "finance", "Landing Page BĐS"),
    ("nuoc-hoa-yzs", "https://landing.havanvan.id.vn/nuoc-hoa-yzs", "YZS Solid Perfume — Nước Hoa Khô Cao Cấp", "business", "Landing Page Bán Hàng"),
    ("mt-eastmark-ver2", "https://landing.havanvan.id.vn/mteastmark-ver2", "MT EastMark Quận 9 — Căn Hộ Resort Từ 1,6 Tỷ", "finance", "Landing Page BĐS"),
    ("nang-luong-so-gia-trang", "https://landing.havanvan.id.vn/nang-luong-so-2", "Gia Trang — Khóa Học Giải Mã Năng Lượng Số", "education", "Landing Page Đào Tạo"),
    ("tra-co-may-thao-duoc", "https://landing.havanvan.id.vn/demo-tra-thao-duoc", "Trà Cỏ Mây — Thảo Dược Cải Thiện Sinh Lý", "health", "Landing Page Sức Khỏe"),
    ("kien-truc-su-cap-2-seiyo", "https://landing.havanvan.id.vn/kien-truc-su-cap-2", "Seiyo — Khóa Học Kiến Trúc Sư Cấp 2 Tại Nhật", "education", "Landing Page Giáo Dục"),
    ("sun-feliza-suites", "https://landing.havanvan.id.vn/sunfeliza", "Sun Feliza Suites Cầu Giấy — Căn Hộ Hạng Sang 6 Sao", "finance", "Landing Page BĐS"),
    ("chay-no-nang-cao", "https://landing.havanvan.id.vn/chay-no-nang-cao", "Khóa Học Tài Chính Chạy Nợ Nâng Cao", "finance", "Landing Page Tài Chính"),
    ("the-fullton-ocean-park-3", "https://landing.havanvan.id.vn/the-fullton", "The Fullton Vinhomes Ocean Park 3 — Biệt Thự Compound", "finance", "Landing Page BĐS"),
    ("kjmaloe-canxi-huu-co", "https://landing.havanvan.id.vn/kjmaloe", "KJM Aloe — Thanh Canxi Ván Sữa Hữu Cơ Hàn Quốc", "health", "Landing Page Sức Khỏe"),
    ("hafood-trung-thu-2025", "https://landing.havanvan.id.vn/haduy-trung-thu-2025", "HAFOOD — Bánh Trung Thu Doanh Nghiệp Cao Cấp", "business", "Landing Page Bán Hàng"),
    ("viet-minh-global", "https://landing.havanvan.id.vn/viet-minh-global", "Việt Minh Global — Trang Giới Thiệu Doanh Nghiệp", "digital_product", "Landing Page B2B"),
    ("vstep-anh-ngu-chau-au", "https://landing.havanvan.id.vn/vstep", "VSTEP Anh Ngữ Châu Âu — Luyện Thi Chứng Chỉ Tiếng Anh", "education", "Landing Page Giáo Dục"),
    ("khoa-hoc-ai-duong-thanh-son", "https://landing.havanvan.id.vn/khoa-hoc-ai-duong-thanh-son", "Khóa Học Ứng Dụng AI X10 Hiệu Suất Doanh Nghiệp", "ai_media", "Landing Page AI"),
    ("tieu-dung-xanh-kinh-doanh", "https://landing.havanvan.id.vn/demo-khoa-hoc-tieu-dung-xanh", "Khóa Học Kinh Doanh Mô Hình Tiêu Dùng Xanh", "business", "Landing Page Đào Tạo"),
    ("lumiere-prime-hills", "https://landing.havanvan.id.vn/demo-lumiere-prime-hills", "Lumière Prime Hills — Dự Án BĐS Cao Cấp", "finance", "Landing Page BĐS"),
    ("gia-trang-gatsign", "https://landing.havanvan.id.vn/gia-trang-gatsign", "Gia Trang Gatsign — Tư Vấn Biển Số Xe Phong Thủy", "business", "Landing Page Dịch Vụ"),
    ("camera-vpack", "https://landing.havanvan.id.vn/vpack", "V-Pack — Giải Pháp Camera Theo Dõi Đóng Hàng", "digital_product", "Landing Page B2B"),
    ("hdi-english", "https://landing.havanvan.id.vn/hdi-demo", "HDI English — Trung Tâm Anh Ngữ Thông Minh", "education", "Landing Page Giáo Dục"),
    ("kinh-doanh-1000x", "https://landing.havanvan.id.vn/kinh-doanh-1000x", "Khóa Học Xây Dựng Hệ Thống Kinh Doanh Triệu Đô", "business", "Landing Page Đào Tạo"),
    ("kieu-by-kita", "https://landing.havanvan.id.vn/ki-ta", "Kiều by Kita — Dự Án Căn Hộ Cao Cấp", "finance", "Landing Page BĐS"),
    ("tieng-anh-dau-xanh", "https://www.havanvan.id.vn/tieng-anh-dau-xanh", "Tiếng Anh Đậu Xanh — Khóa Học Cho Học Sinh Sinh Viên", "education", "Landing Page Giáo Dục"),
    ("byealco-giai-bia-ruou", "https://landing.havanvan.id.vn/giai-bia-ruou-demo-final", "BYEALCO — Viên Uống Giải Bia Rượu Đột Phá", "health", "Landing Page Sức Khỏe"),
    ("quan-au-manlead", "https://landing.havanvan.id.vn/quan-ao-nam-cao-cap-2", "Manlead — Quần Âu Nam Cao Cấp", "business", "Landing Page Thời Trang"),
    ("nam-ninh-vansuthong", "https://namninh.vansuthongtravel.vn/", "Vạn Sự Thông Travel — Tour Du Lịch Nam Ninh 3N2Đ", "business", "Landing Page Du Lịch"),
    ("bo-dao-dyna-nhat", "https://www.bodaonhapkhau.com/", "Bộ Dao Làm Bếp Inox Dyna 6 Món Nhập Khẩu", "business", "Landing Page Bán Hàng"),
    ("gialoi-business-profile", "https://gialoi.com.vn/business-profile", "Gia Lợi — Hồ Sơ Năng Lực Doanh Nghiệp (Business Profile)", "digital_product", "Landing Page B2B"),
    ("vannie-hair-toc-gia", "https://landing.havanvan.id.vn/toc-gia", "Vannie Hair — Tóc Giả Cao Cấp Tự Nhiên", "health", "Landing Page Làm Đẹp"),
    ("sach-ghi-nho-smer", "https://landing.havanvan.id.vn/demo-sach-ghi-nho", "Sách Phương Pháp Ghi Nhớ Đỉnh Cao SMER", "education", "Landing Page Giáo Dục"),
    ("coach-tiktok-ads", "https://www.tiktokagency.vn/coach-tiktok-ads", "Phan Đức Nho — Khóa Học Coach TikTok Ads", "ai_media", "Landing Page Đào Tạo"),
    ("mermar-course", "https://www.mermarcourse.com/", "MERMAR Cùng Ngẫm — Khóa Học Phát Triển Bản Thân", "education", "Landing Page Giáo Dục"),
    ("ecomobi-idollive", "https://vn.passio.eco/idollive", "Ecomobi IdolLive — Gia Nhập Làng Sao TikTok", "ai_media", "Landing Page Truyền Thông"),
    ("new-gate-dental", "https://newgatedental.com", "New Gate Dental — Nha Khoa Thẩm Mỹ Cao Cấp", "health", "Landing Page Nha Khoa"),
]

def run_batch():
    with open(ptp.BAN1_PATH, "r", encoding="utf-8") as f:
        b1 = f.read()
    with open(ptp.BAN2_PATH, "r", encoding="utf-8") as f:
        b2 = f.read()

    pf_added = []
    pf_skipped = []
    pf_failed = []
    wv_added = []
    wv_skipped = []
    wv_failed = []

    for idx, (slug, url, title, industry, badge) in enumerate(PROJECTS, start=1):
        print(f"\n=== [{idx}/{len(PROJECTS)}] {slug} ({url}) ===")
        norm = ptp.normalize_url(url)
        domain = ptp.display_domain(url)

        # 1. Portfolio (position = bottom)
        dup_b1 = norm in b1.lower() or domain.lower() in b1.lower()
        dup_b2 = norm in b2.lower() or domain.lower() in b2.lower()
        if dup_b1 or dup_b2:
            print(f"  [PF SKIP] Đã có trên Portfolio")
            pf_skipped.append(slug)
        else:
            try:
                img_path, data_uri = ptp.prepare_image_data_uri("landing", slug, url, None)
                card1 = ptp.build_card_b1(b1, "landing", slug, url, domain, title, industry, badge, data_uri)
                b1 = ptp.insert_into_grid(b1, "landing-cards-grid", card1, "bottom", is_ban1=True)
                b1, tot_b1, cnt_b1 = ptp.sync_counters(b1, "landing", is_ban1=True)

                card2 = ptp.build_card_b2(b2, "landing", slug, url, domain, title, industry, badge, data_uri)
                b2 = ptp.insert_into_grid(b2, "landing-cards-grid", card2, "bottom", is_ban1=False)
                b2, tot_b2, cnt_b2 = ptp.sync_counters(b2, "landing", is_ban1=False)

                ptp.update_master_context("landing", title, url, tot_b1, tot_b2)
                pf_added.append((slug, url, title, industry, cnt_b1[industry], cnt_b2[industry]))
                print(f"  [PF OK] Chèn vị trí bottom thành công (Ban1={tot_b1}, Ban2={tot_b2})")
            except Exception as e:
                print(f"  [PF ERR] {e}")
                pf_failed.append((slug, url, str(e)))

        # 2. WebVault (normal behavior -> du-an-thuc-te)
        wv_dup, _ = ptw.check_duplicate_in_webvault(url)
        if wv_dup:
            print(f"  [WV SKIP] Đã có trên WebVault")
            wv_skipped.append(slug)
        else:
            try:
                wv_res = ptw.publish_to_webvault(
                    proj_type="landing",
                    slug=slug,
                    url=url,
                    title=title,
                    badge=badge,
                    wv_industry="du-an-thuc-te",
                    portfolio_industry=industry,
                    force=False,
                    push=False,
                )
                wv_added.append((slug, wv_res["id"], wv_res["total"]))
                print(f"  [WV OK] ID={wv_res['id']} | Total={wv_res['total']}")
            except Exception as e:
                print(f"  [WV ERR] {e}")
                wv_failed.append((slug, url, str(e)))

    # Write updated Portfolio HTML files once
    if pf_added:
        with open(ptp.BAN1_PATH, "w", encoding="utf-8") as f:
            f.write(b1)
        with open(ptp.BAN2_PATH, "w", encoding="utf-8") as f:
            f.write(b2)
        shutil.copy2(ptp.BAN1_PATH, os.path.join(ptp.DEPLOY_DIR, "index.html"))
        shutil.copy2(ptp.BAN2_PATH, os.path.join(ptp.DEPLOY_DIR, "v2", "index.html"))
        shutil.copy2(ptp.BAN2_PATH, os.path.join(ptp.DEPLOY_DIR, "storytelling.html"))
        print(f"\n[SAVED PORTFOLIO] Đã lưu {len(pf_added)} dự án mới và đồng bộ deploy_casestudies.")

        last = pf_added[-1]
        asyncio.run(ptp.verify_both_playwright("landing", last[0], last[2], last[3], last[4], last[5]))

    summary = {
        "pf_added": len(pf_added),
        "pf_skipped": len(pf_skipped),
        "pf_failed": pf_failed,
        "wv_added": len(wv_added),
        "wv_skipped": len(wv_skipped),
        "wv_failed": wv_failed,
    }
    out_json = r"d:\AI Agent\Website\Tìm mẫu website\_Luu_Tru_Ky_Thuat\03_Du_Lieu_Tam_Va_Test\batch_publish_summary.json"
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n=== TỔNG KẾT BATCH ===")
    print(f"Portfolio: +{len(pf_added)} | Bỏ qua (trùng): {len(pf_skipped)} | Lỗi: {len(pf_failed)}")
    print(f"WebVault : +{len(wv_added)} | Bỏ qua (trùng): {len(wv_skipped)} | Lỗi: {len(wv_failed)}")

if __name__ == "__main__":
    run_batch()
