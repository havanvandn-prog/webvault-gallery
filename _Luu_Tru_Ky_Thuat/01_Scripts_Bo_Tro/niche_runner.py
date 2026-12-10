# -*- coding: utf-8 -*-
"""
Universal Niche Runner v2.0 — Anti-Hang Hard-Timeout Subprocess Edition
- Line-buffered UTF-8 logs (never empty buffer)
- Health check with strict per-URL timeout (connect=6s, read=10s)
- Parallel 3 workers via ThreadPoolExecutor launching isolated subprocesses with HARD KILL timeout=75s
  -> Zero chance of hanging forever on a frozen Chromium/website!
- Smart Resume: skips already-captured & QA-verified sites in 0.1s
- Auto-trim trailing pure-black rows + Contact sheet generation + Playwright verification + Git publish
"""
import os, sys, time, json, re, subprocess, threading, http.server, socketserver
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from PIL import Image, ImageDraw

try:
    sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
    sys.stderr.reconfigure(encoding='utf-8', line_buffering=True)
except Exception:
    pass

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.append(SKILL_SCRIPTS)

ANH_DIR = os.path.join(BASE_DIR, "Anh_Chup_Website")
WEBP_DIR = os.path.join(BASE_DIR, "Kho_Anh_Webp")
DEBUG_DIR = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "02_Screenshots_Debug_Va_Khao_Sat")
TEMP_DIR = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test")
BUILD_SCRIPT = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "01_Scripts_Bo_Tro", "build_multi_staging.py")
STAGING_JSON = os.path.join(TEMP_DIR, "staging_all_candidates.json")

os.makedirs(ANH_DIR, exist_ok=True)
os.makedirs(WEBP_DIR, exist_ok=True)
os.makedirs(DEBUG_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)


def trim_trailing_black(png_path):
    im = Image.open(png_path).convert("RGB")
    arr = np.array(im)
    cut_y = im.height
    while cut_y > 1000:
        row = arr[cut_y - 1]
        if row.mean() < 1.0 and row.std() < 1.0:
            cut_y -= 1
        else:
            break
    if cut_y < im.height - 20:
        im.crop((0, 0, im.width, cut_y)).save(png_path, "PNG")
        return im.height, cut_y
    return im.height, im.height


