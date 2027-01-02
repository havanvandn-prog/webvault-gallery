# -*- coding: utf-8 -*-
import os, sys, json, re, subprocess

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import verify_captured_image

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
AUDIT_PATH = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thong_tac_cong_30_capture_audit.json")
STAGING_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
BUILD_STAGING = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
WEBP_DIR = os.path.join(BASE_DIR, "Kho_Anh_Webp")
ANH_DIR = os.path.join(BASE_DIR, "Anh_Chup_Website")

INDUSTRY_CODE = "thong-tac-cong-hut-be-phot"
APPROVED_SLUGS = [
    "ttc_hutbephothoangcuong",
    "ttc_moitruongdothixanh",
    "ttc_huthamcaulelinh",
    "ttc_huthamcau247",
    "ttc_ctymoitruonghanoi",
]

SEARCH_TAGS_MAP = {
    "ttc_hutbephothoangcuong": "thông tắc cống, hút bể phốt, thông tắc bồn cầu, nạo vét hố ga, vệ sinh môi trường, hoàng cường, hút bể phốt hà nội, hút bể phốt bắc ninh, thông cống nghẹt",
    "ttc_moitruongdothixanh": "thông tắc cống, hút bể phốt, thông cống nghẹt, hút hầm cầu, thông tắc bồn cầu, môi trường đô thị xanh, vệ sinh môi trường, toàn quốc, xử lý mùi hôi",
    "ttc_huthamcaulelinh": "hút hầm cầu, thông cống nghẹt, thông bồn cầu, hút bể phốt, lê linh, sài gòn, tphcm, thông tắc cống, vệ sinh môi trường",
    "ttc_huthamcau247": "hút hầm cầu, thông cống nghẹt, thông tắc bồn cầu, hút bể phốt, đồng nai, biên hòa, miền nam, hút hầm cầu 247, vệ sinh môi trường",
    "ttc_ctymoitruonghanoi": "hút bể phốt, thông tắc cống, thông tắc bồn cầu, môi trường hà nội, hút bể phốt hà nội, nạo vét hố ga, xử lý mùi hôi, vệ sinh môi trường, thông cống nghẹt",
}

with open(AUDIT_PATH, "r", encoding="utf-8") as f:
    audit_data = json.load(f)

curated_map = {item["slug"]: item for item in audit_data["curated"]}

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

m = re.search(r'const WEBSITES_DATA = (\[.*?\]);', content, re.DOTALL)
assert m, "Không tìm thấy WEBSITES_DATA trong index.html!"
websites_data = json.loads(m.group(1))
websites_data = [w for w in websites_data if w.get("industry") != INDUSTRY_CODE]

existing_nums = [int(w["id"]) for w in websites_data if str(w.get("id", "")).isdigit()]
start_id = (max(existing_nums) + 1) if existing_nums else (len(websites_data) + 1)

matched_items = []
for slug in APPROVED_SLUGS:
    found = curated_map.get(slug)
    assert found, f"Không tìm thấy slug {slug} trong audit JSON!"
    full_path = os.path.join(WEBP_DIR, f"{slug}_full.webp")
    thumb_path = os.path.join(WEBP_DIR, f"{slug}_thumb.webp")
    fb_path = os.path.join(WEBP_DIR, f"{slug}_fb.png")

    valid, msg = verify_captured_image(full_path)
    assert valid, f"Ảnh không đạt QA cho {slug}: {msg}"

    matched_items.append({
        "id": f"{start_id:02d}",
        "name": found["name"],
        "short_name": found["short_name"],
        "url": found["url"],
        "domain": found["domain"],
        "industry": INDUSTRY_CODE,
        "tag": INDUSTRY_CODE,
        "vibe": found["vibe"],
        "vibe_name": found["vibe"],
        "location": found["location"],
        "desc": found["desc"],
        "search_tags": SEARCH_TAGS_MAP[slug],
        "thumb": f"Kho_Anh_Webp/{slug}_thumb.webp",
        "full": f"Kho_Anh_Webp/{slug}_full.webp",
        "fb": f"Kho_Anh_Webp/{slug}_fb.png",
        "thumb_kb": round(os.path.getsize(thumb_path) / 1024, 1),
        "full_kb": round(os.path.getsize(full_path) / 1024, 1),
        "fb_kb": round(os.path.getsize(fb_path) / 1024, 1),
    })
    start_id += 1
    print(f"[OK] Verified & prepared {slug} -> id={matched_items[-1]['id']} ({msg})")

updated_websites_data = websites_data + matched_items
total_count = len(updated_websites_data)
ind_count = len(matched_items)

