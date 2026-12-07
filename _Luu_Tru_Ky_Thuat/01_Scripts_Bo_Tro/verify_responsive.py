import functools
import http.server
import json
import socketserver
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"d:\AI Agent\Website\Tìm mẫu website")
OUT_DIR = ROOT / "_Luu_Tru_Ky_Thuat" / "05_Bao_Cao_Audit_He_Thong"
AFTER_DIR = OUT_DIR / "after"
AFTER_DIR.mkdir(parents=True, exist_ok=True)

VIEWPORTS = [
    ("1440x900", 1440, 900),
    ("1280x800", 1280, 800),
    ("1024x768", 1024, 768),
    ("768x1024", 768, 1024),
    ("430x932", 430, 932),
    ("390x844", 390, 844),
    ("375x812", 375, 812),
    ("360x800", 360, 800),
]


def start_server():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    handler.log_message = lambda *args, **kwargs: None
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


AUDIT_JS = """
() => {
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  const docScrollW = document.documentElement.scrollWidth;
  const bodyScrollW = document.body.scrollWidth;
  const overflowX = Math.max(docScrollW, bodyScrollW) > vw;

  const overflowingElements = [];
  const wrappedButtons = [];
  const smallTouchTargets = [];
  const inputIssues = [];

  const isVisible = (el) => {
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };

  document.querySelectorAll('*').forEach(el => {
    if (!isVisible(el)) return;
    const r = el.getBoundingClientRect();
    if (el.classList.contains('floating-pitch-bar') && !el.classList.contains('show')) return;
    if (el.classList.contains('toast') && !el.classList.contains('show')) return;
    if (el.closest('.lightbox-modal') && !el.closest('.lightbox-modal').classList.contains('active')) return;
    if (el.classList.contains('sidebar') && !el.classList.contains('mobile-open') && vw <= 860) return;
    if (el.closest('.sidebar') && !el.closest('.sidebar').classList.contains('mobile-open') && vw <= 860) return;
    if (el.classList.contains('card-thumb-img')) return;

    if (r.right > vw + 2 || r.left < -2) {
      overflowingElements.push({
        tag: el.tagName.toLowerCase(),
        cls: el.className.toString().slice(0, 60),
        id: el.id || '',
        left: Math.round(r.left),
        right: Math.round(r.right),
        vw
      });
    }
  });

  document.querySelectorAll('button, a.btn, a.btn-action, input, .nav-item, .staging-tab-btn').forEach(el => {
    if (!isVisible(el)) return;
    if (el.closest('.lightbox-modal') && !el.closest('.lightbox-modal').classList.contains('active')) return;
    if (el.closest('.sidebar') && !el.closest('.sidebar').classList.contains('mobile-open') && vw <= 860) return;
    const r = el.getBoundingClientRect();
    const st = getComputedStyle(el);
    const lh = parseFloat(st.lineHeight) || parseFloat(st.fontSize) * 1.4;
    if ((el.tagName === 'BUTTON' || el.classList.contains('btn') || el.classList.contains('btn-action')) && r.height > lh * 2.1 + parseFloat(st.paddingTop) + parseFloat(st.paddingBottom)) {
      wrappedButtons.push({
        text: el.innerText.trim().slice(0, 40),
        cls: el.className.toString().slice(0, 50),
        height: Math.round(r.height),
        width: Math.round(r.width)
      });
    }
    if (vw <= 860 && el.type !== 'checkbox') {
      if (r.height < 38 || r.width < 32) {
        smallTouchTargets.push({
          tag: el.tagName.toLowerCase(),
          text: (el.innerText || el.title || el.placeholder || '').trim().slice(0, 30),
          cls: el.className.toString().slice(0, 40),
          w: Math.round(r.width),
          h: Math.round(r.height)
        });
      }
    }
    if (el.tagName === 'INPUT' && el.type !== 'checkbox' && vw <= 860) {
      const fs = parseFloat(st.fontSize);
      if (fs < 16) {
        inputIssues.push({ issue: 'input-font-lt-16px', id: el.id, fontSize: fs });
      }
    }
  });

  const grid = document.getElementById('cardsGrid');
  let gridCols = 0;
  let cardWidths = [];
  if (grid) {
    const cards = Array.from(grid.children).filter(c => isVisible(c));
    if (cards.length > 0) {
      const firstTop = Math.round(cards[0].getBoundingClientRect().top);
      gridCols = cards.filter(c => Math.abs(Math.round(c.getBoundingClientRect().top) - firstTop) < 5).length;
      cardWidths = cards.slice(0, 3).map(c => Math.round(c.getBoundingClientRect().width));
    }
  }

  const header = document.querySelector('.top-header, .staging-header');
  const headerH = header ? Math.round(header.getBoundingClientRect().height) : 0;

  return {
    vw, vh, docScrollW, bodyScrollW, overflowX,
    overflowingCount: overflowingElements.length,
    overflowingSample: overflowingElements.slice(0, 8),
    wrappedButtons: wrappedButtons.slice(0, 10),
    smallTouchTargetsCount: smallTouchTargets.length,
    smallTouchTargetsSample: smallTouchTargets.slice(0, 10),
    inputIssues,
    gridCols,
    cardWidths,
    headerH
  };
}
"""


