# -*- coding: utf-8 -*-
"""Insert remaining 49 live projects at the bottom of #landing-cards-grid in Portfolio Ban 1 & Ban 2."""
import asyncio
import base64
import os
import re
import shutil
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\dang-len-portfolio\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.insert(0, SKILL_SCRIPTS)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from batch_publish_live import PROJECTS
import publish_to_portfolio as ptp
from PIL import Image

WEBVAULT_RAW_DIR = r"d:\AI Agent\Website\Tìm mẫu website\Anh_Chup_Website"


def insert_at_bottom_of_landing_grid(doc: str, card_html: str, is_ban1: bool) -> str:
    m = re.search(r'<div[^>]*id="landing-cards-grid"[^>]*>', doc)
    assert m, "Missing #landing-cards-grid"
    if is_ban1:
        end_bound = doc.find('id="section-feedback"', m.end())
    else:
        end_bound = doc.find('id="proof-data"', m.end())
    assert end_bound != -1, "Missing end boundary after #landing-cards-grid"
    last_art = doc.rfind("</article>", m.end(), end_bound)
    assert last_art != -1, "Missing </article> inside #landing-cards-grid"
    insert_pos = last_art + len("</article>")
    sep = "\n" if is_ban1 else "\n\n        "
    return doc[:insert_pos] + sep + card_html + doc[insert_pos:]


def get_or_create_mockup(slug: str) -> tuple[str, str]:
    dest_dir = os.path.join(ptp.PORTFOLIO_DIR, "mockups_landing")
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, f"mockup_lp_{slug}.jpg")

    if not os.path.exists(dest_path):
        wv_png = os.path.join(WEBVAULT_RAW_DIR, f"pf_{slug.replace('-', '_')}.png")
        assert os.path.exists(wv_png), f"Missing both {dest_path} and {wv_png}"
        im = Image.open(wv_png).convert("RGB")
        # Crop top 1440x900
        w, h = im.size
        crop_h = min(h, int(w * 900 / 1440))
        im = im.crop((0, 0, w, crop_h))
        im.thumbnail((1440, 900), Image.Resampling.LANCZOS)
        im.save(dest_path, format="JPEG", quality=85)

    with open(dest_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return dest_path, f"data:image/jpeg;base64,{b64}"


def main():
    with open(ptp.BAN1_PATH, "r", encoding="utf-8") as f:
        b1 = f.read()
    with open(ptp.BAN2_PATH, "r", encoding="utf-8") as f:
        b2 = f.read()

    added = []
    skipped = 0

    for slug, url, title, industry, badge in PROJECTS:
        norm = ptp.normalize_url(url)
        domain = ptp.display_domain(url)
        if norm in b1.lower() or domain.lower() in b1.lower() or norm in b2.lower() or domain.lower() in b2.lower():
            skipped += 1
            continue

        img_path, data_uri = get_or_create_mockup(slug)
        card1 = ptp.build_card_b1(b1, "landing", slug, url, domain, title, industry, badge, data_uri)
        b1 = insert_at_bottom_of_landing_grid(b1, card1, is_ban1=True)
        b1, tot_b1, cnt_b1 = ptp.sync_counters(b1, "landing", is_ban1=True)

        card2 = ptp.build_card_b2(b2, "landing", slug, url, domain, title, industry, badge, data_uri)
        b2 = insert_at_bottom_of_landing_grid(b2, card2, is_ban1=False)
        b2, tot_b2, cnt_b2 = ptp.sync_counters(b2, "landing", is_ban1=False)

        ptp.update_master_context("landing", title, url, tot_b1, tot_b2)
        added.append((slug, url, title, industry, cnt_b1[industry], cnt_b2[industry], tot_b1, tot_b2))
        print(f"[OK] +{slug} -> Ban1={tot_b1}, Ban2={tot_b2}")

    with open(ptp.BAN1_PATH, "w", encoding="utf-8") as f:
        f.write(b1)
    with open(ptp.BAN2_PATH, "w", encoding="utf-8") as f:
        f.write(b2)

    shutil.copy2(ptp.BAN1_PATH, os.path.join(ptp.DEPLOY_DIR, "index.html"))
    shutil.copy2(ptp.BAN2_PATH, os.path.join(ptp.DEPLOY_DIR, "v2", "index.html"))
    shutil.copy2(ptp.BAN2_PATH, os.path.join(ptp.DEPLOY_DIR, "storytelling.html"))
    print(f"\n[DONE] Added={len(added)}, Skipped={skipped}")

    if added:
        last = added[-1]
        asyncio.run(ptp.verify_both_playwright("landing", last[0], last[2], last[3], last[4], last[5]))


if __name__ == "__main__":
    main()
