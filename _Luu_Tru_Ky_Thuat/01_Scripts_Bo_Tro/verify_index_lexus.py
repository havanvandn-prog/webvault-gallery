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
    pg.goto(f"http://127.0.0.1:{port}/index.html?industry=oto-xe-sang-lexus", wait_until="networkidle")
    cards = pg.locator("#cardsGrid > *").count()
    imgs = pg.evaluate("""() => Array.from(document.querySelectorAll('img')).filter(i => i.offsetParent !== null && (!i.complete || i.naturalWidth === 0)).map(i => i.src)""")
    cnt = pg.locator("#countAll").inner_text()
    heading = pg.locator("#viewHeading").inner_text()
    print(f"Cards={cards} | countAll={cnt} | Heading={heading} | JS_Err={len(errs)} | Broken_Img={len(imgs)}")
    assert cards == 5, f"Expected 5 cards, got {cards}"
    assert cnt == "88", f"Expected countAll=88, got {cnt}"
    assert len(errs) == 0, f"JS errors: {errs}"
    assert len(imgs) == 0, f"Broken images: {imgs}"
    b.close()

srv.shutdown()
print("PLAYWRIGHT VERIFY PASSED 100%!")
