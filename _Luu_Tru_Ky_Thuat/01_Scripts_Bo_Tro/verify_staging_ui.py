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
    pg.goto(f"http://127.0.0.1:{port}/web_nhap_staging.html", wait_until="networkidle")
    sidebar = pg.locator("#sidebarTopicSearch").count()
    cards = pg.locator(".staging-card").count()
    lexus_tab = pg.locator('[data-industry="oto-xe-sang-lexus"]').count()
    badge_all = pg.locator("#badgeAll").inner_text()
    print(f"SidebarSearch={sidebar} | badgeAll={badge_all} | Cards={cards} | LexusTab={lexus_tab} | JS_Err={len(errs)}")
    assert sidebar == 1 and cards > 0 and lexus_tab == 0 and badge_all == "742" and len(errs) == 0
    b.close()

srv.shutdown()
print("STAGING UI VERIFY PASSED!")
