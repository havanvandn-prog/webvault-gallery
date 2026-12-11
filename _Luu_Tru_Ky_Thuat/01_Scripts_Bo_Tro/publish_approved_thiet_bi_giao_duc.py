# -*- coding: utf-8 -*-
import os, sys, json, re, subprocess

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
index_path = os.path.join(BASE_DIR, "index.html")
metadata_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thiet_bi_giao_duc_metadata.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
anh_dir = os.path.join(BASE_DIR, "Anh_Chup_Website")
webp_dir = os.path.join(BASE_DIR, "Kho_Anh_Webp")

APPROVED_DOMAINS = [
    "dainamcorp.net",
    "robohub.vn",
    "thegioibang.com",
    "smarttech.com",
    "makeblock.com",
    "pitsco.com",
]

with open(metadata_file, "r", encoding="utf-8") as f:
    all_metadata = json.load(f)

# 1. Đọc & cập nhật index.html
with open(index_path, "r", encoding="utf-8") as f:
    content = f.read()

m = re.search(r'const WEBSITES_DATA = (\[.*?\]);', content, re.DOTALL)
assert m, "Không tìm thấy WEBSITES_DATA trong index.html!"
websites_data = json.loads(m.group(1))

# Loại bỏ mục thiet-bi-giao-duc cũ nếu chạy lại
websites_data = [w for w in websites_data if w.get("industry") != "thiet-bi-giao-duc"]
start_id = len(websites_data) + 1

approved_slugs = set()
matched_items = []
for d in APPROVED_DOMAINS:
    found = next((item for item in all_metadata if d in item["url"] or d in item["domain"]), None)
    assert found, f"Không tìm thấy domain {d} trong metadata!"
    slug = found["slug"]
    approved_slugs.add(slug)

    thumb_path = os.path.join(webp_dir, f"{slug}_thumb.webp")
    full_path = os.path.join(webp_dir, f"{slug}_full.webp")
    fb_path = os.path.join(webp_dir, f"{slug}_fb.png")

    thumb_kb = round(os.path.getsize(thumb_path) / 1024, 1) if os.path.exists(thumb_path) else found.get("thumb_kb", 150.0)
    full_kb = round(os.path.getsize(full_path) / 1024, 1) if os.path.exists(full_path) else found.get("full_kb", 750.0)
    fb_kb = round(os.path.getsize(fb_path) / 1024, 1) if os.path.exists(fb_path) else found.get("fb_kb", 1200.0)

    matched_items.append({
        "id": f"{start_id:02d}",
        "name": found["name"],
        "short_name": found.get("short_name", found["name"]),
        "url": found["url"],
        "domain": found["domain"],
        "industry": "thiet-bi-giao-duc",
        "tag": found.get("tag", "thiet-bi-giao-duc"),
        "vibe": found.get("vibe", "Hiện Đại & Trực Quan"),
        "vibe_name": found.get("vibe_name", found.get("vibe", "Hiện Đại & Trực Quan")),
        "location": found["location"],
        "desc": found["desc"],
        "thumb": f"Kho_Anh_Webp/{slug}_thumb.webp",
        "full": f"Kho_Anh_Webp/{slug}_full.webp",
        "fb": f"Kho_Anh_Webp/{slug}_fb.png",
        "thumb_kb": thumb_kb,
        "full_kb": full_kb,
        "fb_kb": fb_kb,
    })
    start_id += 1

updated_websites_data = websites_data + matched_items
total_count = len(updated_websites_data)
approved_count = len(matched_items)
print(f"[+] Đã chuẩn bị {approved_count} mẫu Thiết Bị Giáo Dục. Tổng WebVault: {total_count} mẫu.")

# Thay WEBSITES_DATA
new_json_str = json.dumps(updated_websites_data, ensure_ascii=False, indent=2)
content = content[:m.start(1)] + new_json_str + content[m.end(1):]

# Cập nhật countAll
content = re.sub(r'<span class="nav-count" id="countAll">\d+</span>', f'<span class="nav-count" id="countAll">{total_count}</span>', content, count=1)

# Thêm vào Sidebar Tier 1 ngay sau countAll
sidebar_anchor = f"""        <li class="nav-item active" onclick="setIndustry('all', this)">
          <span>Tất Cả Danh Mục</span>
          <span class="nav-count" id="countAll">{total_count}</span>
        </li>"""
sidebar_new = f"""{sidebar_anchor}
        <li class="nav-item" onclick="setIndustry('thiet-bi-giao-duc', this)">
          <span>Thiết Bị Giáo Dục</span>
          <span class="nav-count">{approved_count}</span>
        </li>"""

if "setIndustry('thiet-bi-giao-duc'" not in content:
    assert sidebar_anchor in content, "Không tìm thấy sidebar_anchor trong index.html!"
    content = content.replace(sidebar_anchor, sidebar_new, 1)
    print("[+] Đã thêm mục 'Thiết Bị Giáo Dục' vào Sidebar Tier 1.")
