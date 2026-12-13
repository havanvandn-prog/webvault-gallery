# -*- coding: utf-8 -*-
import os
import sys

WEBVAULT_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
RAW_IMG_DIR = os.path.join(WEBVAULT_DIR, "Anh_Chup_Website")
KHO_WEBP_DIR = os.path.join(WEBVAULT_DIR, "Kho_Anh_Webp")
CAPTURE_ENGINE_DIR = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
if CAPTURE_ENGINE_DIR not in sys.path:
    sys.path.append(CAPTURE_ENGINE_DIR)

from playwright.sync_api import sync_playwright
from capture_engine import (
    capture_smart_clean,
    compress_tri_layer,
    setup_page_protection,
    super_hydrate,
    verify_captured_image,
)

URL = "https://www.gamsgo.com/"
SLUG = "gamsgo_com"
os.makedirs(RAW_IMG_DIR, exist_ok=True)
os.makedirs(KHO_WEBP_DIR, exist_ok=True)
raw_png = os.path.join(RAW_IMG_DIR, f"{SLUG}.png")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={"width": 1440, "height": 900},
        ignore_https_errors=True,
        locale="vi-VN",
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    )
    page = context.new_page()
    setup_page_protection(page)
    page.goto(URL, timeout=60000, wait_until="domcontentloaded")
    try:
        page.wait_for_load_state("networkidle", timeout=20000)
    except Exception as e:
        print("NETWORKIDLE_TIMEOUT:", e)
    super_hydrate(page)

    info = page.evaluate(
        """() => {
            const h1 = document.querySelector('h1')?.innerText?.trim() || '';
            const title = document.title || '';
            const url = location.href;
            const h2s = Array.from(document.querySelectorAll('h2')).slice(0, 8).map(e => e.innerText.trim()).filter(Boolean);
            const bodyLen = (document.body?.innerText || '').trim().length;
            const bodySample = (document.body?.innerText || '').trim().slice(0, 500);
            const scrollH = document.documentElement.scrollHeight;
            return { url, title, h1, h2s, bodyLen, scrollH, bodySample };
        }"""
    )
    print("PAGE_INFO:", info)

    capture_smart_clean(page, raw_png)
    browser.close()

thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb = compress_tri_layer(
    raw_png, SLUG, KHO_WEBP_DIR
)
full_path = os.path.join(KHO_WEBP_DIR, full_name)
valid, msg = verify_captured_image(full_path)
print("COMPRESS:", thumb_name, full_name, fb_name, thumb_kb, full_kb, fb_kb)
print("VERIFY:", valid, msg)