# 1. Sidebar Tier 1
if f"setIndustry('{INDUSTRY_CODE}'" not in content:
    anchor = """        <li class="nav-item active" onclick="setIndustry('all', this)">
          <span>Tất Cả Danh Mục</span>
          <span class="nav-count" id="countAll">"""
    idx_end = content.find("</li>", content.find(anchor))
    assert idx_end != -1, "Không tìm thấy anchor countAll trong Sidebar!"
    insert_pos = idx_end + len("</li>")
    new_li = f"""
        <li class="nav-item" onclick="setIndustry('{INDUSTRY_CODE}', this)">
          <span>Thông Tắc Cống &amp; Hút Bể Phốt</span>
          <span class="nav-count">{ind_count}</span>
        </li>"""
    content = content[:insert_pos] + new_li + content[insert_pos:]
else:
    content = re.sub(
        rf'<li class="nav-item" onclick="setIndustry\(\'{INDUSTRY_CODE}\', this\)">\s*<span>Thông Tắc Cống.*?</span>\s*<span class="nav-count">\d+</span>\s*</li>',
        f'<li class="nav-item" onclick="setIndustry(\'{INDUSTRY_CODE}\', this)">\n          <span>Thông Tắc Cống &amp; Hút Bể Phốt</span>\n          <span class="nav-count">{ind_count}</span>\n        </li>',
        content,
        count=1,
    )

# 2. Update countAll
content = re.sub(r'<span class="nav-count" id="countAll">\d+</span>', f'<span class="nav-count" id="countAll">{total_count}</span>', content, count=1)

# 3. Update industryMap
if f"'{INDUSTRY_CODE}':" not in content:
    old_map = "'xe-du-lich': 'Xe Du Lịch & Thuê Xe (Tự Lái, Limousine & Đưa Đón Sân Bay)',"
    new_map = (
        "'xe-du-lich': 'Xe Du Lịch & Thuê Xe (Tự Lái, Limousine & Đưa Đón Sân Bay)',\n"
        f"      '{INDUSTRY_CODE}': 'Thông Tắc Cống, Bồn Cầu & Hút Bể Phốt (Dịch Vụ Vệ Sinh Môi Trường)',"
    )
    assert old_map in content, "Không tìm thấy anchor trong industryMap!"
    content = content.replace(old_map, new_map, 1)

# 4. Update SHORT_INDUSTRY_LABELS
old_short = "'du-lich': 'Du lịch & Tour',"
new_short = (
    "'du-lich': 'Du lịch & Tour',\n"
    f"    '{INDUSTRY_CODE}': 'Thông tắc cống & Hút bể phốt',"
)
if f"    '{INDUSTRY_CODE}': 'Thông tắc cống & Hút bể phốt'," not in content:
    assert old_short in content, "Không tìm thấy anchor trong SHORT_INDUSTRY_LABELS!"
    content = content.replace(old_short, new_short, 1)

# 5. Add SMART_NICHE_GRAPH entry for sanitation-plumbing
if "'sanitation-plumbing':" not in content:
    niche_anchor = "    'construction': {"
    niche_block = f"""    'sanitation-plumbing': {{
      label: 'Thông tắc cống, Bồn cầu & Hút bể phốt',
      industries: ['{INDUSTRY_CODE}'],
      synonyms: [
        'thong tac cong', 'thong cong nghet', 'hut be phot', 'hut ham cau',
        'thong tac bon cau', 'thong bon cau', 'nao vet ho ga', 'xu ly mui hoi',
        've sinh moi truong', 'moi truong do thi', 'thong hut be phot',
        'drain cleaning', 'septic pumping', 'plumbing', 'hoang cuong', 'le linh'
      ],
      inferSignals: ['thong tac cong', 'thong cong', 'hut be phot', 'hut ham cau', 'bon cau', 'ho ga', 'moi truong do thi'],
      related: [
        {{ niche: 'construction', reason: 'Xây dựng & Hạ tầng kỹ thuật', weight: 0.78 }},
        {{ niche: 'logistics-shipping', reason: 'Vận tải & Điều phối đội xe chuyên dụng', weight: 0.72 }},
        {{ niche: 'agency-b2b', reason: 'Dịch vụ địa phương & Chuyển đổi Google Ads', weight: 0.70 }}
      ]
    }},
"""
    assert niche_anchor in content, "Không tìm thấy anchor construction trong SMART_NICHE_GRAPH!"
    content = content.replace(niche_anchor, niche_block + niche_anchor, 1)

# 6. Replace WEBSITES_DATA
formatted_json = json.dumps(updated_websites_data, ensure_ascii=False, indent=4)
new_var_declaration = f"const WEBSITES_DATA = {formatted_json};"
content, count = re.compile(r'const WEBSITES_DATA = \[.*?\];', re.DOTALL).subn(lambda m: new_var_declaration, content, count=1)
assert count == 1, "Không thể thay thế WEBSITES_DATA!"

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)
print(f"[+] Updated index.html: total={total_count}, {INDUSTRY_CODE}={ind_count}")