def audit_page(page, url, name):
    results = {}
    for label, w, h in VIEWPORTS:
        page.set_viewport_size({"width": w, "height": h})
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(400)
        res = page.evaluate(AUDIT_JS)

        if label in ("1440x900", "1024x768", "768x1024", "390x844", "360x800"):
            page.screenshot(path=str(AFTER_DIR / f"{name}_{label}.png"))

        first_card_btn = page.locator(".btn-view-full, .card-thumbnail-box").first
        lb_res = {}
        if first_card_btn.count() > 0:
            first_card_btn.click()
            page.wait_for_timeout(350)
            lb_res = page.evaluate(AUDIT_JS)
            if label in ("1440x900", "768x1024", "360x800"):
                page.screenshot(path=str(AFTER_DIR / f"{name}_{label}_lightbox.png"))
            close_btn = page.locator("#lightboxModal button:has-text('Đóng')").first
            if close_btn.count() > 0:
                close_btn.click()
                page.wait_for_timeout(200)

        results[label] = {
            "main": res,
            "lightbox": {
                "overflowX": lb_res.get("overflowX"),
                "overflowingSample": lb_res.get("overflowingSample", []),
                "wrappedButtons": lb_res.get("wrappedButtons", []),
                "smallTouchTargetsSample": lb_res.get("smallTouchTargetsSample", [])[:6],
            },
        }
    return results


def test_interactions(page, base):
    interactions = {}
    # 1. Index mobile drawer & floating pitch bar at 360x800
    page.set_viewport_size({"width": 360, "height": 800})
    page.goto(f"{base}/index.html", wait_until="domcontentloaded")
    page.wait_for_timeout(300)
    page.click("#mobileMenuBtn")
    page.wait_for_timeout(300)
    page.screenshot(path=str(AFTER_DIR / "index_360x800_drawer.png"))
    drawer_open = page.locator("#sidebar.mobile-open").count() == 1
    page.locator(".sidebar .nav-item", has_text="Sự Kiện & Activation").click()
    page.wait_for_timeout(300)
    drawer_closed_after_select = page.locator("#sidebar.mobile-open").count() == 0
    active_label = page.locator("#mobileActiveIndustry").inner_text()
    # Select checkbox for pitch bar
    page.locator(".pitch-checkbox").first.click()
    page.wait_for_timeout(300)
    pitch_audit = page.evaluate(AUDIT_JS)
    page.screenshot(path=str(AFTER_DIR / "index_360x800_pitchbar.png"))
    interactions["index_mobile"] = {
        "drawer_open": drawer_open,
        "drawer_closed_after_select": drawer_closed_after_select,
        "active_label": active_label,
        "pitch_overflowX": pitch_audit["overflowX"],
        "pitch_overflowingCount": pitch_audit["overflowingCount"],
        "pitch_wrappedButtons": pitch_audit["wrappedButtons"],
    }

    # 2. Staging mobile sidebar toggle at 360x800
    page.goto(f"{base}/web_nhap_staging.html", wait_until="domcontentloaded")
    page.wait_for_timeout(300)
    collapsed_initial = page.locator("#stagingShell.sidebar-collapsed").count() == 1
    page.click("#btnToggleSidebar")
    page.wait_for_timeout(250)
    opened_after_click = page.locator("#stagingShell.sidebar-collapsed").count() == 0
    open_audit = page.evaluate(AUDIT_JS)
    page.screenshot(path=str(AFTER_DIR / "staging_360x800_sidebar_open.png"))
    page.locator(".staging-tab-btn[data-industry='phan-mem-saas']").click()
    page.wait_for_timeout(250)
    collapsed_after_pick = page.locator("#stagingShell.sidebar-collapsed").count() == 1
    interactions["staging_mobile"] = {
        "collapsed_initial": collapsed_initial,
        "opened_after_click": opened_after_click,
        "open_overflowX": open_audit["overflowX"],
        "open_overflowingCount": open_audit["overflowingCount"],
        "collapsed_after_pick": collapsed_after_pick,
    }
    return interactions


def main():
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}"
    report = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context()
        page = context.new_page()
        report["index"] = audit_page(page, f"{base}/index.html", "index")
        report["staging"] = audit_page(page, f"{base}/web_nhap_staging.html", "staging")
        report["interactions"] = test_interactions(page, base)
        browser.close()
    httpd.shutdown()

    out_json = OUT_DIR / "audit_after.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Verify complete -> {out_json}")


if __name__ == "__main__":
    main()
