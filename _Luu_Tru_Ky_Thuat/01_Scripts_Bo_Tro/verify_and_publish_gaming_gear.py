# -*- coding: utf-8 -*-
import http.server
import os
import pathlib
import socketserver
import subprocess
import sys
import threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)

BASE = pathlib.Path(r"d:\AI Agent\Website\Tìm mẫu website")
BUILD_PY = BASE / "_Luu_Tru_Ky_Thuat" / "01_Scripts_Bo_Tro" / "build_multi_staging.py"

# 1. Patch default topic in build_multi_staging.py & rebuild web_nhap_staging.html
s = BUILD_PY.read_text(encoding="utf-8")
s = s.replace("gaming-gear-ban-phim-chuot", "bat-dong-san-du-an")
if 'data-industry="bat-dong-san-du-an"' in s and 'class="staging-tab-btn active" data-industry="bat-dong-san-du-an"' not in s:
    s = s.replace(
        'class="staging-tab-btn" data-industry="bat-dong-san-du-an"',
        'class="staging-tab-btn active" data-industry="bat-dong-san-du-an"',
        1,
    )
BUILD_PY.write_text(s, encoding="utf-8")

res = subprocess.run([sys.executable, str(BUILD_PY)], capture_output=True, text=True, encoding="utf-8")
print(res.stdout.strip())
assert res.returncode == 0, res.stderr

# 2. Playwright verification on index.html and web_nhap_staging.html
os.chdir(BASE)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
t = threading.Thread(target=httpd.serve_forever, daemon=True)
t.start()

try:
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": 1440, "height": 900})

        # Check index.html?industry=gaming-gear-ban-phim-chuot
        idx_errs = []
        page.on("pageerror", lambda e: idx_errs.append(str(e)))
        page.goto(f"http://127.0.0.1:{port}/index.html?industry=gaming-gear-ban-phim-chuot", wait_until="networkidle")
        page.evaluate("""async () => {
            document.querySelectorAll('img').forEach(img => { img.loading = 'eager'; });
            for (let y = 0; y <= document.body.scrollHeight; y += 600) {
                window.scrollTo(0, y);
                await new Promise(r => setTimeout(r, 60));
            }
            window.scrollTo(0, 0);
            await Promise.all(Array.from(document.querySelectorAll('#cardsGrid img')).map(img =>
                img.complete ? Promise.resolve() : new Promise(res => { img.onload = res; img.onerror = res; setTimeout(res, 2000); })
            ));
        }""")
        cards_count = page.locator("#cardsGrid > *").count()
        broken_idx = page.evaluate("""() => Array.from(document.querySelectorAll('#cardsGrid img')).filter(img => !img.complete || img.naturalWidth === 0).map(img => img.src)""")
        count_all = page.locator("#countAll").inner_text()
        print(f"[+] Verify index.html: Cards={cards_count} | countAll={count_all} | JS_Err={len(idx_errs)} | Broken_Img={len(broken_idx)}")
        assert cards_count == 14 and len(idx_errs) == 0 and len(broken_idx) == 0, f"Index verify failed: {cards_count}, {idx_errs}, {broken_idx}"

        # Check web_nhap_staging.html
        st_errs = []
        page2 = b.new_page(viewport={"width": 1440, "height": 900})
        page2.on("pageerror", lambda e: st_errs.append(str(e)))
        page2.goto(f"http://127.0.0.1:{port}/web_nhap_staging.html", wait_until="networkidle")
        active_st = page2.locator(".staging-tab-btn.active").get_attribute("data-industry")
        st_cards = page2.locator(".staging-card").count()
        print(f"[+] Verify staging.html: Active={active_st} | Cards={st_cards} | JS_Err={len(st_errs)}")
        assert active_st == "bat-dong-san-du-an" and st_cards > 0 and len(st_errs) == 0, "Staging verify failed!"
        b.close()
finally:
    httpd.shutdown()

# 3. Git add, commit, push
cmds = [
    ["git", "add", "index.html", "web_nhap_staging.html", "Kho_Anh_Webp/", "_Luu_Tru_Ky_Thuat/"],
    ["git", "commit", "-m", "feat(gaming-gear): nạp 14 mẫu đã duyệt vào webvault và dọn sạch trạm nháp"],
    ["git", "push", "origin", "main"],
]
for cmd in cmds:
    r = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True, encoding="utf-8")
    print(f"$ {' '.join(cmd[:3])} -> rc={r.returncode}")
    if r.stdout:
        print(r.stdout[-400:].strip())
    if r.returncode != 0:
        print(r.stderr)
        sys.exit(r.returncode)

print("[DONE] Deployed 14 approved gaming gear samples to WebVault!")
