# -*- coding: utf-8 -*-
import os, threading, http.server, socketserver
from playwright.sync_api import sync_playwright

os.chdir(r"d:\AI Agent\Website\Tìm mẫu website")

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

srv = socketserver.TCPServer(("127.0.0.1", 0), Q)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

errs = []
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("pageerror", lambda e: errs.append(str(e)))

    # 1. Verify staging
    pg.goto(f"http://127.0.0.1:{port}/web_nhap_staging.html", wait_until="networkidle")
    sidebar = pg.locator("#sidebarTopicSearch").count()
    cards = pg.locator(".staging-card").count()
    badge_all = pg.locator("#badgeAll").inner_text()
    tabs_cnt = pg.locator(".staging-tab-btn").count()
    removed_tabs = sum(pg.locator(f'[data-industry="{ind}"]').count() for ind in [
        "ban-may-anh", "cafe-va-banh-mi", "du-hoc-dinh-cu-my", "khach-san",
        "landing-page-oto-mercedes", "mua-ban-oto-cu", "noi-that", "xay-dung", "oto-xe-sang-lexus"
    ])
    broken_st = pg.evaluate("""() => Array.from(document.querySelectorAll('.card-thumb-img')).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)""")
    print(f"[STAGING] SidebarSearch={sidebar} | badgeAll={badge_all} | Tabs={tabs_cnt} | RemovedTabs={removed_tabs} | Cards={cards} | Broken={len(broken_st)}")
    assert sidebar == 1 and badge_all == "581" and removed_tabs == 0 and len(broken_st) == 0

    # 2. Verify index.html all 88 samples (force eager load & check images)
    pg.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")
    pg.evaluate("""() => { document.querySelectorAll('#cardsGrid img').forEach(i => { i.loading = 'eager'; }); }""")
    pg.wait_for_timeout(1200)
    idx_cards = pg.locator("#cardsGrid > *").count()
    cnt_all = pg.locator("#countAll").inner_text()
    broken_idx = pg.evaluate("""() => Array.from(document.querySelectorAll('#cardsGrid img')).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)""")
    print(f"[INDEX] countAll={cnt_all} | Cards={idx_cards} | Broken={len(broken_idx)} | JS_Err={len(errs)}")
    assert cnt_all == "88" and idx_cards == 88 and len(broken_idx) == 0 and len(errs) == 0
    b.close()

srv.shutdown()
print("ALL PLAYWRIGHT CHECKS PASSED 100%!")
