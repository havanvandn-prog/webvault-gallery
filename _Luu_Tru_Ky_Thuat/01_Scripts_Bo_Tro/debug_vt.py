import sys
sys.path.insert(0, r'C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts')
from playwright.sync_api import sync_playwright
import capture_engine as ce
from PIL import Image
import numpy as np

def check_img(path):
    arr = np.array(Image.open(path).convert('RGB'))
    c = arr[200:600]
    white = ((c[:,:,0]>245)&(c[:,:,1]>245)&(c[:,:,2]>245)).mean()*100
    print(f"{path}: y=200..600 white={white:.1f}%, std={np.std(c):.2f}")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    page = ctx.new_page()
    ce.setup_page_protection(page)
    page.goto('https://vietnam.travel/', wait_until='networkidle', timeout=45000)
    page.wait_for_timeout(2000)
    page.screenshot(path='_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/vt_before.png')
    check_img('_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/vt_before.png')

    info = page.evaluate("""() => {
        const els = Array.from(document.querySelectorAll('section, div, video, img, [class*="hero"], [class*="banner"], [class*="slider"], [class*="carousel"], [class*="swiper"]'));
        return els.filter(el => {
            const r = el.getBoundingClientRect();
            return r.top >= 40 && r.top < 700 && r.height > 200 && r.width > 800;
        }).slice(0, 20).map(el => {
            const s = getComputedStyle(el);
            const r = el.getBoundingClientRect();
            return {
                tag: el.tagName,
                id: el.id,
                cls: (el.className || '').toString().slice(0, 120),
                rect: [Math.round(r.top), Math.round(r.height), Math.round(r.width)],
                display: s.display,
                visibility: s.visibility,
                opacity: s.opacity,
                src: el.src || el.getAttribute('data-src') || '',
                bg: s.backgroundImage ? s.backgroundImage.slice(0, 100) : ''
            };
        });
    }""")
    print("HERO ELEMENTS:")
    for x in info:
        print(" ", x)

    ce.super_hydrate(page)
    page.wait_for_timeout(1000)
    page.screenshot(path='_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/vt_after_hydrate.png')
    check_img('_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/vt_after_hydrate.png')
    browser.close()
