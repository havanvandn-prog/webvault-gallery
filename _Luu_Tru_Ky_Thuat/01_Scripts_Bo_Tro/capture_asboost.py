# -*- coding: utf-8 -*-
import os
import sys

SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
sys.path.insert(0, SKILL_SCRIPTS)

from capture_engine import (
    audit_candidate_quick,
    capture_smart_clean,
    compress_tri_layer,
    verify_captured_image,
)
from playwright.sync_api import sync_playwright

URL = "https://asboost.gg/"
SLUG = "asboost_gg"
ROOT_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
RAW_DIR = os.path.join(ROOT_DIR, "Anh_Chup_Website")
WEBP_DIR = os.path.join(ROOT_DIR, "Kho_Anh_Webp")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)

print("1. Auditing URL...")
audit = audit_candidate_quick(URL)
print("Audit result:", audit)

raw_png = os.path.join(RAW_DIR, f"{SLUG}_raw.png")

print("2. Capturing with Playwright...")
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        device_scale_factor=1,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    )
    page = context.new_page()
    page.goto(URL, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(3000)

    # Lấy thêm thông tin title, description, H1
    info = page.evaluate("""() => {
        const title = document.title || '';
        const h1 = document.querySelector('h1')?.innerText?.trim() || '';
        const desc = document.querySelector('meta[name="description"]')?.content?.trim() || '';
        return { title, h1, desc };
    }""")
    print("Page Info:", info)

    capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.2)
    browser.close()

print("3. Compressing tri-layer WebP...")
paths = compress_tri_layer(raw_png, SLUG, WEBP_DIR)
print("Compressed paths:", paths)

full_webp = os.path.join(WEBP_DIR, f"{SLUG}_full.webp")
print("4. Verifying captured image...")
ok, issues = verify_captured_image(full_webp)
print(f"Verify result: ok={ok}, issues={issues}")