else:
    content = re.sub(
        r'<li class="nav-item" onclick="setIndustry\(\'thiet-bi-giao-duc\', this\)">\s*<span>Thiết Bị Giáo Dục</span>\s*<span class="nav-count">\d+</span>\s*</li>',
        f'<li class="nav-item" onclick="setIndustry(\'thiet-bi-giao-duc\', this)">\n          <span>Thiết Bị Giáo Dục</span>\n          <span class="nav-count">{approved_count}</span>\n        </li>',
        content,
        count=1
    )

# Cập nhật industryMap
if "'thiet-bi-giao-duc'" not in content:
    map_anchor = "'gaming-gear-ban-phim-chuot': 'Thiết Bị Điện Tử — Bàn Phím, Chuột & Gaming Gear (Shop VN & Thương Hiệu Quốc Tế)'"
    assert map_anchor in content, "Không tìm thấy map_anchor trong index.html!"
    map_new = map_anchor + ",\n      'thiet-bi-giao-duc': 'Thiết Bị Giáo Dục (Phòng Học Thông Minh, STEM Lab & Nội Thất Trường Học)'"
    content = content.replace(map_anchor, map_new, 1)
    print("[+] Đã thêm 'thiet-bi-giao-duc' vào industryMap.")

with open(index_path, "w", encoding="utf-8") as f:
    f.write(content)
print("[+] Đã ghi cập nhật index.html!")

# 2. Xóa ảnh của 24 mẫu không được duyệt
removed_imgs = 0
for item in all_metadata:
    slug = item["slug"]
    if slug not in approved_slugs:
        for fp in [
            os.path.join(anh_dir, f"{slug}.png"),
            os.path.join(webp_dir, f"{slug}_full.webp"),
            os.path.join(webp_dir, f"{slug}_thumb.webp"),
            os.path.join(webp_dir, f"{slug}_fb.png"),
        ]:
            if os.path.exists(fp):
                os.remove(fp)
                removed_imgs += 1
print(f"[+] Đã xóa {removed_imgs} file ảnh của {len(all_metadata) - len(approved_slugs)} mẫu không được duyệt.")

# 3. Dọn sạch thiet-bi-giao-duc khỏi Trạm Kiểm Duyệt Nháp
with open(staging_json_path, "r", encoding="utf-8") as f:
    staging_all = json.load(f)

staging_cleaned = [x for x in staging_all if x.get("industry") != "thiet-bi-giao-duc"]
with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(staging_cleaned, f, ensure_ascii=False, indent=2)
print(f"[+] Đã xóa thiet-bi-giao-duc khỏi staging_all_candidates.json (Còn {len(staging_cleaned)} mẫu).")

with open(build_script_path, "r", encoding="utf-8") as f:
    btext = f.read()

# Gỡ tab thiet-bi-giao-duc
tab_pattern = re.compile(
    r'      <button class="staging-tab-btn[^"]*" data-industry="thiet-bi-giao-duc"[^>]*>.*?</button>\\n',
    re.DOTALL
)
if tab_pattern.search(btext):
    btext = tab_pattern.sub("", btext, count=1)

# Cập nhật badgeAll
btext = re.sub(r'<span class="tab-badge" id="badgeAll">\d+</span>', f'<span class="tab-badge" id="badgeAll">{len(staging_cleaned)}</span>', btext, count=1)

# Giảm sidebarTotalTopics nếu vừa gỡ tab
m_topics = re.search(r'<span id="sidebarTotalTopics">(\d+)</span>', btext)
if m_topics and int(m_topics.group(1)) > 31:
    btext = btext.replace(m_topics.group(0), f'<span id="sidebarTotalTopics">{int(m_topics.group(1)) - 1}</span>', 1)

# Trả active tab và default topic về bat-dong-san-du-an
btext = btext.replace(
    'data-industry="bat-dong-san-du-an"',
    'data-industry="bat-dong-san-du-an"',
    1
)
btext = btext.replace(
    '<button class="staging-tab-btn" data-industry="bat-dong-san-du-an"',
    '<button class="staging-tab-btn active" data-industry="bat-dong-san-du-an"',
    1
)
btext = btext.replace(r"let currentTopic = \'thiet-bi-giao-duc\';", r"let currentTopic = \'bat-dong-san-du-an\';", 1)
btext = btext.replace(
    r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'thiet-bi-giao-duc\';",
    r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'bat-dong-san-du-an\';",
    1
)
btext = re.sub(
    r"      \\'thiet-bi-giao-duc\\': \\'[^\\']+\\',\\n",
    "",
    btext,
    count=1
)
btext = btext.replace(
    r"if (document.getElementById(\'badgeThietBiGiaoDuc\')) document.getElementById(\'badgeThietBiGiaoDuc\').textContent = CANDIDATES.filter(c => c.industry === \'thiet-bi-giao-duc\').length;\n    ",
    "",
    1
)

with open(build_script_path, "w", encoding="utf-8") as f:
    f.write(btext)

res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print("[+] Rebuild staging:", res.stdout.strip())
if res.returncode != 0:
    print("[-] Rebuild error:", res.stderr)
    sys.exit(1)
