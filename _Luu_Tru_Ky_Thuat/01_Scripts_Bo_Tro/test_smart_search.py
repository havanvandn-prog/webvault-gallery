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


def run_tests():
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        # 1. Desktop 1440x900
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
        page.goto(FILE_URL, wait_until="domcontentloaded")
        page.wait_for_timeout(400)

        total_cards = page.locator("#cardsGrid .website-card").count()
        print(f"[TEST 0] Initial load cards: {total_cards}")
        assert total_cards == 122, f"Expected 122 initial cards, got {total_cards}"

        # Test 1: Search "đồ ăn" -> Roll Mi, Hủ Tiếu Hồng Phát, Cafe & Bánh Mì in direct + related below
        page.fill("#searchInput", "đồ ăn")
        page.wait_for_timeout(200)
        direct_ids = page.locator("#cardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        related_ids = page.locator("#relatedCardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        copy_count_h = page.locator("#copyAllCountHeader").text_content()
        print(f"[TEST 1] Search 'đồ ăn': direct={len(direct_ids)} {direct_ids}, related={len(related_ids)} {related_ids[:5]}, copyAllHeader={copy_count_h}")
        assert "card-61" in direct_ids, "Roll Mi (card-61) MUST appear in direct results for 'đồ ăn'"
        assert "card-110" in direct_ids, "Hủ Tiếu Hồng Phát (card-110) MUST appear in direct results for 'đồ ăn'"
        assert len(related_ids) > 0, "Related suggestions MUST appear below for 'đồ ăn'"
        assert int(copy_count_h) == len(direct_ids), "Copy All Link count must match direct results only"
        page.screenshot(path=os.path.join(SHOT_DIR, "verify_smart_search_do_an.png"))

        # Test 2: Accentless "do an" while locked in 'thiet-bi-giao-duc' sidebar category
        page.evaluate("setIndustry('thiet-bi-giao-duc', document.querySelector(\".nav-item[onclick*='thiet-bi-giao-duc']\"))")
        page.wait_for_timeout(150)
        page.fill("#searchInput", "do an")
        page.wait_for_timeout(200)
        direct_ids_2 = page.locator("#cardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        banner_txt = page.locator("#searchContextBanner").text_content()
        print(f"[TEST 2] Sidebar='thiet-bi-giao-duc' + search 'do an': direct={len(direct_ids_2)}, banner={banner_txt.strip()[:80]}")
        assert "card-61" in direct_ids_2, "Auto-unlock must still find Roll Mi when sidebar is on another industry"

        # Reset industry to 'all'
        page.evaluate("""() => {
            const el = document.querySelector(".nav-item");
            setIndustry('all', el);
        }""")
        page.wait_for_timeout(150)

        # Test 3: Search unrepresented niche "nha khoa" -> 0 pure dental, related shows Pet24h & Wellness Spa
        page.fill("#searchInput", "nha khoa")
        page.wait_for_timeout(200)
        direct_cards_3 = page.locator("#cardsGrid .website-card").count()
        related_ids_3 = page.locator("#relatedCardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        print(f"[TEST 3] Search 'nha khoa': direct_cards={direct_cards_3}, related={len(related_ids_3)} {related_ids_3[:5]}")
        assert direct_cards_3 == 0, "No pure dental clinic yet"
        assert "card-84" in related_ids_3, "Pet24h (card-84) MUST be suggested as clinic/booking related match for 'nha khoa'"
        page.screenshot(path=os.path.join(SHOT_DIR, "verify_smart_search_nha_khoa.png"))

        # Test 4: Search "bất động sản" -> Hoàng Dương Land (120) direct + Nội thất/Xây dựng related
        page.fill("#searchInput", "bất động sản")
        page.wait_for_timeout(200)
        direct_ids_4 = page.locator("#cardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        related_ids_4 = page.locator("#relatedCardsGrid .website-card").evaluate_all("els => els.map(e => e.id)")
        print(f"[TEST 4] Search 'bất động sản': direct={direct_ids_4}, related={len(related_ids_4)} {related_ids_4[:5]}")
        assert "card-120" in direct_ids_4, "Hoàng Dương Land (card-120) MUST be in direct results for 'bất động sản'"
        assert len(related_ids_4) > 0, "Related architecture/construction should appear for 'bất động sản'"

        # Test 5: Quick chip click & clearSearch() restores 122 items
        page.click(".quick-chip[data-query='xe hơi']")
        page.wait_for_timeout(200)
        car_count = page.locator("#cardsGrid .website-card").count()
        print(f"[TEST 5] Quick chip 'xe hơi': direct_cards={car_count}")
        assert car_count >= 15, f"Expected >= 15 car websites, got {car_count}"

        page.click("#searchClearBtn")
        page.wait_for_timeout(200)
        restored_count = page.locator("#cardsGrid .website-card").count()
        related_visible = page.locator("#relatedSectionWrap").is_visible()
        print(f"[TEST 6] After clearSearch: cards={restored_count}, related_visible={related_visible}")
        assert restored_count == 122, f"Expected 122 restored cards, got {restored_count}"
        assert not related_visible, "Related section must hide when search is cleared"

        # 2. Mobile 390x844 responsive & overflow check
        m_page = browser.new_page(viewport={"width": 390, "height": 844})
        m_page.on("pageerror", lambda err: errors.append(f"MOBILE PAGEERROR: {err}"))
        m_page.goto(FILE_URL, wait_until="domcontentloaded")
        m_page.wait_for_timeout(400)
        m_page.fill("#searchInput", "đồ ăn")
        m_page.wait_for_timeout(250)
        overflow = m_page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
        scroll_w = m_page.evaluate("document.documentElement.scrollWidth")
        inner_w = m_page.evaluate("window.innerWidth")
        print(f"[TEST 7] Mobile 390px overflow={overflow} (scrollWidth={scroll_w}, innerWidth={inner_w})")
        assert not overflow, f"Mobile horizontal overflow detected: {scroll_w} > {inner_w}"
        m_page.screenshot(path=os.path.join(SHOT_DIR, "verify_smart_search_mobile.png"))

        browser.close()

    assert len(errors) == 0, f"JS errors found: {errors}"
    print("[ALL TESTS PASSED] 7/7 Playwright assertions succeeded with 0 JS errors.")


if __name__ == "__main__":
    run_tests()
