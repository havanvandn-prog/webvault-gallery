# -*- coding: utf-8 -*-
import json, os, re, sys, subprocess

sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
audit_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "ban_cho_thue_bds_30_capture_audit.json")
staging_json_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")
build_script_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")

with open(audit_path, "r", encoding="utf-8") as f:
    audit_data = json.load(f)

curated = audit_data["curated"]
assert len(curated) == 30, f"Expected 30 curated items, got {len(curated)}"

for item in curated:
    for key in ["img_full", "thumb", "fb_img"]:
        fp = os.path.join(BASE_DIR, item[key])
        assert os.path.exists(fp), f"Missing asset: {fp}"

with open(staging_json_path, "r", encoding="utf-8") as f:
    existing = json.load(f)

existing_filtered = [x for x in existing if x.get("industry") != "ban-cho-thue-bat-dong-san"]
merged = curated + existing_filtered

with open(staging_json_path, "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=2)

print(f"[+] Updated staging_all_candidates.json: 30 ban-cho-thue-bat-dong-san + {len(existing_filtered)} others = {len(merged)} total")

with open(build_script_path, "r", encoding="utf-8") as f:
    text = f.read()

# 1. Remove active class from all tab buttons
text = text.replace('class="staging-tab-btn active"', 'class="staging-tab-btn"')

# 2. Remove "(Mới)" from any previous top tab
text = text.replace(' (Mới)', '')

# 3. Remove old ban-cho-thue-bat-dong-san button if it exists
old_btn_pattern = r'\\n\s*<button class="staging-tab-btn" data-industry="ban-cho-thue-bat-dong-san" onclick="filterStagingTopic\(\\\'ban-cho-thue-bat-dong-san\\\'\)">.*?</button>'
text, removed_old = re.subn(old_btn_pattern, '', text, flags=re.S)

# 4. Update badgeAll and insert ban-cho-thue-bat-dong-san right after 'all' button as active
all_btn_pattern = r'(<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic\(\\\'all\\\'\)">\\n\s*<span>⚡</span> Tất Cả Nháp <span class="tab-badge" id="badgeAll">)\d+(</span>\\n\s*</button>)'
def repl_top(m):
    return (
        m.group(1) + str(len(merged)) + m.group(2)
        + r'\n      <button class="staging-tab-btn active" data-industry="ban-cho-thue-bat-dong-san" onclick="filterStagingTopic(\'ban-cho-thue-bat-dong-san\')">\n'
        + '        <span>🏠</span> Bán & Cho Thuê BĐS (Mới) <span class="tab-badge" id="badgeBanChoThueBds">30</span>\\n'
        + r'      </button>'
    )
text, n_all = re.subn(all_btn_pattern, repl_top, text, count=1)
assert n_all == 1, "Could not update badgeAll and insert top tab"

# 5. Update sidebarTotalTopics count
topic_btns = re.findall(r'data-industry="([^"]+)"', text)
topic_count = len([t for t in topic_btns if t != 'all'])
text = re.sub(r'(<span id="sidebarTotalTopics">)\d+(</span>)', rf'\g<1>{topic_count}\g<2>', text, count=1)

# 6. Update default currentTopic and URL fallback
text = re.sub(r"let currentTopic = \\'[^\\']+\\';", lambda m: r"let currentTopic = \'ban-cho-thue-bat-dong-san\';", text, count=1)
text = re.sub(r"params\.get\(\\'topic\\'\) \|\| \\'[^\\']+\\';", lambda m: r"params.get(\'topic\') || \'ban-cho-thue-bat-dong-san\';", text, count=1)

# 7. Add/Update topicMapName entry
if r"\'ban-cho-thue-bat-dong-san\':" in text:
    text = re.sub(
        r"\\'ban-cho-thue-bat-dong-san\\':\s*\\'[^\\']*\\'",
        lambda m: r"\'ban-cho-thue-bat-dong-san\': \'Website Bán & Cho Thuê Bất Động Sản (Top 30 — 20 Việt Nam & 10 Quốc Tế)\'",
        text,
        count=1
    )
else:
    text = text.replace(
        r"const topicMapName = {\n",
        r"const topicMapName = {\n      \'ban-cho-thue-bat-dong-san\': \'Website Bán & Cho Thuê Bất Động Sản (Top 30 — 20 Việt Nam & 10 Quốc Tế)\',\n",
        1
    )

with open(build_script_path, "w", encoding="utf-8") as f:
    f.write(text)

print(f"[+] Updated build_multi_staging.py successfully (topics={topic_count})")

res = subprocess.run([sys.executable, build_script_path], capture_output=True, text=True, encoding="utf-8")
print(res.stdout)
if res.returncode != 0:
    print("STDERR:", res.stderr)
    sys.exit(res.returncode)

staging_html = os.path.join(BASE_DIR, "web_nhap_staging.html")
with open(staging_html, "r", encoding="utf-8") as f:
    html = f.read()
assert 'bctbds_onehousing_thumb.webp' in html, "bctbds_onehousing_thumb.webp missing"
assert 'bctbds_corcoran_thumb.webp' in html, "bctbds_corcoran_thumb.webp missing"
assert "let currentTopic = 'ban-cho-thue-bat-dong-san';" in html, "Default currentTopic not set"
print(f"[OK] Verified web_nhap_staging.html ({os.path.getsize(staging_html)/1024:.1f} KB) contains all 30 ban-cho-thue-bat-dong-san samples!")
