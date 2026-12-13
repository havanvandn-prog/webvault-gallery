# -*- coding: utf-8 -*-
import os
import sys
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
HTML_PATH = os.path.join(BASE_DIR, "index.html")
SHOT_DIR = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "02_Screenshots_Debug_Va_Khao_Sat")
os.makedirs(SHOT_DIR, exist_ok=True)

FILE_URL = "file:///" + HTML_PATH.replace("\\", "/").replace(" ", "%20")


def get_ids(page, selector):
    return page.locator(selector).evaluate_all("els => els.map(e => e.id)")


def run_tests():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
        page.goto(FILE_URL, wait_until="domcontentloaded")
        page.wait_for_timeout(400)

        total_cards = page.locator("#cardsGrid .website-card").count()
        print(f"[TEST 0] Initial load cards: {total_cards}")
        assert total_cards == 124, f"Expected 124 initial cards, got {total_cards}"

        # Test 1: "photo" -> ONLY Hasselblad (card-43) in direct, NO gaming gear GG*
        page.fill("#searchInput", "photo")
        page.wait_for_timeout(180)
        direct_photo = get_ids(page, "#cardsGrid .website-card")
        related_photo = get_ids(page, "#relatedCardsGrid .website-card")
        banner_photo = page.locator("#searchContextBanner").text_content().strip()
        print(f"[TEST 1] 'photo': direct={direct_photo}, related={len(related_photo)}, banner={banner_photo}")
        assert direct_photo == ["card-43"], f"Expected only ['card-43'] for 'photo', got {direct_photo}"
        assert len(related_photo) > 0, "Expected related suggestions for 'photo'"
        page.screenshot(path=os.path.join(SHOT_DIR, "verify_v2_photo_desktop.png"))

        # Test 2: "photography", "camera", "máy ảnh", "photog" (prefix)
        for q in ["photography", "camera", "máy ảnh", "photog"]:
            page.fill("#searchInput", q)
            page.wait_for_timeout(120)
            d = get_ids(page, "#cardsGrid .website-card")
            gaming_leaks = [x for x in d if x.startswith("card-GG")]
            print(f"[TEST 2] '{q}': direct={d}, gaming_leaks={gaming_leaks}")
            assert "card-43" in d, f"Expected card-43 in direct for '{q}', got {d}"
            assert not gaming_leaks, f"Gaming gear leaked into '{q}': {gaming_leaks}"

        # Test 3: Typo rescue -> "haselblad", "mercedez", "logictic"
        for typo, expect_id in [("haselblad", "card-43"), ("mercedez", "card-56"), ("logictic", "card-64")]:
            page.fill("#searchInput", typo)
            page.wait_for_timeout(150)
            d = get_ids(page, "#cardsGrid .website-card")
            banner = page.locator("#searchContextBanner").text_content().strip()
            print(f"[TEST 3] Typo '{typo}': count={len(d)}, has_{expect_id}={expect_id in d}, banner={banner}")
            assert expect_id in d, f"Typo '{typo}' failed to find {expect_id}. Got {d[:5]}"

        # Test 4: Style search -> "minimalist" and "dark mode"
        page.fill("#searchInput", "minimalist")
        page.wait_for_timeout(150)
        d_min = get_ids(page, "#cardsGrid .website-card")
        print(f"[TEST 4a] 'minimalist': count={len(d_min)}, sample={d_min[:6]}")
        assert "card-43" in d_min and len(d_min) >= 5, f"Expected >=5 minimalist incl card-43, got {d_min}"

        page.fill("#searchInput", "dark mode")
        page.wait_for_timeout(150)
        d_dark = get_ids(page, "#cardsGrid .website-card")
        print(f"[TEST 4b] 'dark mode': count={len(d_dark)}, sample={d_dark[:6]}")
        assert "card-01" in d_dark and len(d_dark) >= 5, f"Expected >=5 dark mode incl card-01, got {d_dark}"

        # Test 5: Compound qualifier refinement -> "sự kiện dark mode"
        page.fill("#searchInput", "sự kiện dark mode")
        page.wait_for_timeout(150)
        d_comp = get_ids(page, "#cardsGrid .website-card")
        r_comp = get_ids(page, "#relatedCardsGrid .website-card")
        print(f"[TEST 5] 'sự kiện dark mode': direct={d_comp}, related={len(r_comp)}")
        assert "card-01" in d_comp and len(d_comp) < 20, f"Expected refined compound list, got {d_comp}"

        # Test 6: Unrepresented niche -> "nha khoa"
        page.fill("#searchInput", "nha khoa")
        page.wait_for_timeout(150)
        d_nk = get_ids(page, "#cardsGrid .website-card")
        r_nk = get_ids(page, "#relatedCardsGrid .website-card")
        print(f"[TEST 6] 'nha khoa': direct={d_nk}, related={r_nk[:5]}")
        assert len(d_nk) == 0, f"Expected 0 direct for 'nha khoa', got {d_nk}"
        assert "card-84" in r_nk, f"Expected card-84 in related for 'nha khoa', got {r_nk}"

        # Test 7: Existing categories preserved -> "đồ ăn", "bất động sản", "tai khoan ai" (GamsGo #124)
        page.fill("#searchInput", "đồ ăn")
        page.wait_for_timeout(120)
        d_food = get_ids(page, "#cardsGrid .website-card")
        print(f"[TEST 7a] 'đồ ăn': count={len(d_food)}, has_61={'card-61' in d_food}, has_110={'card-110' in d_food}")
        assert "card-61" in d_food and "card-110" in d_food

        page.fill("#searchInput", "bất động sản")
        page.wait_for_timeout(120)
        d_bds = get_ids(page, "#cardsGrid .website-card")
        print(f"[TEST 7b] 'bất động sản': direct={d_bds}")
        assert "card-120" in d_bds

        page.fill("#searchInput", "tai khoan ai")
        page.wait_for_timeout(120)
        d_ai = get_ids(page, "#cardsGrid .website-card")
        print(f"[TEST 7c] 'tai khoan ai': direct={d_ai}")
        assert "card-124" in d_ai, f"Expected GamsGo (card-124) for 'tai khoan ai', got {d_ai}"

        # Test 8: Clear search restores 124
        page.click("#searchClearBtn")
        page.wait_for_timeout(150)
        restored = page.locator("#cardsGrid .website-card").count()
        print(f"[TEST 8] After clear: {restored}")
        assert restored == 124

        # Test 9: Mobile 390px overflow check
        m_page = browser.new_page(viewport={"width": 390, "height": 844})
        m_page.on("pageerror", lambda err: errors.append(f"MOBILE PAGEERROR: {err}"))
        m_page.goto(FILE_URL, wait_until="domcontentloaded")
        m_page.wait_for_timeout(350)
        m_page.fill("#searchInput", "photo")
        m_page.wait_for_timeout(200)
        overflow = m_page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        sw = m_page.evaluate("document.documentElement.scrollWidth")
        iw = m_page.evaluate("window.innerWidth")
        print(f"[TEST 9] Mobile 390px 'photo': overflow={overflow} ({sw}/{iw})")
        assert not overflow, f"Mobile overflow: {sw} > {iw}"
        m_page.screenshot(path=os.path.join(SHOT_DIR, "verify_v2_photo_mobile.png"))

        browser.close()

    assert len(errors) == 0, f"JS errors found: {errors}"
    print("[ALL TESTS PASSED] 100% Smart Search V2 Playwright assertions passed with 0 JS errors!")


if __name__ == "__main__":
    run_tests()
