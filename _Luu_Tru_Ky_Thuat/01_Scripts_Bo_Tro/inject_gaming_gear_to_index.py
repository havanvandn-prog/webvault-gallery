# -*- coding: utf-8 -*-
import json
import pathlib
import sys

sys.stdout.reconfigure(encoding="utf-8")

SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.append(SKILL_SCRIPTS)
from capture_engine import verify_captured_image

BASE = pathlib.Path(r"d:\AI Agent\Website\Tìm mẫu website")
TEMP_DIR = BASE / "_Luu_Tru_Ky_Thuat" / "03_Du_Lieu_Tam_Va_Test"

metadata = json.loads((TEMP_DIR / "gg01_metadata.json").read_text(encoding="utf-8"))
by_slug = {x["slug"]: x for x in metadata}

approved_slugs = [
    "gg_kicap",
    "gg_vuabanphim",
    "gg_phongcachxanh",
    "gg_moncapkey",
    "gg_playzone",
    "gg_hyperwork",
    "gg_owlgaming",
    "gg_thinkpro",
    "gg_gearvn",
    "gg_pulsar",
    "gg_lamzu",
    "gg_corsair",
    "gg_modedesigns",
    "gg_drunkdeer",
]

approved = []
for idx, slug in enumerate(approved_slugs, 1):
    assert slug in by_slug, f"Missing slug in metadata: {slug}"
    src = by_slug[slug]
    raw_p = BASE / "Anh_Chup_Website" / f"{slug}.png"
    thumb_p = BASE / "Kho_Anh_Webp" / f"{slug}_thumb.webp"
    full_p = BASE / "Kho_Anh_Webp" / f"{slug}_full.webp"
    fb_p = BASE / "Kho_Anh_Webp" / f"{slug}_fb.png"
    assert raw_p.exists() and thumb_p.exists() and full_p.exists() and fb_p.exists(), f"Missing assets for {slug}"

    ok, msg = verify_captured_image(str(full_p))
    assert ok, f"Image QA failed for {slug}: {msg}"
    print(f"[QA OK] GG{idx:02d} {slug:18s} | {msg}")

    approved.append({
        "id": f"GG{idx:02d}",
        "name": src["name"],
        "short_name": src["short_name"],
        "url": src["url"],
        "domain": src["domain"],
        "industry": "gaming-gear-ban-phim-chuot",
        "tag": src["tag"],
        "vibe": src["vibe"],
        "vibe_name": src.get("category_vn") or src["name"],
        "location": src["location"],
        "desc": src["desc"],
        "thumb": f"Kho_Anh_Webp/{slug}_thumb.webp",
        "full": f"Kho_Anh_Webp/{slug}_full.webp",
        "fb": f"Kho_Anh_Webp/{slug}_fb.png",
        "thumb_kb": round(thumb_p.stat().st_size / 1024, 1),
        "full_kb": round(full_p.stat().st_size / 1024, 1),
        "fb_kb": round(fb_p.stat().st_size / 1024, 1),
    })

(TEMP_DIR / "gaming_gear_approved.json").write_text(
    json.dumps(approved, ensure_ascii=False, indent=2), encoding="utf-8"
)

idx_path = BASE / "index.html"
html = idx_path.read_text(encoding="utf-8")

old_count = '<span class="nav-count" id="countAll">89</span>'
new_count = f'<span class="nav-count" id="countAll">{89 + len(approved)}</span>'
assert old_count in html, "countAll 89 not found"
html = html.replace(old_count, new_count, 1)

target_li = """        <li class="nav-item" onclick="setIndustry('oto-xe-sang-lexus', this)">
          <span>Ô Tô Xe Sang & Lexus</span>
          <span class="nav-count">5</span>
        </li>"""
new_li = target_li + f"""
        <li class="nav-item" onclick="setIndustry('gaming-gear-ban-phim-chuot', this)">
          <span>Bàn Phím & Chuột Gaming</span>
          <span class="nav-count">{len(approved)}</span>
        </li>"""
assert target_li in html, "target_li not found"
html = html.replace(target_li, new_li, 1)

items_str = ",\n".join(
    "    " + json.dumps(it, ensure_ascii=False, indent=4).replace("\n", "\n    ")
    for it in approved
)
end_marker = "\n];\n\n  // STATE MANAGEMENT"
assert end_marker in html, "end_marker not found"
html = html.replace(end_marker, ",\n" + items_str + end_marker, 1)

map_target = "'oto-xe-sang-lexus': 'Ô Tô Xe Sang & Lexus (Chuẩn Google Ads CRO)'"
assert map_target in html, "map_target not found"
html = html.replace(
    map_target,
    map_target + ",\n      'gaming-gear-ban-phim-chuot': 'Thiết Bị Điện Tử — Bàn Phím, Chuột & Gaming Gear (Shop VN & Thương Hiệu Quốc Tế)'",
    1,
)

short_target = "'oto-xe-sang-lexus': 'Xe Sang & Lexus'"
assert short_target in html, "short_target not found"
html = html.replace(
    short_target,
    short_target + ",\n    'gaming-gear-ban-phim-chuot': 'Bàn Phím & Chuột Gaming'",
    1,
)

idx_path.write_text(html, encoding="utf-8")
print(f"Injected {len(approved)} approved samples into index.html successfully!")
