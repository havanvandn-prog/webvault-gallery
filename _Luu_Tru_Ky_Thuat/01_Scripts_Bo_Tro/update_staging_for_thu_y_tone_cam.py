# -*- coding: utf-8 -*-
import json, os, sys, re, subprocess

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
pool_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_tone_cam_pool_audit.json")
meta_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thu_y_tone_cam_metadata.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
anh_dir = os.path.join(BASE_DIR, "Anh_Chup_Website")
webp_dir = os.path.join(BASE_DIR, "Kho_Anh_Webp")

SELECTED_SLUGS = [
    # === NHÓM 1 (VN): TONE CAM NỔI BẬT & ẤM ÁP (10 mẫu) ===
    "tyc_pet5h",
    "tyc_anipet",
    "tyc_2vet",
    "tyc_solpet",
    "tyc_thuydanang",
    "tyc_tenlua",
    "tyc_baominhchau",
    "tyc_petone",
    "tyc_procare",
    "tyc_hungvuong",
    # === NHÓM 2 (VN): CHUỖI BỆNH VIỆN & PHÒNG KHÁM THÚ Y HIỆN ĐẠI (10 mẫu) ===
    "tyc_petvet",
    "tyc_mypetclinic",
    "tyc_petcare",
    "tyc_pethealth",
    "tyc_vetcenter",
    "tyc_goldpet",
    "tyc_govet",
    "tyc_samyang",
    "tyc_tropicpet",
    "tyc_npet",
    # === NHÓM 3 (QUỐC TẾ): CHUẨN UI/UX & TONE CAM/ẤM TOÀN CẦU (10 mẫu) ===
    "tyc_banfield",
    "tyc_sploot",
    "tyc_junovet",
    "tyc_petfolk",
    "tyc_heartandpaw",
    "tyc_bondvet",
    "tyc_medvet",
    "tyc_dutch",
    "tyc_cityvet",
    "tyc_felixandfido",
]

with open(pool_path, "r", encoding="utf-8") as f:
    pool_data = json.load(f)

by_slug = {x["slug"]: x for x in pool_data if x.get("status") == "SUCCESS"}

curated = []
for idx, slug in enumerate(SELECTED_SLUGS, 1):
    assert slug in by_slug, f"Missing slug in pool: {slug}"
    item = dict(by_slug[slug])
    item["id"] = f"tyc{idx:02d}"
    op = item.get("orange_pct", 0)
    if op >= 5.0 and "🍊" not in item["vibe"]:
        item["vibe"] = f"🍊 Tone Cam Nổi Bật • {item['vibe']}"
    elif op >= 1.5 and "🍊" not in item["vibe"]:
        item["vibe"] = f"🍊 Điểm Nhấn Cam Ấm • {item['vibe']}"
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

existing_filtered = [item for item in existing if item.get("industry") != "thu-y-tone-cam"]
merged = curated + existing_filtered

with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"[+] Merged 30 Thu Y Tone Cam samples into staging_all_candidates.json (Total: {len(merged)})")

with open(build_script_path, "r", encoding="utf-8") as f:
    text = f.read()

if 'data-industry="thu-y-tone-cam"' not in text:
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
        r'      <button class="staging-tab-btn active" data-industry="thu-y-tone-cam" onclick="filterStagingTopic(\'thu-y-tone-cam\')">\n'
        f'        <span>🍊</span> Website Thú Y (Tone Cam) <span class="tab-badge" id="badgeThuYToneCam">{len(curated)}</span>\\n'
        r'      </button>'
    )

    text = text[:idx_start] + new_tabs + text[idx_end:]

    text = re.sub(r"let currentTopic = \\'[^\\]+\\';", r"let currentTopic = \'thu-y-tone-cam\';", text, count=1)
    text = re.sub(
        r"const indParam = params\.get\(\\'industry\\'\) \|\| params\.get\(\\'topic\\'\) \|\| \\'[^\\]+\\';",
        r"const indParam = params.get(\'industry\') || params.get(\'topic\') || \'thu-y-tone-cam\';",
        text,
        count=1
    )

    old_map = r"const topicMapName = {"
    new_map = (
        "const topicMapName = {\\n"
        r"      \'thu-y-tone-cam\': \'Website Bệnh Viện & Phòng Khám Thú Y (Ưu Tiên Tone Màu Cam — 20 VN & 10 Quốc Tế)\',"
    )
    assert old_map in text, "old_map not found"
    text = text.replace(old_map, new_map, 1)

    old_badge = r"if (document.getElementById(\'badgeDatDoAn\'))"
    new_badge = (
        r"if (document.getElementById(\'badgeThuYToneCam\')) document.getElementById(\'badgeThuYToneCam\').textContent = CANDIDATES.filter(c => c.industry === \'thu-y-tone-cam\').length;\n    "
        + old_badge
    )
    if old_badge in text:
        text = text.replace(old_badge, new_badge, 1)

    with open(build_script_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("[+] Updated build_multi_staging.py with thu-y-tone-cam tab!")

res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print("[+] Build output:", res.stdout.strip())
if res.returncode != 0:
    print("[-] Build error:", res.stderr)
    sys.exit(1)
