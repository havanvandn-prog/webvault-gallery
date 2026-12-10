# -*- coding: utf-8 -*-
import json, os, sys, re, subprocess

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
pool_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thiet_bi_giao_duc_pool_audit.json")
meta_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thiet_bi_giao_duc_metadata.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
anh_dir = os.path.join(BASE_DIR, "Anh_Chup_Website")
webp_dir = os.path.join(BASE_DIR, "Kho_Anh_Webp")

SELECTED_SLUGS = [
    # Nhóm 1 (VN): Phòng Học Thông Minh & Màn Hình Tương Tác (7)
    "tbgd_saomaiedu",
    "tbgd_maxhub",
    "tbgd_kamnex",
    "tbgd_starview",
    "tbgd_dainamcorp",
    "tbgd_vnsup",
    "tbgd_thietbituongtac",
    # Nhóm 2 (VN): Thiết Bị STEM, Robotics & Phòng Thí Nghiệm (4)
    "tbgd_ohstem",
    "tbgd_robohub",
    "tbgd_huongson",
    "tbgd_robotsteam",
    # Nhóm 3 (VN): Thiết Bị Trường Học, Bảng Viết & Nội Thất Học Đường (5)
    "tbgd_songviet",
    "tbgd_tanhacorp",
    "tbgd_thegioibang",
    "tbgd_bangtutot",
    "tbgd_nicelife",
    # Nhóm 4 (VN): Bàn Học Thông Minh Chống Gù & Thiết Bị Mầm Non (4)
    "tbgd_dergo",
    "tbgd_ikkids",
    "tbgd_dochoivananh",
    "tbgd_hoamai",
    # Nhóm 5 (Quốc tế): Chuẩn UI/UX Hiện Đại & CRO Global (10)
    "tbgd_smarttech",
    "tbgd_lego_edu",
    "tbgd_makeblock",
    "tbgd_sphero",
    "tbgd_pitsco",
    "tbgd_pasco",
    "tbgd_vernier",
    "tbgd_smithsystem",
    "tbgd_guidecraft",
    "tbgd_meteor",
]

with open(pool_path, "r", encoding="utf-8") as f:
    pool_data = json.load(f)

by_slug = {x["slug"]: x for x in pool_data if x.get("status") == "SUCCESS"}

curated = []
for idx, slug in enumerate(SELECTED_SLUGS, 1):
    assert slug in by_slug, f"Missing slug in pool: {slug}"
    item = dict(by_slug[slug])
    item["id"] = f"tbgd{idx:02d}"
    curated.append(item)

assert len(curated) == 30, f"Expected 30 curated items, got {len(curated)}"

# Dọn sạch ảnh của các mẫu không được chọn
unused_slugs = set(by_slug.keys()) - set(SELECTED_SLUGS)
removed_files = 0
for uslug in unused_slugs:
    for fp in [
        os.path.join(anh_dir, f"{uslug}.png"),
        os.path.join(webp_dir, f"{uslug}_full.webp"),
        os.path.join(webp_dir, f"{uslug}_thumb.webp"),
        os.path.join(webp_dir, f"{uslug}_fb.png"),
    ]:
        if os.path.exists(fp):
            os.remove(fp)
            removed_files += 1
print(f"[+] Cleaned {removed_files} unused capture files from {len(unused_slugs)} rejected candidates.")

with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(curated, f, ensure_ascii=False, indent=2)

with open(staging_json_path, "r", encoding="utf-8") as f:
    existing = json.load(f)

existing_filtered = [item for item in existing if item.get("industry") != "thiet-bi-giao-duc"]
merged = curated + existing_filtered

with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"[+] Merged 30 Thiet Bi Giao Duc samples into staging_all_candidates.json (Total: {len(merged)})")

with open(build_script_path, "r", encoding="utf-8") as f:
    text = f.read()

if 'data-industry="thiet-bi-giao-duc"' not in text:
    # Remove active class from whichever tab currently has it
    text = re.sub(r'<button class="staging-tab-btn active"', '<button class="staging-tab-btn"', text)

    # Update sidebarTotalTopics count
    m_topics = re.search(r'<span id="sidebarTotalTopics">(\d+)</span>', text)
    if m_topics:
        new_topic_cnt = int(m_topics.group(1)) + 1
        text = text.replace(m_topics.group(0), f'<span id="sidebarTotalTopics">{new_topic_cnt}</span>', 1)

    # Insert new tab right after "all" button (note: template in build_multi_staging.py is a single-quoted Python string with \\n and \\')
    old_tabs = r'<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic(\'all\')">'
    idx_start = text.find(old_tabs)
    assert idx_start != -1, "old_tabs not found"
    idx_end = text.find("</button>", idx_start) + len("</button>")

    new_tabs = (
        r'<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic(\'all\')">\n'
        f'        <span>⚡</span> Tất Cả Nháp <span class="tab-badge" id="badgeAll">{len(merged)}</span>\\n'
        r'      </button>\n'
        r'      <button class="staging-tab-btn active" data-industry="thiet-bi-giao-duc" onclick="filterStagingTopic(\'thiet-bi-giao-duc\')">\n'
        f'        <span>🏫</span> Thiết Bị Giáo Dục <span class="tab-badge" id="badgeThietBiGiaoDuc">{len(curated)}</span>\\n'
        r'      </button>'
    )

    text = text[:idx_start] + new_tabs + text[idx_end:]

    # Update default currentTopic & indParam
    text = re.sub(r"let currentTopic = \\'[^\\]+\\';", r"let currentTopic = \'thiet-bi-giao-duc\';", text, count=1)
    text = re.sub(
        r"const indParam = params\.get\(\\'industry\\'\) \|\| params\.get\(\\'topic\\'\) \|\| \\'[^\\]+\\';",
        r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'thiet-bi-giao-duc\';",
        text,
        count=1
    )

    # Add topicMapName entry
    old_map = r"const topicMapName = {"
    new_map = (
        "const topicMapName = {\\n"
        r"      \'thiet-bi-giao-duc\': \'Thiết Bị Giáo Dục (Phòng Học Thông Minh, STEM Lab, Nội Thất Trường Học VN & Quốc Tế)\',"
    )
    assert old_map in text, "old_map not found"
    text = text.replace(old_map, new_map, 1)

    # Add badge counter JS
    old_badge = r"if (document.getElementById(\'badgeBanhMiQuocTe\'))"
    new_badge = (
        r"if (document.getElementById(\'badgeThietBiGiaoDuc\')) document.getElementById(\'badgeThietBiGiaoDuc\').textContent = CANDIDATES.filter(c => c.industry === \'thiet-bi-giao-duc\').length;\n    "
        + old_badge
    )
    if old_badge in text:
        text = text.replace(old_badge, new_badge, 1)

    with open(build_script_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("[+] Updated build_multi_staging.py with thiet-bi-giao-duc tab!")

res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print("[+] Build output:", res.stdout.strip())
if res.returncode != 0:
    print("[-] Build error:", res.stderr)
    sys.exit(1)