def worker_one(site_json_path):
    from capture_engine import setup_page_protection, capture_smart_clean, compress_tri_layer, verify_captured_image
    from playwright.sync_api import sync_playwright

    with open(site_json_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    site = payload["site"]
    industry = payload["industry"]
    industry_name = payload["industry_name"]
    out_result_path = payload["out_result_path"]

    slug = site["slug"]
    raw_png = os.path.join(ANH_DIR, f"{slug}.png")
    full_webp = os.path.join(WEBP_DIR, f"{slug}_full.webp")
    thumb_webp = os.path.join(WEBP_DIR, f"{slug}_thumb.webp")
    fb_png = os.path.join(WEBP_DIR, f"{slug}_fb.png")

    site = dict(site)
    site["industry"] = industry
    site["industry_name"] = industry_name
    site["image"] = f"Anh_Chup_Website/{slug}.png"
    site["thumb"] = f"Kho_Anh_Webp/{slug}_thumb.webp"
    site["full"] = f"Kho_Anh_Webp/{slug}_full.webp"
    site["fb"] = f"Kho_Anh_Webp/{slug}_fb.png"

    def save_res(ok, msg):
        with open(out_result_path, "w", encoding="utf-8") as rf:
            json.dump({"ok": ok, "site": site, "msg": msg}, rf, ensure_ascii=False)

    def clean_files():
        for p in [raw_png, full_webp, thumb_webp, fb_png]:
            if os.path.exists(p):
                try: os.remove(p)
                except: pass

    # Smart Resume
    if all(os.path.exists(p) for p in [raw_png, full_webp, thumb_webp, fb_png]):
        valid, msg = verify_captured_image(full_webp)
        if valid:
            site["thumb_kb"] = round(os.path.getsize(thumb_webp) / 1024, 1)
            site["full_kb"] = round(os.path.getsize(full_webp) / 1024, 1)
            site["fb_kb"] = round(os.path.getsize(fb_png) / 1024, 1)
            site["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
            site["audit_msg"] = f"[RESUMED] {msg}"
            site["status"] = "SUCCESS"
            save_res(True, f"[RESUMED] {msg}")
            return

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1440, "height": 900},
                ignore_https_errors=True,
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            setup_page_protection(page)
            try:
                page.goto(site["url"], timeout=28000, wait_until="domcontentloaded")
                time.sleep(3.0)
                page.evaluate("""() => {
                    const selectors = [
                        'button[aria-label*="Close" i]', 'button[aria-label*="accept" i]',
                        '.onetrust-close-btn-handler', '#onetrust-accept-btn-handler',
                        '#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
                        '.didomi-continue-without-agreeing', '#didomi-notice-agree-button',
                        '.cky-btn-accept', '.cookie-accept', '.btn-close-popup',
                        '.popup-close', '.close-modal', '.mfp-close', '.fancybox-close-small',
                        '.elementor-popup-modal .dialog-close-button', '.pum-close',
                        'button[class*="cookie" i]', '.cc-allow', '.cc-dismiss',
                        '.klaviyo-close-form', '[aria-label="Close dialog"]',
                        'button[data-testid="close-button"]', '.needsclick[aria-label*="Close" i]'
                    ];
                    selectors.forEach(sel => {
                        try { document.querySelectorAll(sel).forEach(btn => { try { btn.click(); } catch(e) {} }); } catch(e) {}
                    });
                    const cookieTexts = ['accept all cookies', 'accept all', 'accept cookies', 'chấp nhận cookies', 'chấp nhận tất cả', 'chấp nhận cookie'];
                    document.querySelectorAll('button, a[role="button"], input[type="button"]').forEach(btn => {
                        const txt = (btn.innerText || btn.value || '').trim().toLowerCase().replace(/\s+/g, ' ');
                        if (txt && cookieTexts.some(k => txt === k || (txt.length <= 28 && txt.includes(k)))) {
                            try { btn.click(); } catch(e) {}
                        }
                    });
                    document.querySelectorAll('*').forEach(el => {
                        if (el.shadowRoot) {
                            const tag = (el.tagName || '').toLowerCase();
                            const id = (el.id || '').toLowerCase();
                            if (tag.includes('chat') || tag.includes('bot') || tag.includes('intercom') || tag.includes('widget') || id.includes('chat') || tag.includes('attentive') || tag.includes('gorgias') || tag.includes('zapier')) {
                                try { el.remove(); } catch(e) {}
                            }
                        }
                    });
                }""")
                time.sleep(0.8)
                capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.30)
                trim_trailing_black(raw_png)
                _, _, _, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, slug, WEBP_DIR)
                valid, msg = verify_captured_image(full_webp)

                if not valid:
                    try:
                        page.goto(site["url"], timeout=30000, wait_until="load")
                    except Exception:
                        pass
                    time.sleep(3.0)
                    page.evaluate("""() => {
                        document.querySelectorAll(
                            '[id*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), ' +
                            '[class*="cookie" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), ' +
                            '[id*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), ' +
                            '[class*="consent" i]:not(:has(main)):not(.dialog-off-canvas-main-canvas), ' +
                            '[class*="onetrust" i]:not(:has(main)), [id*="onetrust" i]:not(:has(main)), ' +
                            '[id*="klaviyo" i], [class*="klaviyo" i], [id*="attentive" i], ' +
                            '.modal-backdrop, .popup-overlay, .pum-overlay, [role="dialog"]:not(:has(main)):not(.dialog-off-canvas-main-canvas)'
                        ).forEach(el => {
                            el.style.setProperty('display', 'none', 'important');
                            el.style.setProperty('visibility', 'hidden', 'important');
                        });
                    }""")
                    capture_smart_clean(page, raw_png, viewport_height=900, scroll_delay=0.45)
                    trim_trailing_black(raw_png)
                    _, _, _, thumb_kb, full_kb, fb_kb = compress_tri_layer(raw_png, slug, WEBP_DIR)
                    valid, msg = verify_captured_image(full_webp)

                if valid:
                    site["thumb_kb"] = thumb_kb
                    site["full_kb"] = full_kb
                    site["fb_kb"] = fb_kb
                    site["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
                    site["audit_msg"] = msg
                    site["status"] = "SUCCESS"
                    save_res(True, msg)
                else:
                    clean_files()
                    save_res(False, f"SKIP-FAIL: {msg}")
            finally:
                try: context.close()
                except: pass
                try: browser.close()
                except: pass
    except Exception as e:
        clean_files()
        save_res(False, f"SKIP-ERR: {str(e)[:90]}")


def run_single_with_hard_timeout(site, industry, industry_name, timeout_sec=75):
    slug = site["slug"]
    job_file = os.path.join(TEMP_DIR, f"_job_{slug}.json")
    res_file = os.path.join(TEMP_DIR, f"_res_{slug}.json")
    for p in [job_file, res_file]:
        if os.path.exists(p):
            try: os.remove(p)
            except: pass

    with open(job_file, "w", encoding="utf-8") as f:
        json.dump({"site": site, "industry": industry, "industry_name": industry_name, "out_result_path": res_file}, f, ensure_ascii=False)

    try:
        subprocess.run(
            [sys.executable, os.path.abspath(__file__), "worker_one", job_file],
            timeout=timeout_sec,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if os.path.exists(res_file):
            with open(res_file, "r", encoding="utf-8") as rf:
                data = json.load(rf)
            return data["ok"], data["site"], data["msg"]
        return False, site, "SKIP-ERR: Worker exited without result"
    except subprocess.TimeoutExpired:
        for p in [
            os.path.join(ANH_DIR, f"{slug}.png"),
            os.path.join(WEBP_DIR, f"{slug}_full.webp"),
            os.path.join(WEBP_DIR, f"{slug}_thumb.webp"),
            os.path.join(WEBP_DIR, f"{slug}_fb.png"),
        ]:
            if os.path.exists(p):
                try: os.remove(p)
                except: pass
        return False, site, f"SKIP-TIMEOUT: Quá {timeout_sec}s đã tự ngắt an toàn"
    finally:
        for p in [job_file, res_file]:
            if os.path.exists(p):
                try: os.remove(p)
                except: pass


def make_contact_sheets(items, prefix):
    def make_hero(batch, out_path):
        if not batch: return
        cols = 4
        w_cell, h_cell = 420, 480
        rows = (len(batch) + cols - 1) // cols
        canvas = Image.new("RGB", (cols * w_cell, rows * h_cell), (20, 20, 24))
        draw = ImageDraw.Draw(canvas)
        for i, item in enumerate(batch):
            r, c = divmod(i, cols)
            x0, y0 = c * w_cell, r * h_cell
            im = Image.open(os.path.join(BASE_DIR, item["full"])).convert("RGB")
            cropped = im.crop((0, 0, im.width, min(im.height, 1550)))
            cropped.thumbnail((w_cell - 16, h_cell - 40))
            canvas.paste(cropped, (x0 + 8, y0 + 32))
            draw.rectangle([x0, y0, x0 + w_cell, y0 + 28], fill=(35, 35, 45))
            draw.text((x0 + 10, y0 + 8), f"{item['slug']} ({im.width}x{im.height})", fill=(255, 255, 255))
        canvas.save(out_path, "JPEG", quality=84)

    def make_strip(batch, out_path):
        if not batch: return
        w_col, h_max = 200, 1600
        canvas = Image.new("RGB", (len(batch) * w_col, h_max + 36), (18, 18, 22))
        draw = ImageDraw.Draw(canvas)
        for i, item in enumerate(batch):
            x0 = i * w_col
            im = Image.open(os.path.join(BASE_DIR, item["full"])).convert("RGB")
            tw = w_col - 10
            th = int(im.height * (tw / im.width))
            im_r = im.resize((tw, th), Image.Resampling.LANCZOS)
            if th > h_max:
                im_r = im_r.crop((0, 0, tw, h_max))
            canvas.paste(im_r, (x0 + 5, 32))
            draw.rectangle([x0, 0, x0 + w_col, 28], fill=(35, 35, 48))
            draw.text((x0 + 6, 8), item["slug"].split("_", 1)[-1], fill=(255, 255, 255))
        canvas.save(out_path, "JPEG", quality=80)

    mid = (len(items) + 1) // 2
    p1 = os.path.join(DEBUG_DIR, f"{prefix}_hero_1.jpg")
    p2 = os.path.join(DEBUG_DIR, f"{prefix}_hero_2.jpg")
    s1 = os.path.join(DEBUG_DIR, f"{prefix}_strip_1.jpg")
    s2 = os.path.join(DEBUG_DIR, f"{prefix}_strip_2.jpg")
    make_hero(items[:mid], p1)
    make_hero(items[mid:], p2)
    make_strip(items[:mid], s1)
    make_strip(items[mid:], s2)
    print(f"[+] Contact sheets ready:\n  {p1}\n  {p2}\n  {s1}\n  {s2}", flush=True)


def run_capture(config_path, max_workers=3, max_capture=26):
    from capture_engine import verify_url_health
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    industry = cfg["industry"]
    industry_name = cfg["industry_name"]
    prefix = cfg["prefix"]
    pool = cfg["pool"]

    print(f"=== HEALTH CHECK ({len(pool)} sites) for {industry} ===", flush=True)
    def check_site(s):
        # If already captured on disk, skip network health check
        slug = s["slug"]
        if all(os.path.exists(p) for p in [
            os.path.join(ANH_DIR, f"{slug}.png"),
            os.path.join(WEBP_DIR, f"{slug}_full.webp"),
            os.path.join(WEBP_DIR, f"{slug}_thumb.webp"),
            os.path.join(WEBP_DIR, f"{slug}_fb.png"),
        ]):
            return (s, True, "Cached on disk")
        ok, reason, final_url, title = verify_url_health(s["url"], timeout=10)
        return (s, ok, reason)

    healthy_pool = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = {ex.submit(check_site, s): s for s in pool}
        results_map = {}
        for fut in as_completed(futures, timeout=45):
            s = futures[fut]
            try:
                _, ok, reason = fut.result(timeout=15)
            except Exception as e:
                ok, reason = False, f"Timeout/Err: {str(e)[:40]}"
            results_map[s["slug"]] = (ok, reason)
            st = "OK  " if ok else "FAIL"
            print(f"  [{st}] {s['slug']:22s} | {s['url']:40s} | {reason[:40]}", flush=True)

    for s in pool:
        ok, _ = results_map.get(s["slug"], (False, "timeout"))
        if ok:
            healthy_pool.append(s)

    to_capture = healthy_pool[:max_capture]
    print(f"\n=== CAPTURING {len(to_capture)}/{len(healthy_pool)} HEALTHY SITES (workers={max_workers}, hard_timeout=75s) ===", flush=True)

    passed_map = {}
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = {ex.submit(run_single_with_hard_timeout, s, industry, industry_name, 75): s for s in to_capture}
        for fut in as_completed(futs):
            ok, site, msg = fut.result()
            tag = "PASS" if ok else "FAIL"
            print(f"  [{tag}] {site['slug']:22s} | {site['domain']:28s} | {msg}", flush=True)
            if ok:
                passed_map[site["slug"]] = site

    # Keep original config order
    passed = [passed_map[s["slug"]] for s in to_capture if s["slug"] in passed_map]

    audit_path = os.path.join(TEMP_DIR, f"{prefix}_pool_audit.json")
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(passed, f, ensure_ascii=False, indent=2)

    print(f"\n=== SUMMARY {industry}: {len(passed)}/{len(to_capture)} PASSED ===", flush=True)
    make_contact_sheets(passed, prefix)


def patch_build_multi_staging(industry, tab_emoji, tab_label, badge_id, topic_full_name, total_count, topic_count=30):
    with open(BUILD_SCRIPT, "r", encoding="utf-8") as f:
        code = f.read()

    # Check if build_multi_staging.py stores template as a single-line escaped Python string
    is_escaped = "template = '<!DOCTYPE html>\\n" in code
    nl = "\\n" if is_escaped else "\n"
    q = "\\'" if is_escaped else "'"

    if f'data-industry="{industry}"' not in code:
        code = re.sub(r'(<button class="staging-tab-btn) active(" data-industry=")', r'\1\2', code)
        all_marker = f'<button class="staging-tab-btn" data-industry="all" onclick="filterStagingTopic({q}all{q})">'
        idx_all = code.find(all_marker)
        if idx_all != -1:
            end_btn = code.find("</button>", idx_all)
            if end_btn != -1:
                insert_pos = end_btn + len("</button>")
                new_tab = (
                    f'{nl}      <button class="staging-tab-btn active" data-industry="{industry}" onclick="filterStagingTopic({q}{industry}{q})">{nl}'
                    f'        <span>{tab_emoji}</span> {tab_label} <span class="tab-badge" id="{badge_id}">{topic_count}</span>{nl}'
                    f'      </button>'
                )
                code = code[:insert_pos] + new_tab + code[insert_pos:]

        esc_q = re.escape(q)
        code = re.sub(
            rf"let currentTopic = {esc_q}[^{esc_q}]+{esc_q};",
            lambda _: f"let currentTopic = {q}{industry}{q};",
            code,
            count=1,
        )
        code = re.sub(
            rf"const indParam = params\.get\({esc_q}industry{esc_q}\) \|\| params\.get\({esc_q}topic{esc_q}\) \|\| {esc_q}[^{esc_q}]+{esc_q};",
            lambda _: f"const indParam = params.get({q}industry{q}) || params.get({q}topic{q}) || {q}{industry}{q};",
            code,
            count=1,
        )

        safe_topic_name = topic_full_name.replace("'", "")
        code = code.replace(
            "const topicMapName = {",
            f"const topicMapName = {{{nl}      {q}{industry}{q}: {q}{safe_topic_name}{q},",
            1,
        )

        badge_all_line = f"if (document.getElementById({q}badgeAll{q})) document.getElementById({q}badgeAll{q}).textContent = CANDIDATES.length;"
        new_badge_line = f"if (document.getElementById({q}{badge_id}{q})) document.getElementById({q}{badge_id}{q}).textContent = CANDIDATES.filter(c => c.industry === {q}{industry}{q}).length;"
        code = code.replace(badge_all_line, f"{badge_all_line}{nl}    {new_badge_line}", 1)

    code = re.sub(r'(<span class="tab-badge" id="badgeAll">)\d+(</span>)', rf'\g<1>{total_count}\g<2>', code, count=1)

    with open(BUILD_SCRIPT, "w", encoding="utf-8") as f:
        f.write(code)


def run_publish(config_path, selected_slugs):
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    industry = cfg["industry"]
    prefix = cfg["prefix"]
    id_prefix = cfg["id_prefix"]
    audit_path = os.path.join(TEMP_DIR, f"{prefix}_pool_audit.json")
    meta_path = os.path.join(TEMP_DIR, f"{prefix}_metadata.json")

    with open(audit_path, "r", encoding="utf-8") as f:
        pool = json.load(f)

    by_slug = {x["slug"]: x for x in pool if x.get("status") == "SUCCESS"}
    selected_items = []
    for idx, slug in enumerate(selected_slugs, 1):
        assert slug in by_slug, f"Missing slug: {slug}"
        item = dict(by_slug[slug])
        item["id"] = f"{id_prefix}{idx:02d}"
        raw_png = os.path.join(ANH_DIR, f"{slug}.png")
        full_webp = os.path.join(WEBP_DIR, f"{slug}_full.webp")
        thumb_webp = os.path.join(WEBP_DIR, f"{slug}_thumb.webp")
        fb_png = os.path.join(WEBP_DIR, f"{slug}_fb.png")
        for p_req in [raw_png, full_webp, thumb_webp, fb_png]:
            assert os.path.exists(p_req), f"Missing asset file: {p_req}"
        item["thumb_kb"] = round(os.path.getsize(thumb_webp) / 1024, 1)
        item["full_kb"] = round(os.path.getsize(full_webp) / 1024, 1)
        item["fb_kb"] = round(os.path.getsize(fb_png) / 1024, 1)
        item["size_mb"] = f"{round(os.path.getsize(raw_png) / (1024*1024), 2)} MB"
        selected_items.append(item)

    unused = set(by_slug.keys()) - set(selected_slugs)
    removed = 0
    for uslug in unused:
        for fp in [
            os.path.join(ANH_DIR, f"{uslug}.png"),
            os.path.join(WEBP_DIR, f"{uslug}_full.webp"),
            os.path.join(WEBP_DIR, f"{uslug}_thumb.webp"),
            os.path.join(WEBP_DIR, f"{uslug}_fb.png"),
        ]:
            if os.path.exists(fp):
                os.remove(fp)
                removed += 1
    print(f"[+] Cleaned {removed} files from {len(unused)} rejected candidates: {sorted(unused)}", flush=True)

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(selected_items, f, ensure_ascii=False, indent=2)

    with open(STAGING_JSON, "r", encoding="utf-8") as f:
        existing = json.load(f)

    existing_filtered = [x for x in existing if x.get("industry") != industry]
    merged = selected_items + existing_filtered

    with open(STAGING_JSON, "w", encoding="utf-8") as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)

    patch_build_multi_staging(
        industry=industry,
        tab_emoji=cfg["tab_emoji"],
        tab_label=cfg["tab_label"],
        badge_id=cfg["badge_id"],
        topic_full_name=cfg["topic_full_name"],
        total_count=len(merged),
        topic_count=len(selected_items),
    )

    res = subprocess.run([sys.executable, BUILD_SCRIPT], capture_output=True, text=True, encoding="utf-8")
    print(res.stdout, flush=True)
    if res.returncode != 0:
        print(res.stderr, flush=True)
        sys.exit(res.returncode)

    from playwright.sync_api import sync_playwright
    os.chdir(BASE_DIR)
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, format, *args): pass

    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(f"http://127.0.0.1:{port}/web_nhap_staging.html?industry={industry}", wait_until="networkidle")
        page.evaluate("""async () => {
            document.querySelectorAll('.card-thumb-img').forEach(img => { img.loading = 'eager'; });
            for (let y = 0; y <= document.body.scrollHeight; y += 600) {
                window.scrollTo(0, y);
                await new Promise(r => setTimeout(r, 80));
            }
            window.scrollTo(0, 0);
            await Promise.all(Array.from(document.querySelectorAll('.card-thumb-img')).map(img =>
                img.complete ? Promise.resolve() : new Promise(res => { img.onload = res; img.onerror = res; setTimeout(res, 2000); })
            ));
        }""")
        cards = page.locator(".staging-card").count()
        active_ind = page.locator(".staging-tab-btn.active").get_attribute("data-industry")
        broken_imgs = page.evaluate("""() => Array.from(document.querySelectorAll('.card-thumb-img')).filter(img => !img.complete || img.naturalWidth === 0).map(img => img.src)""")
        print(f"[+] Playwright Verify: Cards={cards} | Active={active_ind} | JS_Err={len(errors)} | Broken_Img={len(broken_imgs)} {broken_imgs}", flush=True)
        assert cards == len(selected_items) and active_ind == industry and len(errors) == 0 and len(broken_imgs) == 0, "Playwright verification failed!"
        b.close()
    httpd.shutdown()

    webp_pattern = f"Kho_Anh_Webp/{cfg['slug_prefix']}_*"
    cmds = [
        ["git", "add", "web_nhap_staging.html", webp_pattern, BUILD_SCRIPT, STAGING_JSON, meta_path, audit_path, config_path],
        ["git", "commit", "-m", f"feat({industry}): nạp {len(selected_items)} mẫu {cfg['tab_label']} lên Trạm Kiểm Duyệt Nháp"],
        ["git", "push", "origin", "main"],
    ]
    for cmd in cmds:
        r = subprocess.run(cmd, cwd=BASE_DIR, capture_output=True, text=True, encoding="utf-8")
        print(f"$ {' '.join(cmd[:3])} -> rc={r.returncode}", flush=True)
        if r.stdout: print(r.stdout[-400:], flush=True)
        if r.returncode != 0:
            print(r.stderr, flush=True)
            sys.exit(r.returncode)
    print(f"[DONE] Published {len(selected_items)} samples for {industry} to GitHub Pages!", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "worker_one":
        worker_one(sys.argv[2])
    elif mode == "capture":
        cfg_path = sys.argv[2]
        workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        max_cap = int(sys.argv[4]) if len(sys.argv) > 4 else 26
        run_capture(cfg_path, max_workers=workers, max_capture=max_cap)
    elif mode == "publish":
        cfg_path = sys.argv[2]
        slugs = sys.argv[3].split(",")
        run_publish(cfg_path, slugs)
