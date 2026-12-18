# -*- coding: utf-8 -*-
import os, sys, json, re, subprocess

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from capture_engine import verify_captured_image

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
AUDIT_PATH = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "xe_du_lich_30_capture_audit.json")
STAGING_JSON = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
BUILD_STAGING = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
WEBP_DIR = os.path.join(BASE_DIR, "Kho_Anh_Webp")
ANH_DIR = os.path.join(BASE_DIR, "Anh_Chup_Website")

APPROVED_SLUGS = [
    "xdl_mioto",
    "xdl_limo24h",
    "xdl_ihometransfer",
    "xdl_sigo",
    "xdl_transfeero",
]

SEARCH_TAGS_MAP = {
    "xdl_mioto": "thuê xe tự lái, thuê xe du lịch, thuê xe có tài, đặt xe ô tô, mioto, thuê xe 4 chỗ, thuê xe 7 chỗ, car rental",
    "xdl_limo24h": "xe limousine, thuê xe limousine, xe hợp đồng, xe du lịch cao cấp, limo24h, thuê xe đi tỉnh, đặt xe vip",
    "xdl_ihometransfer": "xe đưa đón sân bay, thuê xe đà nẵng, thuê xe hội an, xe du lịch miền trung, xe riêng có tài xế, airport transfer",
    "xdl_sigo": "thuê xe tự lái, ứng dụng thuê xe, thuê xe ô tô du lịch, sigo, thuê xe 4 chỗ 7 chỗ, đặt xe theo ngày",
    "xdl_transfeero": "xe đưa đón sân bay quốc tế, thuê xe có tài xế riêng, xe sang chauffeur, đặt xe theo giờ, transfeero, airport transfer, private car",
}

with open(AUDIT_PATH, "r", encoding="utf-8") as f:
    audit_data = json.load(f)

curated_map = {item["slug"]: item for item in audit_data["curated"]}

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    content = f.read()

