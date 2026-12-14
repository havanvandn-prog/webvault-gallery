# -*- coding: utf-8 -*-
import json, os, sys, re, subprocess

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
pool_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_quoc_te_pool_audit.json")
meta_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_quoc_te_metadata.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")

SELECTED_SLUGS = [
    # === NHÓM 1: TONE CAM / ẤM & BOUTIQUE HIỆN ĐẠI (8 mẫu) ===
    "tyqt_smalldoor",
    "tyqt_vetwest",
    "tyqt_modernlove",
    "tyqt_pumpkin",
    "tyqt_vets4pets",
    "tyqt_creaturecomforts",
    "tyqt_medivet",
    "tyqt_modernanimal",
    # === NHÓM 2: CHUỖI BỆNH VIỆN, CẤP CỨU & THÚ Y CÔNG NGHỆ QUỐC TẾ (12 mẫu) ===
    "tyqt_heartofchelsea",
    "tyqt_petdominion",
    "tyqt_pawp",
    "tyqt_greencross",
    "tyqt_vetster",
    "tyqt_firstvet",
    "tyqt_vettriage",
    "tyqt_thrivepet",
    "tyqt_bluepearl",
    "tyqt_casevet",
    "tyqt_urbananimal",
    "tyqt_vetopia",
]

with open(pool_path, "r", encoding="utf-8") as f:
    pool_data = json.load(f)

by_slug = {x["slug"]: x for x in pool_data if x.get("status") == "SUCCESS"}

curated = []
for idx, slug in enumerate(SELECTED_SLUGS, 1):
    assert slug in by_slug, f"Missing slug in pool: {slug}"
    item = dict(by_slug[slug])
    item["id"] = f"tyqt{idx:02d}"
    op = item.get("orange_pct", 0)
    if op >= 2.0 and "🍊" not in item["vibe"]:
        item["vibe"] = f"🍊 Tone Cam Ấm • {item['vibe']}"
    elif op >= 1.0 and "🍊" not in item["vibe"]:
        item["vibe"] = f"🍊 Điểm Nhấn Ấm • {item['vibe']}"
    curated.append(item)

assert len(curated) == 20, f"Expected 20 curated items, got {len(curated)}"

with open(meta_path, "w", encoding="utf-8") as f:
    json.dump(curated, f, ensure_ascii=False, indent=2)

with open(staging_json_path, "r", encoding="utf-8") as f:
    existing = json.load(f)

existing_filtered = [item for item in existing if item.get("industry") != "thu-y-quoc-te"]
merged = curated + existing_filtered

with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"[+] Merged 20 Thu Y Quoc Te samples into staging_all_candidates.json (Total: {len(merged)})")

with open(build_script_path, "r", encoding="utf-8") as f:
    text = f.read()

if 'data-industry="thu-y-quoc-te"' not in text:
    text = re.sub(r'<button class="staging-tab-btn active"', '<button class="staging-tab-btn"', text)

    m_topics = re.search(r'<span id="sidebarTotalTopics">(\d+)</span>', text)
    if m_topics:
        new_topic_cnt = int(m_topics.group(1)) + 1
        text = text.replace(m_topics.group(0), f'<span id="sidebarTotalTopics">{new_topic_cnt}</span>', 1)

    old_tabs = r'<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic(\'all\')">'
    idx_start = text.find(old_tabs)
    assert idx_start != -1, "old_tabs not found"
    idx_end = text.find("</button>", idx_start) + len("</button>")

    new_tabs = (
        r'<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic(\'all\')">\n'
        f'        <span>⚡</span> Tất Cả Nháp <span class="tab-badge" id="badgeAll">{len(merged)}</span>\\n'
        r'      </button>\n'
        r'      <button class="staging-tab-btn active" data-industry="thu-y-quoc-te" onclick="filterStagingTopic(\'thu-y-quoc-te\')">\n'
        f'        <span>🌍</span> Thú Y Quốc Tế (Mới) <span class="tab-badge" id="badgeThuYQuocTe">{len(curated)}</span>\\n'
        r'      </button>'
    )

    text = text[:idx_start] + new_tabs + text[idx_end:]

    text = re.sub(r"let currentTopic = \\'[^\\]+\\';", r"let currentTopic = \'thu-y-quoc-te\';", text, count=1)
    text = re.sub(
        r"const indParam = params\.get\(\\'industry\\'\) \|\| params\.get\(\\'topic\\'\) \|\| \\'[^\\]+\\';",
        r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'thu-y-quoc-te\';",
        text,
        count=1
    )

    old_map = r"const topicMapName = {"
    new_map = (
        "const topicMapName = {\\n"
        r"      \'thu-y-quoc-te\': \'Website Bệnh Viện & Phòng Khám Thú Y Quốc Tế (Mỹ, Anh, Úc, Canada, Châu Âu — 20 Mẫu Mới)\',"
    )
    assert old_map in text, "old_map not found"
    text = text.replace(old_map, new_map, 1)

    old_badge = r"if (document.getElementById(\'badgeThuYToneCam\'))"
    new_badge = (
        r"if (document.getElementById(\'badgeThuYQuocTe\')) document.getElementById(\'badgeThuYQuocTe\').textContent = CANDIDATES.filter(c => c.industry === \'thu-y-quoc-te\').length;\n    "
        + old_badge
    )
    if old_badge in text:
        text = text.replace(old_badge, new_badge, 1)

    with open(build_script_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("[+] Updated build_multi_staging.py with thu-y-quoc-te tab!")

res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print("[+] Build output:", res.stdout.strip())
if res.returncode != 0:
    print("[-] Build error:", res.stderr)
    sys.exit(1)
