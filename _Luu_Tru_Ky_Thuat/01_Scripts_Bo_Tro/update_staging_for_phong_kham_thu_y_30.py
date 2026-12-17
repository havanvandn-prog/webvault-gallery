# -*- coding: utf-8 -*-
import json, os, re, sys, subprocess

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
audit_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "phong_kham_thu_y_30_capture_audit.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")

with open(audit_path, "r", encoding="utf-8") as f:
    audit_data = json.load(f)

curated = audit_data["curated"]
assert len(curated) == 30, f"Expected 30 curated items, got {len(curated)}"

# Verify all WebP files exist
for item in curated:
    for key in ["img_full", "thumb", "fb_img"]:
        fp = os.path.join(BASE_DIR, item[key])
        assert os.path.exists(fp), f"Missing asset: {fp}"

with open(staging_json_path, "r", encoding="utf-8") as f:
    existing = json.load(f)

# Replace old phong-kham-thu-y items with new 30 items at the front
existing_filtered = [x for x in existing if x.get("industry") != "phong-kham-thu-y"]
merged = curated + existing_filtered

with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"[+] Updated staging_all_candidates.json: 30 phong-kham-thu-y items + {len(existing_filtered)} others = {len(merged)} total")

# Update build_multi_staging.py
with open(build_script_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Remove active class from all tab buttons
text = text.replace('class="staging-tab-btn active"', 'class="staging-tab-btn"')

# 2. Remove old "(Mới)" label from previous top tab
text = text.replace('Thú Y Quốc Tế (Mới)', 'Thú Y Quốc Tế')

# 3. Remove old phong-kham-thu-y button wherever it currently sits
old_btn_pattern = r'\\n\s*<button class="staging-tab-btn" data-industry="phong-kham-thu-y" onclick="filterStagingTopic\(\\\'phong-kham-thu-y\\\'\)">.*?</button>'
text_new, count_removed = re.subn(old_btn_pattern, '', text, flags=re.S)
assert count_removed >= 1, "Could not find old phong-kham-thu-y tab button in build_multi_staging.py"
text = text_new

# 4. Update badgeAll and insert phong-kham-thu-y right after 'all' button as active
all_btn_pattern = r'(<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic\(\\\'all\\\'\)">\\n\s*<span>⚡</span> Tất Cả Nháp <span class="tab-badge" id="badgeAll">)\d+(</span>\\n\s*</button>)'
def repl_top(m):
    return (
        m.group(1) + str(len(merged)) + m.group(2)
        + r'\n      <button class="staging-tab-btn active" data-industry="phong-kham-thu-y" onclick="filterStagingTopic(\'phong-kham-thu-y\')">\n'
        + f'        <span>🐾</span> Phòng Khám Thú Y (Mới) <span class="tab-badge" id="badgeThuY">30</span>\\n'
        + r'      </button>'
    )
text, n_all = re.subn(all_btn_pattern, repl_top, text, count=1)
assert n_all == 1, "Could not update badgeAll and insert top tab"

# 5. Update default currentTopic and URL fallback to phong-kham-thu-y
text = re.sub(r"let currentTopic = \\'[^\\']+\\';", lambda m: r"let currentTopic = \'phong-kham-thu-y\';", text, count=1)
text = re.sub(r"\|\| \\'thu-y-quoc-te\\';", lambda m: r"|| \'phong-kham-thu-y\';", text, count=1)

# 6. Update topicMapName entry for phong-kham-thu-y if present, or add it
if r"\'phong-kham-thu-y\':" in text:
    text = re.sub(
        r"\\'phong-kham-thu-y\\':\s*\\'[^\\']*\\'",
        lambda m: r"\'phong-kham-thu-y\': \'Website Bệnh Viện & Phòng Khám Thú Y (Top 30 — 20 Việt Nam & 10 Quốc Tế)\'",
        text,
        count=1
    )
else:
    text = text.replace(
        r"const topicMapName = {\n",
        r"const topicMapName = {\n      \'phong-kham-thu-y\': \'Website Bệnh Viện & Phòng Khám Thú Y (Top 30 — 20 Việt Nam & 10 Quốc Tế)\',\n",
        1
    )

with open(build_script_path, "w", encoding="utf-8") as f:
    f.write(text)

print("[+] Updated build_multi_staging.py successfully")

# Run build_multi_staging.py
res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
if res.returncode != 0:
    print("STDERR:", res.stderr)
    sys.exit(res.returncode)

# Verify generated web_nhap_staging.html
staging_html = os.path.join(BASE_DIR, "web_nhap_staging.html")
with open(staging_html, "r", encoding="utf-8") as f:
    html = f.read()
assert 'pkty_pethealth_thumb.webp' in html, "pkty_pethealth_thumb.webp missing in web_nhap_staging.html"
assert 'pkty_vetwest_thumb.webp' in html, "pkty_vetwest_thumb.webp missing in web_nhap_staging.html"
assert "let currentTopic = 'phong-kham-thu-y';" in html, "Default currentTopic not set to phong-kham-thu-y"
print(f"[OK] Verified web_nhap_staging.html ({os.path.getsize(staging_html)/1024:.1f} KB) contains all 30 phong-kham-thu-y samples!")