m = re.search(r'const WEBSITES_DATA = (\[.*?\]);', content, re.DOTALL)
assert m, "Không tìm thấy WEBSITES_DATA trong index.html!"
websites_data = json.loads(m.group(1))
websites_data = [w for w in websites_data if w.get("industry") != "xe-du-lich"]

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

    url = found["url"]
    if slug == "xdl_transfeero":
        url = "https://www.transfeero.com/en/"

    matched_items.append({
        "id": f"{start_id:02d}",
        "name": found["name"],
        "short_name": found["short_name"],
        "url": url,
        "domain": found["domain"],
        "industry": "xe-du-lich",
        "tag": "xe-du-lich",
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
if "setIndustry('xe-du-lich'" not in content:
    anchor = """        <li class="nav-item active" onclick="setIndustry('all', this)">
          <span>Tất Cả Danh Mục</span>
          <span class="nav-count" id="countAll">"""
    idx_end = content.find("</li>", content.find(anchor))
    assert idx_end != -1, "Không tìm thấy anchor countAll trong Sidebar!"
    insert_pos = idx_end + len("</li>")
    new_li = f"""
        <li class="nav-item" onclick="setIndustry('xe-du-lich', this)">
          <span>Xe Du Lịch &amp; Thuê Xe</span>
          <span class="nav-count">{ind_count}</span>
        </li>"""
    content = content[:insert_pos] + new_li + content[insert_pos:]
else:
    content = re.sub(
        r'<li class="nav-item" onclick="setIndustry\(\'xe-du-lich\', this\)">\s*<span>Xe Du Lịch.*?</span>\s*<span class="nav-count">\d+</span>\s*</li>',
        f'<li class="nav-item" onclick="setIndustry(\'xe-du-lich\', this)">\n          <span>Xe Du Lịch &amp; Thuê Xe</span>\n          <span class="nav-count">{ind_count}</span>\n        </li>',
        content,
        count=1,
    )

# 2. Update countAll
content = re.sub(r'<span class="nav-count" id="countAll">\d+</span>', f'<span class="nav-count" id="countAll">{total_count}</span>', content, count=1)

# 3. Update industryMap
if "'xe-du-lich':" not in content:
    old_map = "'du-lich': 'Du Lịch & Tour Tuyến',"
    new_map = "'du-lich': 'Du Lịch & Tour Tuyến',\n      'xe-du-lich': 'Xe Du Lịch & Thuê Xe (Tự Lái, Limousine & Đưa Đón Sân Bay)',"
    assert old_map in content, "Không tìm thấy anchor trong industryMap!"
    content = content.replace(old_map, new_map, 1)

# 4. Update SHORT_INDUSTRY_LABELS
if "'xe-du-lich':" not in content:
    old_short = "'du-lich': 'Du lịch & Tour',"
    new_short = "'du-lich': 'Du lịch & Tour',\n    'xe-du-lich': 'Xe du lịch & Thuê xe',"
    assert old_short in content, "Không tìm thấy anchor trong SHORT_INDUSTRY_LABELS!"
    content = content.replace(old_short, new_short, 1)

# 5. Add SMART_NICHE_GRAPH entry for tourist-transport
if "'tourist-transport':" not in content:
    niche_anchor = "    'hospitality': {"
    niche_block = """    'tourist-transport': {
      label: 'Xe du lịch, Thuê xe & Đưa đón sân bay',
      industries: ['xe-du-lich'],
      synonyms: [
        'xe du lich', 'thue xe', 'thue xe du lich', 'thue xe tu lai', 'thue xe co tai',
        'xe limousine', 'thue xe limousine', 'xe hop dong', 'dua don san bay', 'xe san bay',
        'airport transfer', 'private transfer', 'chauffeur', 'car rental', 'charter bus',
        'xe 4 cho', 'xe 7 cho', 'xe 16 cho', 'xe 29 cho', 'xe 45 cho',
        'mioto', 'sigo', 'limo24h', 'transfeero', 'ihometransfer'
      ],
      inferSignals: ['xe du lich', 'thue xe', 'tu lai', 'limousine', 'dua don san bay', 'mioto', 'sigo', 'limo24h', 'transfeero', 'ihometransfer'],
      related: [
        { niche: 'hospitality', reason: 'Du lịch, Khách sạn & Lữ hành', weight: 0.92 },
        { niche: 'auto-luxury', reason: 'Ô tô, Showroom & Trưng bày xe', weight: 0.86 },
        { niche: 'logistics-shipping', reason: 'Vận tải & Điều phối đội xe', weight: 0.78 }
      ]
    },
"""
    assert niche_anchor in content, "Không tìm thấy anchor hospitality trong SMART_NICHE_GRAPH!"
    content = content.replace(niche_anchor, niche_block + niche_anchor, 1)

# 6. Replace WEBSITES_DATA
formatted_json = json.dumps(updated_websites_data, ensure_ascii=False, indent=4)
new_var_declaration = f"const WEBSITES_DATA = {formatted_json};"
content, count = re.compile(r'const WEBSITES_DATA = \[.*?\];', re.DOTALL).subn(lambda m: new_var_declaration, content, count=1)
assert count == 1, "Không thể thay thế WEBSITES_DATA!"

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(content)
print(f"[+] Updated index.html: total={total_count}, xe-du-lich={ind_count}")

# 7. Clean staging_all_candidates.json
with open(STAGING_JSON, "r", encoding="utf-8") as f:
    staging_items = json.load(f)
staging_cleaned = [x for x in staging_items if x.get("industry") != "xe-du-lich"]
with open(STAGING_JSON, "w", encoding="utf-8") as f:
    json.dump(staging_cleaned, f, ensure_ascii=False, indent=2)
print(f"[+] Cleaned staging_all_candidates.json: remaining={len(staging_cleaned)}")

# 8. Clean build_multi_staging.py and rebuild web_nhap_staging.html
with open(BUILD_STAGING, "r", encoding="utf-8") as f:
    bs = f.read()

bs = re.sub(
    r'\\n\s*<button class="staging-tab-btn[^"]*" data-industry="xe-du-lich" onclick="filterStagingTopic\(\\\'xe-du-lich\\\'\)">.*?</button>',
    '',
    bs,
    flags=re.S,
)
bs = re.sub(r'(<span class="tab-badge" id="badgeAll">)\d+(</span>)', rf'\g<1>{len(staging_cleaned)}\g<2>', bs, count=1)
topic_btns = re.findall(r'data-industry="([^"]+)"', bs)
topic_count = len([t for t in topic_btns if t != 'all'])
bs = re.sub(r'(<span id="sidebarTotalTopics">)\d+(</span>)', rf'\g<1>{topic_count}\g<2>', bs, count=1)

# Restore active tab to phong-kham-thu-y
bs = bs.replace('class="staging-tab-btn active"', 'class="staging-tab-btn"')
bs = bs.replace(
    'class="staging-tab-btn" data-industry="phong-kham-thu-y"',
    'class="staging-tab-btn active" data-industry="phong-kham-thu-y"',
    1,
)
bs = bs.replace('<span>🐾</span> Phòng Khám Thú Y ', '<span>🐾</span> Phòng Khám Thú Y (Mới) ', 1) if '(Mới)' not in bs.split('phong-kham-thu-y')[1][:150] else bs
bs = re.sub(r"let currentTopic = \\'xe-du-lich\\';", lambda m: r"let currentTopic = \'phong-kham-thu-y\';", bs, count=1)
bs = re.sub(r"params\.get\(\\'topic\\'\) \|\| \\'xe-du-lich\\';", lambda m: r"params.get(\'topic\') || \'phong-kham-thu-y\';", bs, count=1)

with open(BUILD_STAGING, "w", encoding="utf-8") as f:
    f.write(bs)

res = subprocess.run([sys.executable, BUILD_STAGING], capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
assert res.returncode == 0, f"build_multi_staging failed: {res.stderr}"

# 9. Delete unapproved xdl_* files
approved_set = set(APPROVED_SLUGS)
deleted_count = 0
for folder in [WEBP_DIR, ANH_DIR]:
    if not os.path.exists(folder):
        continue
    for fname in os.listdir(folder):
        if fname.startswith("xdl_"):
            slug_part = fname.split(".")[0]
            for suffix in ["_full", "_thumb", "_fb"]:
                if slug_part.endswith(suffix):
                    slug_part = slug_part[:-len(suffix)]
                    break
            if slug_part not in approved_set:
                os.remove(os.path.join(folder, fname))
                deleted_count += 1
print(f"[+] Deleted {deleted_count} unapproved xdl_* image files from Kho_Anh_Webp & Anh_Chup_Website")
