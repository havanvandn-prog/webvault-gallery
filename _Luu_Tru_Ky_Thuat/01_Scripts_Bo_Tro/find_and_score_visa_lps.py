# -*- coding: utf-8 -*-
import os, sys, json, re, time
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from bs4 import BeautifulSoup

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
}

# (region, brand, direct_or_home_url, discover_korea_subpage)
TARGETS = [
    # === VN: DEDICATED KOREA VISA SITES / LANDING PAGES ===
    ("VN", "Visa Hàn Quốc (Tự Do Travel)", "https://visahanquoc.com.vn/", False),
    ("VN", "Korea Service", "https://koreaservice.com.vn/", False),
    ("VN", "Visa Hàn", "https://visahan.vn/", False),
    ("VN", "VISANA - Visa Hàn Quốc", "https://visana.vn/dich-vu/visa-han-quoc/", True),
    ("VN", "Visa Global - Visa Hàn Quốc", "https://visaglobal.com.vn/", True),
    ("VN", "Nhị Gia - Visa Hàn Quốc", "https://nhigia.vn/", True),
    ("VN", "Visa5S - Visa Hàn Quốc", "https://visa5s.com.vn/", True),
    ("VN", "Visa Liên Đại Dương - Hàn Quốc", "https://visaliendaiduong.com/", True),
    ("VN", "VinaVisa - Visa Hàn Quốc", "https://vinavisa.vn/", True),
    ("VN", "May Travel - Visa Hàn Quốc", "https://maytravel.vn/", True),
    ("VN", "VisaOne - Visa Hàn Quốc", "https://visaone.vn/", True),
    ("VN", "Visa Phương Đông - Hàn Quốc", "https://visaphuongdong.com/", True),
    ("VN", "VisaPM - Visa Hàn Quốc", "https://visapm.com/", True),
    ("VN", "Kali Visa - Visa Hàn Quốc", "https://kalivisa.com/", True),
    ("VN", "Visa Nhanh - Visa Hàn Quốc", "https://visanhanh.com.vn/", True),
    ("VN", "Trang Visa - Visa Hàn Quốc", "https://trangvisa.com/", True),
    ("VN", "24h Visa - Visa Hàn Quốc", "https://24hvisa.com/", True),
    ("VN", "World Sun Travel - Hàn Quốc", "https://worldsuntravel.com.vn/", True),
    ("VN", "Visamon - Visa Hàn Quốc", "https://visamon.com/", True),
    ("VN", "Visa Đà Nẵng - Hàn Quốc", "https://visadanang.vn/vi", True),
    ("VN", "BestPrice - Visa Hàn Quốc", "https://www.bestprice.vn/visa/han-quoc", True),
    ("VN", "Vietnam Booking - Visa Hàn Quốc", "https://www.vietnambooking.com/visa/dich-vu-lam-visa-han-quoc.html", True),
    ("VN", "Visa Đất Việt - Hàn Quốc", "https://visadatviet.com/", True),
    ("VN", "Vietmytravel - Visa Hàn Quốc", "https://vietmytravel.com.vn/", True),

    # === INTL: DEDICATED SOUTH KOREA VISA / IMMIGRATION LANDING PAGES ===
    ("INTL", "iVisa - South Korea Visa", "https://www.ivisa.com/south-korea-visa", False),
    ("INTL", "Atlys - South Korea Visa", "https://www.atlys.com/en-VN/visa/south-korea-visa", False),
    ("INTL", "VisaHQ - South Korea Visa", "https://www.visahq.com/south-korea/", False),
    ("INTL", "Pickvisa - South Korea Visa", "https://pickvisa.com/south-korea-visa", False),
    ("INTL", "Natvisa - South Korea Visa", "https://www.natvisatravel.com/", True),
    ("INTL", "Boundless - Immigration LP", "https://www.boundless.com/", False),
    ("INTL", "Deel - Employee Immigration LP", "https://www.deel.com/hr-services/employee-immigration/", False),
    ("INTL", "Localyze - Visa & Mobility LP", "https://www.localyze.com/", False),
    ("INTL", "Envoy Global - Visa Services LP", "https://www.envoyglobal.com/", False),
    ("INTL", "SimpleCitizen - Visa LP", "https://www.simplecitizen.com/", False),
]

def fetch(url, timeout=9):
    t0 = time.time()
    r = requests.get(url, headers=HEADERS, timeout=timeout, allow_redirects=True)
    dt = round(time.time() - t0, 2)
    return r, dt

def find_korea_link(base_url, html):
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(base_url).netloc
    candidates = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("javascript:") or href.startswith("tel:") or href.startswith("mailto:"):
            continue
        full = urljoin(base_url, href)
        p = urlparse(full)
        if p.netloc != host:
            continue
        low_url = full.lower()
        low_txt = a.get_text(" ", strip=True).lower()
        score = 0
        if "han-quoc" in low_url or "south-korea" in low_url or "korea" in low_url:
            score += 5
        if "hàn quốc" in low_txt or "han quoc" in low_txt or "south korea" in low_txt:
            score += 4
        if score == 0:
            continue
        # Prefer service landing pages over blog posts / news
        if any(k in low_url for k in ["dich-vu", "visa-han-quoc", "lam-visa-han-quoc", "south-korea-visa"]):
            score += 6
        if any(k in low_txt for k in ["dịch vụ", "làm visa hàn quốc", "visa hàn quốc"]):
            score += 3
        # Penalize blog / detail articles about specific narrow topics
        if any(k in low_url for k in ["kinh-nghiem", "thu-tuc", "ho-so-xin", "tin-tuc", "blog", "tra-cuu", "k-eta", "du-hoc", "xuat-khau", "ket-hon", "5-nam", "tham-than"]):
            score -= 3
        if len(p.path.strip("/").split("/")) <= 2:
            score += 2
        candidates.append((score, full, low_txt[:50]))
    if not candidates:
        return None
    candidates.sort(key=lambda x: (-x[0], len(x[1])))
    return candidates[0][1]

