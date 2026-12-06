# -*- coding: utf-8 -*-
import json
import os
import pathlib

BASE = pathlib.Path(r"d:\AI Agent\Website\Tìm mẫu website")
TEMP_DIR = BASE / "_Luu_Tru_Ky_Thuat" / "03_Du_Lieu_Tam_Va_Test"

staging = json.loads((TEMP_DIR / "lx01_metadata.json").read_text(encoding="utf-8"))
by_slug = {x["slug"]: x for x in staging}
rr_res = json.loads((TEMP_DIR / "_res_rr.json").read_text(encoding="utf-8"))["site"]

ordered_sources = [
    by_slug["lx_volvo_vn"],
    by_slug["lx_int_lexus_th"],
    rr_res,
    by_slug["lx_maserati_vn"],
    by_slug["lx_int_lexus_us"],
]

approved = []
for idx, src in enumerate(ordered_sources, 1):
    slug = src["slug"]
    thumb_p = BASE / "Kho_Anh_Webp" / f"{slug}_thumb.webp"
    full_p = BASE / "Kho_Anh_Webp" / f"{slug}_full.webp"
    fb_p = BASE / "Kho_Anh_Webp" / f"{slug}_fb.png"
    assert thumb_p.exists() and full_p.exists() and fb_p.exists(), f"Missing assets for {slug}"
    approved.append({
        "id": f"LX{idx:02d}",
        "name": src["name"],
        "short_name": src["short_name"],
        "url": src["url"],
        "domain": src["domain"],
        "industry": "oto-xe-sang-lexus",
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

(TEMP_DIR / "lexus_approved.json").write_text(
    json.dumps(approved, ensure_ascii=False, indent=2), encoding="utf-8"
)

idx_path = BASE / "index.html"
html = idx_path.read_text(encoding="utf-8")

old_count = '<span class="nav-count" id="countAll">83</span>'
new_count = '<span class="nav-count" id="countAll">88</span>'
assert old_count in html, "countAll 83 not found"
html = html.replace(old_count, new_count, 1)

target_li = """        <li class="nav-item" onclick="setIndustry('khach-san', this)">
          <span>Khách Sạn & Resort</span>
          <span class="nav-count">6</span>
        </li>"""
new_li = target_li + """
        <li class="nav-item" onclick="setIndustry('oto-xe-sang-lexus', this)">
          <span>Ô Tô Xe Sang & Lexus</span>
          <span class="nav-count">5</span>
        </li>"""
assert target_li in html, "target_li not found"
html = html.replace(target_li, new_li, 1)

items_str = ",\n".join("    " + json.dumps(it, ensure_ascii=False, indent=4).replace("\n", "\n    ") for it in approved)
end_marker = "\n];\n\n  // STATE MANAGEMENT"
assert end_marker in html, "end_marker not found"
html = html.replace(end_marker, ",\n" + items_str + end_marker, 1)

map_target = "'khach-san': 'Khách Sạn & Khu Nghỉ Dưỡng (Boutique Luxury, Di Sản 5 Sao & Resort)'"
assert map_target in html, "map_target not found"
html = html.replace(
    map_target,
    map_target + ",\n      'oto-xe-sang-lexus': 'Ô Tô Xe Sang & Lexus (Chuẩn Google Ads CRO)'",
    1,
)

short_target = "'logistics-xnk': 'Logistics & XNK'"
assert short_target in html, "short_target not found"
html = html.replace(
    short_target,
    short_target + ",\n    'oto-xe-sang-lexus': 'Xe Sang & Lexus'",
    1,
)

idx_path.write_text(html, encoding="utf-8")
print("Injected 5 approved samples into index.html successfully!")