# 7. Clean staging_all_candidates.json
with open(STAGING_JSON, "r", encoding="utf-8") as f:
    staging_items = json.load(f)
staging_cleaned = [x for x in staging_items if x.get("industry") != INDUSTRY_CODE]
with open(STAGING_JSON, "w", encoding="utf-8") as f:
    json.dump(staging_cleaned, f, ensure_ascii=False, indent=2)
print(f"[+] Cleaned staging_all_candidates.json: remaining={len(staging_cleaned)}")

# 8. Clean build_multi_staging.py and rebuild web_nhap_staging.html
with open(BUILD_STAGING, "r", encoding="utf-8") as f:
    bs = f.read()

# Xóa tab button thong-tac-cong-hut-be-phot (có escaped \n trong Python string literal)
old_tab_block = (
    r'<button class="staging-tab-btn active" data-industry="thong-tac-cong-hut-be-phot" onclick="filterStagingTopic(\'thong-tac-cong-hut-be-phot\')">\n'
    r'        <span>🚰</span> Thông Tắc Cống & Hút Bể Phốt (Mới) <span class="tab-badge" id="badgeThongTacCong">30</span>\n'
    r'      </button>\n'
    r'      <button class="staging-tab-btn" data-industry="ban-cho-thue-bat-dong-san" onclick="filterStagingTopic(\'ban-cho-thue-bat-dong-san\')">\n'
    r'        <span>🏠</span> Bán & Cho Thuê BĐS <span class="tab-badge" id="badgeBanChoThueBds">30</span>\n'
    r'      </button>'
)
restored_bds_block = (
    r'<button class="staging-tab-btn active" data-industry="ban-cho-thue-bat-dong-san" onclick="filterStagingTopic(\'ban-cho-thue-bat-dong-san\')">\n'
    r'        <span>🏠</span> Bán & Cho Thuê BĐS (Mới) <span class="tab-badge" id="badgeBanChoThueBds">30</span>\n'
    r'      </button>'
)
if old_tab_block in bs:
    bs = bs.replace(old_tab_block, restored_bds_block, 1)

# Xóa mapping topicMapName & badgeThongTacCong
bs = bs.replace(
    r"\'thong-tac-cong-hut-be-phot\': \'Website Thông Tắc Cống, Bồn Cầu & Hút Bể Phốt (Top 30 — 20 Việt Nam & 10 Quốc Tế)\',\n      ",
    "",
    1,
)
bs = bs.replace(
    r"\n    if (document.getElementById(\'badgeThongTacCong\')) document.getElementById(\'badgeThongTacCong\').textContent = CANDIDATES.filter(c => c.industry === \'thong-tac-cong-hut-be-phot\').length;",
    "",
    1,
)

# Khôi phục currentTopic & fallback về ban-cho-thue-bat-dong-san
bs = bs.replace(r"let currentTopic = \'thong-tac-cong-hut-be-phot\';", r"let currentTopic = \'ban-cho-thue-bat-dong-san\';", 1)
bs = bs.replace(
    r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'thong-tac-cong-hut-be-phot\';",
    r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'ban-cho-thue-bat-dong-san\';",
    1,
)

# Cập nhật badgeAll và sidebarTotalTopics
bs = re.sub(r'(<span class="tab-badge" id="badgeAll">)\d+(</span>)', rf'\g<1>{len(staging_cleaned)}\g<2>', bs, count=1)
bs = re.sub(r'(<span id="sidebarTotalTopics">)\d+(</span>)', r'\g<1>34\g<2>', bs, count=1)

with open(BUILD_STAGING, "w", encoding="utf-8") as f:
    f.write(bs)

res = subprocess.run([sys.executable, BUILD_STAGING], capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
assert res.returncode == 0, f"build_multi_staging failed: {res.stderr}"

# 9. Delete unapproved ttc_* files
approved_set = set(APPROVED_SLUGS)
deleted_count = 0
for folder in [WEBP_DIR, ANH_DIR]:
    if not os.path.exists(folder):
        continue
    for fname in os.listdir(folder):
        if fname.startswith("ttc_"):
            slug_part = fname.split(".")[0]
            for suffix in ["_full", "_thumb", "_fb"]:
                if slug_part.endswith(suffix):
                    slug_part = slug_part[:-len(suffix)]
                    break
            if slug_part not in approved_set:
                os.remove(os.path.join(folder, fname))
                deleted_count += 1
print(f"[+] Deleted {deleted_count} unapproved ttc_* image files from Kho_Anh_Webp & Anh_Chup_Website")