def analyze_cro(html, url):
    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ", strip=True).lower()
    title = (soup.title.string.strip() if soup.title and soup.title.string else "")

    # 1. Form on page (lead capture)
    forms = soup.find_all("form")
    lead_form = False
    for f in forms:
        inputs = f.find_all(["input", "textarea", "select"])
        non_search = [i for i in inputs if (i.get("type") or "").lower() not in ("hidden", "submit", "button", "search")]
        if len(non_search) >= 2:
            lead_form = True
            break
    if not lead_form and any(k in text for k in ["đăng ký tư vấn", "nhận tư vấn miễn phí", "nhận báo giá", "apply now", "get started", "check eligibility"]):
        # Check if there are phone/email inputs outside form tags (React/LadiPage)
        inp_count = len([i for i in soup.find_all("input") if (i.get("type") or "").lower() in ("text", "tel", "email", "")])
        if inp_count >= 2:
            lead_form = True

    # 2. Pricing / Fee transparency
    has_pricing = bool(re.search(r"(bảng giá|chi phí|lệ phí|phí dịch vụ|\b\d[\d\.,]{4,}\s*(đ|vnđ|vnd)|\$\d+|usd|pricing|fee)", text))

    # 3. Process steps
    has_process = bool(re.search(r"(quy trình|bước 1|bước 2|step 1|how it works|4 bước|3 bước|5 bước)", text))

    # 4. Trust / Social proof
    has_trust = bool(re.search(r"(tỷ lệ đậu|tỉ lệ đậu|98%|99%|98\.|99\.|khách hàng đánh giá|cảm nhận khách hàng|hơn \d+\s*năm|trustpilot|reviews|rating|đã đậu|kết quả visa)", text))

    # 5. FAQ
    has_faq = bool(re.search(r"(câu hỏi thường gặp|giải đáp thắc mắc|frequently asked|faq)", text))

    # 6. Quick contact / CTA (Hotline / Zalo / Apply)
    has_contact_cta = bool(re.search(r"(zalo|hotline|tel:|tư vấn ngay|đăng ký ngay|apply now|book a demo|start application)", html.lower()))

    # 7. Visa types / Checklist
    has_visa_types = bool(re.search(r"(visa du lịch|visa công tác|visa thăm thân|visa 5 năm|c-3-9|tourist visa|business visa|e-visa|k-eta|hồ sơ cần)", text))

    cro_flags = {
        "form": lead_form,
        "pricing": has_pricing,
        "process": has_process,
        "trust": has_trust,
        "faq": has_faq,
        "cta": has_contact_cta,
        "visa_types": has_visa_types,
    }
    cro_score = (
        (25 if lead_form else 0) +
        (15 if has_pricing else 0) +
        (15 if has_process else 0) +
        (15 if has_trust else 0) +
        (10 if has_faq else 0) +
        (10 if has_contact_cta else 0) +
        (10 if has_visa_types else 0)
    )
    return {
        "title": title[:80],
        "cro_score": cro_score,
        "cro": cro_flags,
        "word_count": len(text.split()),
    }

def process_one(item):
    region, brand, url, discover = item
    try:
        r, dt = fetch(url)
        if r.status_code != 200:
            return {"region": region, "brand": brand, "url": url, "ok": False, "err": f"HTTP {r.status_code}"}
        final_url = r.url
        html = r.text
        # If discover=True and we are on homepage (path is / or /vi), try to find dedicated Korea visa page
        path = urlparse(final_url).path.strip("/")
        if discover and path in ("", "vi", "en"):
            sub = find_korea_link(final_url, html)
            if sub and sub != final_url:
                try:
                    r2, dt2 = fetch(sub)
                    if r2.status_code == 200 and len(r2.text) > 5000:
                        final_url = r2.url
                        html = r2.text
                        dt = dt2
                except Exception:
                    pass
        info = analyze_cro(html, final_url)
        return {
            "region": region,
            "brand": brand,
            "url": final_url,
            "ok": True,
            "load_s": dt,
            **info,
        }
    except Exception as e:
        return {"region": region, "brand": brand, "url": url, "ok": False, "err": str(e)[:60]}

results = []
with ThreadPoolExecutor(max_workers=16) as ex:
    futs = [ex.submit(process_one, t) for t in TARGETS]
    for fut in as_completed(futs):
        results.append(fut.result())

results.sort(key=lambda x: (x["region"] != "VN", not x["ok"], -x.get("cro_score", 0), x.get("load_s", 99)))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "audit_visa_han_quoc_lp_cro.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

for reg in ["VN", "INTL"]:
    sub = [r for r in results if r["region"] == reg]
    print(f"\n=== {reg} LANDING PAGES ({sum(1 for x in sub if x['ok'])}/{len(sub)} OK) ===")
    for r in sub:
        if not r["ok"]:
            print(f"  [FAIL] {r['brand']:30s} | {r['err']} | {r['url']}")
        else:
            c = r["cro"]
            tags = [k for k, v in c.items() if v]
            print(f"  [CRO {r['cro_score']:3d}] {r['load_s']:4.1f}s | {r['brand']:30s} | {','.join(tags):42s} | {r['url']}")
