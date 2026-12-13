# -*- coding: utf-8 -*-
"""
Upgrade WebVault index.html to Smart Search V2 (Tier 1 Zero-Latency Client-Side Engine):
1. Enriches 100% of WEBSITES_DATA (all 123 items) with curated bilingual VN/EN search_tags.
2. Upgrades SMART_NICHE_GRAPH to 20 isolated micro-niches (isolating camera-photo from gaming-tech,
   study-immigration from school hardware, manufacturing-b2b / agri-export / logistics-shipping, etc.).
3. Adds Bilingual Style & Website Format facets (minimalist, luxury, dark-mode, landing-page, ecommerce, corporate-b2b).
4. Adds Damerau-Levenshtein Fuzzy Typo Rescue + Prefix Matching + Smart Compound Qualifier Filtering.
"""
import json
import os
import re
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
INDEX_PATH = os.path.join(BASE_DIR, "index.html")

# 1. Industry-level baseline bilingual keywords (applied cleanly per industry)
INDUSTRY_BASE_TAGS = {
    "ban-may-anh": (
        "may anh may chup anh may chup hinh nhiep anh chup anh chup hinh "
        "camera cameras digital camera photo photos photography photographer photoshoot "
        "studio lens lenses ong kinh quang hoc optics mirrorless medium format "
        "thiet bi nhiep anh thiet bi quay chup"
    ),
    "gaming-gear-ban-phim-chuot": (
        "gaming gaming gear gear esports ban phim ban phim co keyboard mechanical keyboard "
        "chuot chuot gaming mouse mice mousepad lot chuot phu kien may tinh phu kien cong nghe "
        "pc computer tech cong nghe desk setup shop cua hang ecommerce tmdt ban hang"
    ),
    "su-kien": (
        "su kien to chuc su kien event events event agency activation brand activation "
        "experiential truyen thong hoi nghi hoi thao conference mice gala gala dinner "
        "year end party yep tat nien khai truong khanh thanh san khau am thanh anh sang b2b"
    ),
    "du-lich": (
        "du lich travel tour tours tourism trip holiday vacation lu hanh "
        "travel agency dat tour booking kham pha diem den"
    ),
    "du-hoc-dinh-cu-my": (
        "tu van quoc te visa ho so leadgen dat lich tu van"
    ),
    "mua-ban-oto-cu": (
        "o to oto xe hoi car cars auto automotive used car xe cu xe luot "
        "mua ban xe showroom xe dinh gia xe sedan suv"
    ),
    "landing-page-oto-mercedes": (
        "landing page trang dich ladipage o to oto xe hoi xe sang luxury car "
        "mercedes mercedes benz showroom xe bao gia xe lai thu test drive tra gop "
        "form thu lead leadgen google ads cro"
    ),
    "oto-xe-sang-lexus": (
        "o to oto xe hoi xe sang luxury car supercar auto automotive "
        "digital showroom lai thu test drive configurator flagship sang trong"
    ),
    "cafe-va-banh-mi": (
        "do an an uong am thuc fnb food restaurant quan an cafe ca phe coffee "
        "banh mi sandwich bakery tiem banh thuc don menu do uong"
    ),
    "noi-that": (
        "noi that furniture interior interior design kien truc architecture "
        "thiet ke noi that thi cong noi that khong gian song nha o can ho apartment biet thu villa"
    ),
    "xay-dung": (
        "xay dung construction contractor architecture thi cong cong trinh "
        "nha thau kien truc b2b ho so nang luc"
    ),
    "logistics-xnk": (
        "xuat nhap khau xnk import export quoc te global b2b doanh nghiep"
    ),
    "khach-san": (
        "khach san hotel hotels hospitality resort resorts nghi duong staycation "
        "dat phong booking du lich travel luxury"
    ),
    "thiet-bi-giao-duc": (
        "thiet bi giao duc giao duc education edtech truong hoc school classroom lop hoc "
        "day hoc b2b catalog"
    ),
    "thuc-pham-si-b2b": (
        "thuc pham si ban si wholesale wholesale food grocery dat hang si nguon hang si "
        "b2b ecommerce tmdt b2b kho hang nhap si ma vach barcode do kho gia vi"
    ),
    "tai-khoan-so": (
        "tai khoan so mua tai khoan ban tai khoan shop tai khoan tai khoan ai "
        "goi dang ky subscription digital marketplace san pham so tai khoan premium "
        "ban quyen chatgpt claude midjourney netflix youtube premium spotify canva"
    ),
}

# 2. Sub-tag bilingual keywords
SUBTAG_EXTRA = {
    "dinh-cu-eb5": "dinh cu dinh cu my immigration di tru dau tu dinh cu eb5 eb3 the xanh green card quoc tich canada chau au",
    "du-hoc-my": "du hoc du hoc my study abroad hoc bong scholarship ivy league dai hoc my giao duc truong hoc",
    "logistics-vn": "logistics van tai van chuyen giao nhan shipping freight forwarder cargo kho van warehouse hai quan customs",
    "logistics-global": "logistics van tai shipping freight forwarder supply chain chuoi cung ung cargo digital platform saas container",
    "xuat-nhap-khau-vn": "xuat khau export nha may san xuat factory manufacturing nong san thuy san vung nguyen lieu",
    "phim-co-custom-vn": "custom keyboard keycap switch mod phim artisan boutique",
    "thuong-hieu-quoc-te": "global brand flagship d2c hardware",
    "luxury-studio": "luxury sang trong cao cap biet thu penthouse",
    "global-luxury": "luxury sang trong italian furniture minimalist toi gian lookbook showroom",
    "showroom-ecommerce": "ecommerce tmdt gio hang d2c ban le lắp rap",
    "thiet-ke-thi-cong": "bang gia du toan xuong san xuat chung cu nha pho cro",
    "boutique-luxury": "boutique hotel 5 sao sang trong",
    "resort-hotel": "resort khu nghi duong villa bien nui",
}

# 3. Per-ID rich specific bilingual overrides/additions covering every special item & all 18 'du-an-thuc-te' items
ITEM_SPECIFIC_TAGS = {
    "01": "dark mode luxury creative agency experiential marketing brand activation saigon",
    "02": "dark mode luxury fashion event launch creative agency",
    "03": "editorial minimalist toi gian tap chi van hoa nghe thuat creative agency pr",
    "04": "dark mode luxury bespoke event showreel",
    "05": "creative agency contemporary nghe thuat portfolio",
    "06": "tap doan corporate hoi nghi quoc te mice du lich hoi thao ha noi",
    "07": "corporate to chuc su kien tron goi khai truong hoi nghi",
    "08": "khai truong khanh thanh year end party hoi nghi khach hang saigon",
    "09": "corporate su kien doi ngoai hoi nghi",
    "10": "le hoi festival van hoa di san stevie awards creative agency",
    "11": "tiec tat nien gala dinner team building tre trung",
    "12": "dark mode luxury song ngu bilingual su kien khach san 5 sao saigon phu quoc",
    "13": "corporate khanh thanh dong tho le khoi cong",
    "14": "nha may san xuat khung truss am thanh anh sang san khau man hinh led concert su kien",
    "15": "team building gala dinner mice du lich su kien",
    "16": "da nang hoi an hue mien trung mice hoi nghi",
    "17": "da nang mien trung team building khai truong gala",
    "18": "ha noi ca si mc truyen thong su kien",
    "19": "dark mode luxury ha noi su kien doanh nghiep",
    "20": "ha noi to chuc su kien bao gia minh bach",
    "21": "editorial magazine cong du lich quoc gia vietnam tourism",
    "22": "tour ha noi ha long sapa ninh binh tripadvisor inbound",
    "23": "cam nang du lich ban dia travel blog guide inbound",
    "25": "luat luat su hang luat law firm lawyer legal phap ly di tru",
    "29": "minimalist toi gian canada bac my",
    "31": "landing page cro hoc phi hoc bong",
    "36": "automall san thuong mai dien tu o to tasco",
    "37": "fintech dau gia xe c2b dinh gia xe ai",
    "38": "minimalist toi gian xe sang xe duc mercedes bmw audi porsche",
    "39": "saigon tphcm kho xe cu",
    "40": "ha noi cho xe cu",
    "43": "hasselblad thuy dien sweden scandinavian nordic minimalist toi gian tinh gian luxury cao cap dark mode flagship 100mp medium format",
    "44": "ha noi pho co bistro brunch",
    "45": "ha noi pho co street food",
    "46": "ha noi pho co indochine dong duong hoai co vintage fine dining nha hang",
    "47": "chuoi cua hang franchise ca phe sua da",
    "48": "saigon tphcm dac san banh mi pate dat hang",
    "49": "go oc cho walnut luxury biet thu",
    "50": "modern luxury minimalist toi gian penthouse",
    "51": "saigon tphcm chung cu nha pho xuong moc cro",
    "52": "ha noi xuong noi that bao gia thi cong",
    "53": "d2c ecommerce ban le noi that lap rap tre trung",
    "54": "italia italy dark mode luxury lookbook sofa",
    "55": "italia italy minimalist toi gian tu bep kitchen wardrobe",
    "56": "da nang mien trung elementor",
    "57": "haxaco trang dich ngan gon",
    "58": "haxaco cong bao gia",
    "59": "form above the fold",
    "60": "haxaco saigon showroom 5 sao",
    "61": "landing page do an banh mi ca phe coffee board game boardgame quan an am thuc fnb dat mon giao do an ha noi",
    "62": "tong thau tap doan corporate landmark 81 bat dong san cong nghiep",
    "63": "xay nha tron goi thiet ke thi cong nha pho biet thu da nang minimalist",
    "64": "kho lanh cold chain chuoi cung ung lanh van tai bien hang khong",
    "65": "hai quan customs uy thac xuat nhap khau",
    "66": "tap doan cang bien icd kho ngoai quan van tai da phuong thuc",
    "67": "nong san agriculture organic huu co gia vi spices hat dieu cashew ho tieu pepper que hoi cinnamon thuc pham",
    "68": "thuy san hai san seafood ca tra pangasius fillet collagen thuc pham",
    "69": "thuy san hai san seafood tom shrimp prawn thuc pham",
    "70": "nong san agriculture ca phe coffee ho tieu pepper gia vi spices tra tea thuc pham",
    "71": "freight tech saas bao gia cuoc van tai",
    "72": "minimalist toi gian supply chain tech saas",
    "73": "digital freight forwarder saas",
    "74": "tap doan global van tai bien hang khong",
    "75": "ha noi pho co hoan kiem dark mode luxury 5 sao",
    "76": "spa wellness cham soc suc khoe massage thu gian tri lieu resort chuoi khach san",
    "77": "saigon quan 1 boutique hotel",
    "78": "ha giang nghi duong cap doi honeymoon villa",
    "79": "eco luxury sinh thai maldives awwwards",
    "80": "phu quoc bien beach resort boutique",
    "81": "landing page game gaming esports cay thue dich vu game rank boost coaching lol valorant tft dark mode web app",
    "82": "landing page qua tet qua tang qua doanh nghiep corporate gift hamper gio qua hop qua banh keo dac san thuc pham hafood b2b",
    "83": "landing page qua tet qua tang qua doanh nghiep corporate gift hamper gio qua hop qua banh keo dac san thuc pham hafood",
    "84": "landing page thu y vet veterinary pet clinic animal hospital benh vien thu y phong kham thu y phong kham thu cung cho meo dog cat cap cuu spa thu cung grooming dat lich booking pet24h",
    "LX01": "volvo thuy dien sweden scandinavian bac au minimalist toi gian suv an toan",
    "LX02": "lexus luxury sedan suv thuong luu",
    "LX03": "range rover land rover suv offroad anh quoc luxury",
    "LX04": "maserati italia xe the thao sports car supercar",
    "LX05": "lexus usa configurator digital showroom",
    "GG01": "ban phim co custom keycap mod phim",
    "GG02": "shop ban phim co chuot gaming",
    "GG03": "minimalist toi gian chuot sieu nhe pulsar lamzu wooting",
    "GG04": "boutique custom mechanical keyboard switch keycap",
    "GG05": "fps esports showroom",
    "GG06": "d2c desk setup ban nang ha ghe cong thai hoc ergonomic",
    "GG07": "ecommerce shop gaming gear",
    "GG08": "laptop ghe cong thai hoc ergonomic ban le cong nghe minimalist",
    "GG09": "pc gaming laptop man hinh tai nghe linh kien may tinh sieu thi cong nghe",
    "GG10": "minimalist esports mouse keyboard",
    "GG11": "boutique wireless mouse",
    "GG12": "dark mode pc hardware ram tan nhiet linh kien pc",
    "GG13": "minimalist toi gian luxury custom keyboard configurator",
    "GG14": "d2c hall effect magnetic switch rapid trigger",
    "104": "man hinh tuong tac interactive display bang thong minh smartboard may chieu projector ecommerce b2b",
    "105": "stem steam robotics lab robot phong lab",
    "106": "bang tu whiteboard bang truot bang truong hoc noi that lop hoc ecommerce",
    "107": "smartboard interactive display edtech enterprise b2b",
    "108": "steam robot robotics may cat laser laser cutter coding apple style minimalist",
    "109": "stem robotics lab khoa hoc mega menu catalog",
    "110": "do an quan an nha hang am thuc fnb food restaurant noodle soup hu tieu nam vang mon an saigon",
    "111": "giao duc education dao tao training tieng anh english center language school anh ngu trung tam ielts toeic khoa hoc",
    "112": "giao duc education dao tao hoc vien academy khoa hoc course digital marketing thiet ke edtech elearning",
    "113": "nha may san xuat factory manufacturing bat nhua tarpaulin plastic pe pvc cong nghiep industrial b2b",
    "114": "ban le retail cua hang shop store thuong mai dien tu ecommerce ban hang hang nhat japanese goods tieu dung my pham gia dung",
    "115": "logistics van tai van chuyen shipping freight forwarder kho van warehouse giao nhan hai quan customs xuat nhap khau b2b",
    "116": "vat lieu xay dung vlxd building materials da tu nhien da op lat da trang tri stone marble granite kien truc noi that xay dung",
    "117": "nha may san xuat factory manufacturing bao bi packaging carton hop giay tui giay in an printing dong goi b2b",
    "118": "thoi trang fashion apparel clothing brand quan ao may mac shop store ban le retail ecommerce d2c lookbook",
    "119": "nong nghiep agriculture chan nuoi thuoc thu y veterinary medicine gia cam thuy san duoc lieu sinh hoc nha may ha noi",
    "120": "bat dong san real estate property realtor bds nha dat dat nen chung cu can ho du an moi gioi",
    "121": "tattoo tattoos ink studio xam xam nghe thuat tiem xam body art lam dep beauty hoi an booking portfolio",
    "122": "agency marketing agency digital marketing quang cao advertising truyen thong communications branding pr seo google ads b2b",
    "123": "hsc station thuc pham chau a asian food hang viet tai nhat japan nhat ban",
    "124": "gamsgo ai subscription shared account digital product software license ecommerce",
}


def build_item_tags(item: dict) -> str:
    ind = item.get("industry", "")
    subtag = item.get("tag", "")
    item_id = str(item.get("id", ""))
    parts = [
        INDUSTRY_BASE_TAGS.get(ind, ""),
        SUBTAG_EXTRA.get(subtag, ""),
        ITEM_SPECIFIC_TAGS.get(item_id, ""),
        item.get("search_tags", ""),
    ]
    # Deduplicate tokens while preserving order
    seen = set()
    ordered = []
    for chunk in parts:
        for tok in chunk.split():
            t = tok.strip().lower()
            if t and t not in seen:
                seen.add(t)
                ordered.append(t)
    return " ".join(ordered)


SMART_SEARCH_V2_JS = r"""  // BỘ MÁY TÌM KIẾM THÔNG MINH V2 — SONG NGỮ ANH-VIỆT, VI NGÁCH, PHONG CÁCH & CHỐNG SAI CHÍNH TẢ (0ms CLIENT-SIDE)
  const SEARCH_STOP_WORDS = new Set([
    'web', 'website', 'trang', 'mau', 'cho', 'cua', 've',
    'nganh', 'linh', 'vuc', 'va', 'theo', 'dep', 'chuan',
    'can', 'tim', 'xem', 'cac', 'nhung', 'mot'
  ]);

  const ITEM_EXTRA_TAGS = {
    '43': 'may anh nhiep anh chup anh camera photo photography photographer studio lens ong kinh medium format minimalist luxury dark mode',
    '61': 'banh mi quan an am thuc fnb dat mon giao do an ha noi coffee boardgame landing page',
    '67': 'thuc pham nong san agriculture organic gia vi spices hat dieu cashew tieu xuat khau export nha may',
    '68': 'thuc pham thuy san hai san seafood ca tra pangasius xuat khau export nha may',
    '69': 'thuc pham tom shrimp hai san thuy san seafood xuat khau export nha may',
    '70': 'nong san agriculture thuc pham ca phe ho tieu gia vi spices xuat khau export nha may',
    '76': 'spa wellness nghi duong cham soc suc khoe massage thu gian resort',
    '81': 'game gaming esports cay thue dich vu game rank boost dark mode landing page',
    '82': 'qua tet qua tang corporate gift hamper gio qua hop qua banh keo dac san hafood landing page',
    '83': 'qua tet qua tang corporate gift hamper gio qua hop qua banh keo dac san hafood landing page',
    '84': 'thu y vet veterinary pet clinic thu cung cho meo dat lich kham spa thu cung pet24h landing page',
    '110': 'do an quan an nha hang restaurant am thuc hu tieu noodle mon an sai gon',
    '111': 'tieng anh english anh ngu trung tam dao tao khoa hoc ielts giao duc',
    '112': 'hoc vien academy dao tao khoa hoc thiet ke marketing digital edtech',
    '113': 'nha may factory san xuat manufacturing bat nhua tarpaulin cong nghiep b2b',
    '114': 'ban le retail cua hang shop store thuong mai dien tu ecommerce ban hang hang nhat',
    '115': 'van tai logistics shipping freight kho van giao nhan hai quan xuat nhap khau',
    '116': 'vat lieu xay dung building materials da op lat da tu nhien stone marble kien truc noi that',
    '117': 'nha may factory san xuat bao bi packaging carton hop giay in an printing b2b',
    '118': 'thoi trang fashion apparel clothing quan ao shop ban le ecommerce d2c',
    '119': 'nong nghiep agriculture chan nuoi thuoc thu y duoc lieu sinh hoc',
    '120': 'bat dong san real estate property bds nha dat dat nen chung cu du an moi gioi',
    '121': 'xam nghe thuat tattoo tattoos ink studio lam dep beauty hoi an',
    '122': 'agency marketing agency digital marketing quang cao advertising truyen thong branding seo google ads'
  };

  // NHẬN DIỆN PHONG CÁCH THIẾT KẾ & ĐỊNH DẠNG WEBSITE (SONG NGỮ ANH - VIỆT)
  const STYLE_FORMAT_CONCEPTS = {
    'landing-page': {
      label: 'Landing Page / Thu Lead',
      triggers: ['landing page', 'landingpage', 'ladipage', 'trang dich', 'leadgen', 'thu lead'],
      detectInItem: (item, fullNorm) =>
        String(item.industry || '').startsWith('landing-page') ||
        String(item.tag || '').includes('landing') ||
        String(item.tag || '').includes('cro') ||
        hasNormalizedPhrase(fullNorm, 'landing page') ||
        hasNormalizedPhrase(fullNorm, 'trang dich')
    },
    'minimalist': {
      label: 'Tối giản (Minimalist)',
      triggers: ['minimalist', 'minimal', 'minimalism', 'toi gian', 'tinh gian', 'scandinavian', 'bac au', 'nordic'],
      detectInItem: (item, fullNorm) =>
        ['minimalist', 'toi gian', 'tinh gian', 'scandinavian', 'bac au', 'nordic'].some(k => hasNormalizedPhrase(fullNorm, k))
    },
    'luxury': {
      label: 'Sang trọng (Luxury)',
      triggers: ['luxury', 'sang trong', 'cao cap', 'dang cap', 'thuong luu', '5 sao', 'xa xi', 'hang sang', 'bespoke'],
      detectInItem: (item, fullNorm) =>
        ['luxury', 'sang trong', 'cao cap', 'dang cap', 'thuong luu', '5 sao', 'xa xi', 'hang sang', 'bespoke'].some(k => hasNormalizedPhrase(fullNorm, k))
    },
    'dark-mode': {
      label: 'Giao diện tối (Dark Mode)',
      triggers: ['dark mode', 'darkmode', 'dark ui', 'nen toi', 'giao dien toi', 'nen den', 'tone toi'],
      detectInItem: (item, fullNorm) =>
        ['dark mode', 'dark gaming', 'dark warm', 'vang kim den'].some(k => hasNormalizedPhrase(fullNorm, k))
    },
    'ecommerce': {
      label: 'TMĐT & Giỏ hàng (E-Commerce)',
      triggers: ['ecommerce', 'tmdt', 'thuong mai dien tu', 'gio hang', 'd2c', 'dat hang online'],
      detectInItem: (item, fullNorm) =>
        ['ecommerce', 'tmdt', 'thuong mai dien tu', 'gio hang', 'd2c', 'dat hang si'].some(k => hasNormalizedPhrase(fullNorm, k))
    },
    'corporate-b2b': {
      label: 'Doanh nghiệp & Tập đoàn (B2B)',
      triggers: ['b2b', 'tap doan', 'corporate', 'enterprise', 'ho so nang luc'],
      detectInItem: (item, fullNorm) =>
        ['b2b', 'tap doan', 'corporate', 'enterprise', 'tong thau'].some(k => hasNormalizedPhrase(fullNorm, k))
    }
  };

  const SMART_NICHE_GRAPH = {
    'digital-accounts-subscription': {
      label: 'Tài khoản số & Gói đăng ký',
      industries: ['tai-khoan-so'],
      synonyms: [
        'tai khoan', 'tai khoan so', 'mua tai khoan', 'ban tai khoan', 'shop tai khoan',
        'tai khoan ai', 'chatgpt', 'claude', 'midjourney', 'suno', 'candy ai', 'perplexity',
        'youtube premium', 'netflix', 'spotify', 'canva', 'disney', 'duolingo', 'phan mem',
        'goi dang ky', 'subscription', 'nap game', 'gamsgo', 'ban quyen', 'digital marketplace',
        'san pham so', 'tai khoan premium', 'gia re', 'dung chung', 'chia se goi'
      ],
      inferSignals: ['gamsgo', 'tai khoan so', 'mua tai khoan', 'tai khoan ai', 'candy ai', 'goi dang ky', 'subscription'],
      related: [
        { niche: 'retail-ecommerce', reason: 'Cấu trúc shop bán hàng & thẻ giá sản phẩm', weight: 0.88 },
        { niche: 'gaming-tech', reason: 'Công nghệ, Game & Phần mềm số', weight: 0.82 },
        { niche: 'agency-b2b', reason: 'Dịch vụ gói cước & đăng ký định kỳ', weight: 0.74 }
      ]
    },
    'camera-photo': {
      label: 'Máy ảnh, Nhiếp ảnh & Studio',
      industries: ['ban-may-anh'],
      synonyms: [
        'may anh', 'may chup anh', 'may chup hinh', 'nhiep anh', 'chup anh', 'chup hinh',
        'photo', 'photos', 'photography', 'photographer', 'photoshoot', 'photo studio',
        'camera', 'cameras', 'digital camera', 'mirrorless', 'medium format', 'dslr',
        'lens', 'lenses', 'ong kinh', 'quang hoc', 'optics', 'thiet bi nhiep anh',
        'thiet bi quay chup', 'quay phim', 'studio chup anh', 'hasselblad'
      ],
      inferSignals: ['may anh', 'nhiep anh', 'hasselblad', 'medium format', 'photo studio'],
      related: [
        { niche: 'auto-luxury', reason: 'Trình diễn sản phẩm flagship & Thị giác đỉnh cao', weight: 0.90 },
        { niche: 'gaming-tech', reason: 'Thương hiệu phần cứng công nghệ & Cửa hàng số', weight: 0.82 },
        { niche: 'event-decor', reason: 'Portfolio hình ảnh nghệ thuật, Sự kiện & Studio', weight: 0.76 }
      ]
    },
    'gaming-tech': {
      label: 'Gaming Gear, PC & Công nghệ',
      industries: ['gaming-gear-ban-phim-chuot'],
      synonyms: [
        'gaming', 'gaming gear', 'gear', 'game', 'esports', 'ban phim', 'ban phim co',
        'keyboard', 'mechanical keyboard', 'keycap', 'switch', 'chuot', 'chuot gaming',
        'mouse', 'mice', 'mousepad', 'lot chuot', 'tai nghe', 'headset', 'pc', 'linh kien pc',
        'laptop', 'computer', 'desk setup', 'phu kien may tinh', 'phu kien cong nghe',
        'cong nghe', 'tech', 'dien tu', 'thiet bi so', 'phan mem', 'saas', 'app',
        'dien may', 'cay thue', 'rank boost'
      ],
      inferSignals: ['gaming', 'ban phim', 'chuot', 'asboost', 'ascend', 'gearvn', 'thinkpro', 'corsair', 'pulsar', 'lamzu', 'kicap', 'playzone', 'hyperwork', 'drunkdeer', 'modedesigns'],
      related: [
        { niche: 'retail-ecommerce', reason: 'Shop bán lẻ & Giỏ hàng TMĐT', weight: 0.90 },
        { niche: 'camera-photo', reason: 'Thương hiệu phần cứng & Quang học flagship', weight: 0.84 },
        { niche: 'education-training', reason: 'Thiết bị công nghệ & Phần cứng thông minh', weight: 0.74 }
      ]
    },
    'wholesale-food-b2b': {
      label: 'Thực phẩm sỉ & TMĐT B2B',
      industries: ['thuc-pham-si-b2b'],
      synonyms: [
        'thuc pham si', 'ban si', 'ban si thuc pham', 'dat hang si', 'nguon hang si',
        'wholesale', 'wholesale food', 'thuc pham chau a', 'thuc pham viet nam',
        'hang viet tai nhat', 'tap hoa', 'sieu thi mini', 'tmdt b2b', 'b2b ecommerce',
        'kho hang', 'nhap si', 'quet ma vach', 'barcode', 'do kho', 'hsc', 'hsc station'
      ],
      inferSignals: ['hsc', 'hscstation', 'thuc pham si', 'dat hang si', 'ban si thuc pham', 'hang viet tai nhat'],
      related: [
        { niche: 'fnb', reason: 'Đồ ăn, Thực phẩm & Ẩm thực F&B', weight: 0.90 },
        { niche: 'retail-ecommerce', reason: 'Cấu trúc TMĐT giỏ hàng & danh mục sản phẩm', weight: 0.88 },
        { niche: 'food-gift', reason: 'Đặc sản & Quà tặng thực phẩm', weight: 0.82 },
        { niche: 'agri-export', reason: 'Nông sản & Thực phẩm xuất khẩu', weight: 0.80 },
        { niche: 'logistics-shipping', reason: 'Kho vận, Logistics & Phân phối B2B', weight: 0.74 }
      ]
    },
    'fnb': {
      label: 'Đồ ăn, Nhà hàng & Cafe',
      industries: ['cafe-va-banh-mi', 'banh-mi-quoc-te'],
      synonyms: [
        'do an', 'an uong', 'am thuc', 'fnb', 'nha hang', 'quan an', 'quan nhau',
        'lau nuong', 'mon an', 'thuc an', 'thuc don', 'menu', 'banh mi', 'sandwich',
        'hu tieu', 'noodle', 'pho', 'bun', 'com', 'do an nhanh', 'fastfood', 'fast food',
        'tra sua', 'ca phe', 'cafe', 'coffee', 'tiem banh', 'bakery', 'do uong',
        'nuoc uong', 'dat mon', 'dat ban', 'giao do an', 'food', 'restaurant',
        'bistro', 'catering', 'quan cafe', 'boardgame', 'board game'
      ],
      inferSignals: [
        'fnb', 'banh mi', 'ca phe', 'cafe', 'coffee', 'hu tieu', 'nha hang',
        'am thuc', 'quan an', 'tra sua', 'do an', 'mon an', 'thuc don', 'bakery', 'bistro'
      ],
      related: [
        { niche: 'food-gift', reason: 'Quà tặng thực phẩm & Đặc sản', weight: 0.94 },
        { niche: 'wholesale-food-b2b', reason: 'Nguồn hàng thực phẩm & Đặt sỉ TMĐT', weight: 0.88 },
        { niche: 'agri-export', reason: 'Thực phẩm & Nông sản xuất khẩu', weight: 0.84 },
        { niche: 'hospitality', reason: 'Nhà hàng, Khách sạn & Nghỉ dưỡng', weight: 0.72 }
      ]
    },
    'food-gift': {
      label: 'Quà Tết, Quà tặng & Đặc sản',
      industries: [],
      synonyms: [
        'qua tet', 'qua tang', 'qua doanh nghiep', 'gift', 'gifts', 'corporate gift',
        'hamper', 'gio qua', 'hop qua', 'dac san', 'banh keo', 'hat dinh duong',
        'mat ong', 'ruou vang', 'wine', 'hafood'
      ],
      inferSignals: ['qua tet', 'qua tang', 'hafood', 'dac san', 'gio qua', 'hop qua'],
      related: [
        { niche: 'fnb', reason: 'Cùng ngách Đồ ăn & F&B', weight: 0.92 },
        { niche: 'wholesale-food-b2b', reason: 'Thực phẩm sỉ & Hàng tiêu dùng', weight: 0.86 },
        { niche: 'agri-export', reason: 'Nông sản & Thực phẩm XNK', weight: 0.85 },
        { niche: 'retail-ecommerce', reason: 'Cấu trúc bán hàng & Giỏ hàng', weight: 0.78 }
      ]
    },
    'medical-clinic': {
      label: 'Phòng khám, Nha khoa & Y tế',
      industries: [],
      synonyms: [
        'nha khoa', 'dental', 'dentist', 'rang ham mat', 'benh vien', 'hospital',
        'bac si', 'doctor', 'y te', 'medical', 'healthcare', 'clinic', 'kham benh',
        'suc khoe', 'duoc pham', 'pharmacy', 'nha thuoc', 'phong mach',
        'tai mui hong', 'da lieu', 'dermatology', 'nhi khoa', 'benh vien mat'
      ],
      inferSignals: ['nha khoa', 'dental', 'rang ham mat', 'benh vien da khoa', 'phong mach'],
      related: [
        { niche: 'vet-pet', reason: 'Bố cục Phòng khám, Bảng giá & Đặt lịch hẹn', weight: 0.96 },
        { niche: 'beauty-spa', reason: 'Chăm sóc sức khỏe, Trị liệu & Wellness Spa', weight: 0.88 },
        { niche: 'study-immigration', reason: 'Phễu tư vấn chuyên gia & Đặt lịch 1-1', weight: 0.70 }
      ]
    },
    'vet-pet': {
      label: 'Thú y & Thú cưng',
      industries: ['phong-kham-thu-y'],
      synonyms: [
        'thu y', 'thu cung', 'pet', 'pets', 'petshop', 'pet clinic', 'vet', 'veterinary',
        'cho meo', 'dog', 'cat', 'benh vien thu y', 'phong kham thu y', 'phong kham',
        'pet24h', 'spa thu cung', 'grooming'
      ],
      inferSignals: ['thu y', 'pet24h', 'thu cung', 'cho meo', 'veterinary'],
      related: [
        { niche: 'beauty-spa', reason: 'Dịch vụ chăm sóc, Trị liệu & Đặt lịch hẹn', weight: 0.88 },
        { niche: 'medical-clinic', reason: 'Cùng cấu trúc Phòng khám & Đặt lịch', weight: 0.92 },
        { niche: 'retail-ecommerce', reason: 'Shop phụ kiện & Bán hàng', weight: 0.68 }
      ]
    },
    'beauty-spa': {
      label: 'Spa, Thẩm mỹ, Làm đẹp & Tattoo',
      industries: [],
      synonyms: [
        'spa', 'tham my', 'tham my vien', 'aesthetics', 'lam dep', 'beauty',
        'my pham', 'cosmetics', 'skincare', 'cham soc da', 'massage', 'tri lieu',
        'duong sinh', 'wellness', 'salon', 'hair salon', 'toc', 'nail', 'nails',
        'makeup', 'trang diem', 'tattoo', 'tattoos', 'ink', 'xam', 'xam nghe thuat', 'tiem xam'
      ],
      inferSignals: ['spa', 'wellness', 'tham my vien', 'lam dep', 'tattoo', 'xam nghe thuat', 'hoianink'],
      related: [
        { niche: 'vet-pet', reason: 'Bố cục đặt lịch dịch vụ & Bảng giá', weight: 0.88 },
        { niche: 'hospitality', reason: 'Không gian thư giãn & Resort Nghỉ dưỡng', weight: 0.84 },
        { niche: 'retail-ecommerce', reason: 'Thương hiệu phong cách & Bán lẻ D2C', weight: 0.78 }
      ]
    },
    'fitness-sport': {
      label: 'Fitness, Gym & Thể thao',
      industries: ['phong-tap-fitness'],
      synonyms: [
        'fitness', 'gym', 'phong tap', 'phong gym', 'yoga', 'pilates', 'workout',
        'personal trainer', 'the thao', 'sport', 'sports', 'the hinh', 'boxing'
      ],
      inferSignals: ['fitness', 'phong gym', 'yoga', 'pilates'],
      related: [
        { niche: 'beauty-spa', reason: 'Wellness, Chăm sóc sức khỏe & Đặt lịch tập', weight: 0.90 },
        { niche: 'vet-pet', reason: 'Landing Page đặt lịch hẹn & Bảng gói dịch vụ', weight: 0.82 },
        { niche: 'gaming-tech', reason: 'Giao diện năng động & Hiệu năng cao', weight: 0.72 }
      ]
    },
    'real-estate': {
      label: 'Bất động sản & Nhà đất',
      industries: [],
      synonyms: [
        'bat dong san', 'bds', 'real estate', 'property', 'realtor', 'nha dat',
        'chung cu', 'apartment', 'condo', 'can ho', 'biet thu', 'dat nen',
        'du an bds', 'nha pho', 'shophouse', 'moi gioi', 'hoang duong', 'mua ban nha'
      ],
      inferSignals: ['bat dong san', 'bds', 'hoang duong', 'hoangduongland', 'nha dat', 'dat nen'],
      related: [
        { niche: 'interior-arch', reason: 'Kiến trúc, Biệt thự & Nội thất', weight: 0.95 },
        { niche: 'construction', reason: 'Tổng thầu Xây dựng & Dự án', weight: 0.90 },
        { niche: 'hospitality', reason: 'BĐS Nghỉ dưỡng & Resort 5 sao', weight: 0.78 },
        { niche: 'auto-luxury', reason: 'Landing Page thu lead tài sản giá trị cao', weight: 0.68 }
      ]
    },
    'interior-arch': {
      label: 'Kiến trúc & Nội thất',
      industries: ['noi-that', 'noi-that-sang-trong'],
      synonyms: [
        'noi that', 'furniture', 'interior', 'interior design', 'kien truc',
        'architecture', 'architect', 'thiet ke nha', 'thi cong noi that',
        'tu bep', 'kitchen', 'sofa', 'living room', 'go oc cho', 'walnut',
        'showroom noi that', 'ban ghe', 'decor nha', 'penthouse'
      ],
      inferSignals: ['noi that', 'kien truc', 'go oc cho', 'byzan', 'manh he', 'dong gia', 'tu gia', 'beyours', 'minotti', 'poliform'],
      related: [
        { niche: 'construction', reason: 'Xây dựng, Thi công & Vật liệu', weight: 0.95 },
        { niche: 'real-estate', reason: 'Dự án Bất động sản & Nhà ở', weight: 0.90 },
        { niche: 'hospitality', reason: 'Không gian Khách sạn & Resort sang', weight: 0.76 }
      ]
    },
    'construction': {
      label: 'Xây dựng & Vật liệu',
      industries: ['xay-dung'],
      synonyms: [
        'xay dung', 'construction', 'contractor', 'tong thau', 'nha thau',
        'thi cong', 'vat lieu xay dung', 'vlxd', 'building materials',
        'da op lat', 'da tu nhien', 'stone', 'marble', 'granite', 'da hoa cuong',
        'gach', 'xi mang', 'son nuoc', 'xay nha tron goi', 'ket cau thep', 'co khi'
      ],
      inferSignals: ['xay dung', 'tong thau', 'vat lieu xay dung', 'da tu nhien', 'da op lat', 'darainen', 'coteccons', 'sbs house'],
      related: [
        { niche: 'interior-arch', reason: 'Kiến trúc & Thiết kế Nội thất', weight: 0.95 },
        { niche: 'real-estate', reason: 'Dự án Bất động sản', weight: 0.88 },
        { niche: 'manufacturing-b2b', reason: 'Hồ sơ năng lực Nhà máy & Công nghiệp B2B', weight: 0.82 }
      ]
    },
    'auto-luxury': {
      label: 'Ô tô, Xe sang & Showroom Xe',
      industries: ['oto-xe-sang-lexus', 'landing-page-oto-mercedes', 'mua-ban-oto-cu'],
      synonyms: [
        'o to', 'oto', 'xe hoi', 'car', 'cars', 'auto', 'automotive', 'vehicle',
        'xe sang', 'luxury car', 'xe cu', 'used car', 'xe luot', 'showroom xe',
        'car dealership', 'ban xe', 'mua xe', 'lai thu', 'test drive', 'tra gop xe',
        'mercedes', 'mercedes benz', 'lexus', 'volvo', 'maserati', 'range rover',
        'land rover', 'xe duc', 'suv', 'sedan', 'xe may', 'motorbike', 'garage', 'phu tung xe'
      ],
      inferSignals: ['o to', 'oto', 'xe hoi', 'xe sang', 'xe cu', 'xe luot', 'mercedes', 'lexus', 'volvo', 'maserati', 'range rover', 'carpla', 'vucar'],
      related: [
        { niche: 'camera-photo', reason: 'Trình diễn sản phẩm kỹ thuật & Quang học flagship', weight: 0.82 },
        { niche: 'real-estate', reason: 'Landing Page thu lead sản phẩm giá cao', weight: 0.72 },
        { niche: 'gaming-tech', reason: 'Cấu hình sản phẩm & Hiệu năng phần cứng', weight: 0.68 }
      ]
    },
    'education-training': {
      label: 'Giáo dục, Đào tạo & Thiết bị Trường học',
      industries: ['thiet-bi-giao-duc', 'trung-tam-tieng-anh-dep', 'trung-tam-anh-ngu'],
      synonyms: [
        'giao duc', 'education', 'dao tao', 'training', 'truong hoc', 'school',
        'classroom', 'trung tam', 'anh ngu', 'tieng anh', 'english', 'english center',
        'ielts', 'toeic', 'khoa hoc', 'course', 'courses', 'academy', 'hoc vien',
        'hoc online', 'elearning', 'edtech', 'thiet bi giao duc', 'stem', 'steam',
        'robot', 'robotics', 'bang tu', 'whiteboard', 'smartboard', 'man hinh tuong tac',
        'may chieu', 'day hoc', 'gia su'
      ],
      inferSignals: ['giao duc', 'dao tao', 'anh ngu', 'tieng anh', 'hoc vien', 'edtech', 'stem', 'steam', 'robotics', 'kstudy', 'hdi', 'smarttech', 'makeblock', 'pitsco', 'the gioi bang'],
      related: [
        { niche: 'study-immigration', reason: 'Tư vấn Du học, Học bổng & Định cư Quốc tế', weight: 0.94 },
        { niche: 'agency-b2b', reason: 'Dịch vụ tư vấn & Phễu đăng ký khóa học', weight: 0.74 },
        { niche: 'gaming-tech', reason: 'Danh mục phần cứng công nghệ & Bộ lọc nhanh', weight: 0.70 }
      ]
    },
    'study-immigration': {
      label: 'Du học, Học bổng & Định cư',
      industries: ['du-hoc-dinh-cu-my'],
      synonyms: [
        'du hoc', 'du hoc my', 'study abroad', 'hoc bong', 'scholarship', 'ivy league',
        'dinh cu', 'dinh cu my', 'immigration', 'di tru', 'luat di tru', 'dau tu dinh cu',
        'eb5', 'eb3', 'visa', 'the xanh', 'green card', 'quoc tich', 'tuyen sinh du hoc'
      ],
      inferSignals: ['du hoc', 'dinh cu', 'di tru', 'eb5', 'hoc bong', 'interimm', 'kornova', 'citizen pathway', 'harvey law', 'american study'],
      related: [
        { niche: 'education-training', reason: 'Trung tâm Anh ngữ, Học viện & Giáo dục', weight: 0.92 },
        { niche: 'agency-b2b', reason: 'Dịch vụ Tư vấn Pháp lý / B2B & Phễu LeadGen', weight: 0.80 },
        { niche: 'real-estate', reason: 'Tư vấn đầu tư tài sản & BĐS quốc tế', weight: 0.74 }
      ]
    },
    'retail-ecommerce': {
      label: 'Bán lẻ, Thời trang & TMĐT',
      industries: ['ban-dong-ho', 'website-coupon-ma-giam-gia'],
      synonyms: [
        'ban le', 'retail', 'ban hang', 'ban online', 'shop', 'store', 'cua hang',
        'thuong mai dien tu', 'ecommerce', 'tmdt', 'gio hang', 'mua sam', 'shopping',
        'thoi trang', 'fashion', 'apparel', 'clothing', 'streetwear', 'quan ao',
        'may mac', 'giay dep', 'tui xach', 'dong ho', 'watch', 'watches', 'trang suc',
        'jewelry', 'phu kien', 'hang nhat', 'gia dung', 'me va be', 'sieu thi',
        'khuyen mai', 'coupon', 'ma giam gia', 'deal'
      ],
      inferSignals: ['ban le', 'cua hang', 'thoi trang', 'fashion', 'thepalmix', 'palmix', 'chinhtamretail', 'chinh tam', 'retail', 'd2c', 'dong ho', 'coupon'],
      related: [
        { niche: 'gaming-tech', reason: 'Cấu trúc shop sản phẩm & Bộ lọc giá', weight: 0.92 },
        { niche: 'wholesale-food-b2b', reason: 'Đặt hàng TMĐT & Quản lý mã sản phẩm', weight: 0.88 },
        { niche: 'food-gift', reason: 'Bán hàng Quà tặng & Đặc sản', weight: 0.84 },
        { niche: 'interior-arch', reason: 'Showroom D2C trưng bày sản phẩm', weight: 0.76 }
      ]
    },
    'manufacturing-b2b': {
      label: 'Nhà máy, Sản xuất & Bao bì B2B',
      industries: [],
      synonyms: [
        'nha may', 'factory', 'manufacturing', 'manufacturer', 'san xuat', 'gia cong',
        'oem', 'odm', 'xuong', 'nha xuong', 'cong nghiep', 'industrial', 'bao bi',
        'packaging', 'carton', 'hop giay', 'tui giay', 'in an', 'printing', 'nhua',
        'plastic', 'bat nhua', 'tarpaulin', 'cong ty san xuat', 'khu cong nghiep'
      ],
      inferSignals: ['nha may', 'san xuat', 'bao bi', 'bat nhua', 'packaging', 'factory', 'manufacturing', 'phu quan', 'gia loi'],
      related: [
        { niche: 'logistics-shipping', reason: 'Kho vận, Chuỗi cung ứng & Xuất nhập khẩu', weight: 0.92 },
        { niche: 'agri-export', reason: 'Nhà máy chế biến & Xuất khẩu Nông/Thủy sản', weight: 0.90 },
        { niche: 'construction', reason: 'Tổng thầu & Vật liệu công nghiệp', weight: 0.84 },
        { niche: 'wholesale-food-b2b', reason: 'Phân phối sỉ B2B & Kho hàng', weight: 0.78 }
      ]
    },
    'logistics-shipping': {
      label: 'Logistics, Vận tải & Xuất nhập khẩu',
      industries: ['logistics-xnk'],
      synonyms: [
        'logistics', 'logistic', 'van tai', 'van chuyen', 'shipping', 'freight',
        'freight forwarder', 'forwarding', 'cargo', 'xuat nhap khau', 'xnk',
        'import export', 'kho van', 'kho bai', 'kho lanh', 'warehouse', 'cold chain',
        'hai quan', 'customs', 'giao nhan', 'chuoi cung ung', 'supply chain',
        'cang bien', 'container'
      ],
      inferSignals: ['logistics', 'van tai', 'van chuyen', 'kho van', 'hai quan', 'supply chain', 'freight', 'alphatic', 'eimskip', 'sotrans', 'freightos', 'forto', 'zencargo', 'kuehne'],
      related: [
        { niche: 'manufacturing-b2b', reason: 'Nhà máy sản xuất & Công nghiệp B2B', weight: 0.90 },
        { niche: 'agri-export', reason: 'Doanh nghiệp xuất khẩu nông/thủy sản', weight: 0.88 },
        { niche: 'wholesale-food-b2b', reason: 'Kho hàng & Phân phối sỉ quốc tế', weight: 0.80 },
        { niche: 'construction', reason: 'Tổng thầu & Hạ tầng doanh nghiệp lớn', weight: 0.76 }
      ]
    },
    'agri-export': {
      label: 'Nông nghiệp, Thủy sản & Xuất khẩu',
      industries: [],
      synonyms: [
        'nong nghiep', 'agriculture', 'agri', 'nong san', 'organic', 'huu co',
        'thuy san', 'hai san', 'seafood', 'fishery', 'ca tra', 'pangasius', 'tom',
        'shrimp', 'hat dieu', 'cashew', 'ho tieu', 'tieu', 'pepper', 'gia vi',
        'spices', 'gao', 'rice', 'trai cay', 'phan bon', 'cay trong', 'chan nuoi',
        'thuoc thu y', 'gia cam', 'duoc lieu', 'thao duoc', 'herbal',
        'xuat khau nong san', 'xuat khau thuy san'
      ],
      inferSignals: ['nong nghiep', 'nong san', 'thuy san', 'hai san', 'seafood', 'visimex', 'vinh hoan', 'minh phu', 'phuc sinh', 'nongnghiepxanh'],
      related: [
        { niche: 'logistics-shipping', reason: 'Logistics & Doanh nghiệp xuất nhập khẩu', weight: 0.90 },
        { niche: 'manufacturing-b2b', reason: 'Nhà máy sản xuất & Đóng gói B2B', weight: 0.88 },
        { niche: 'wholesale-food-b2b', reason: 'Phân phối sỉ thực phẩm quốc tế', weight: 0.86 },
        { niche: 'food-gift', reason: 'Đặc sản & Quà tặng thực phẩm', weight: 0.84 }
      ]
    },
    'hospitality': {
      label: 'Khách sạn, Resort & Du lịch',
      industries: ['khach-san', 'du-lich'],
      synonyms: [
        'khach san', 'hotel', 'hotels', 'hospitality', 'resort', 'resorts',
        'nghi duong', 'homestay', 'villa nghi duong', 'du lich', 'travel',
        'tourism', 'tour', 'tours', 'trip', 'dat phong', 'booking', 'lu hanh',
        'travel agency', 've may bay', 'khu du lich', 'boutique hotel',
        'khu nghi duong', 'staycation'
      ],
      inferSignals: ['khach san', 'hotel', 'resort', 'nghi duong', 'du lich', 'tour', 'tourism', 'travel', 'fusion', 'peridot', 'silverland', 'soneva', 'salinda', 'papiu'],
      related: [
        { niche: 'event-decor', reason: 'Sự kiện, Gala & Tiệc cưới tại Resort', weight: 0.84 },
        { niche: 'beauty-spa', reason: 'Wellness, Spa & Thư giãn cao cấp', weight: 0.82 },
        { niche: 'real-estate', reason: 'BĐS nghỉ dưỡng & Biệt thự', weight: 0.76 }
      ]
    },
    'event-decor': {
      label: 'Sự kiện, Activation & Tiệc cưới',
      industries: ['su-kien', 'decor-su-kien', 'tiec-cuoi'],
      synonyms: [
        'su kien', 'event', 'events', 'event agency', 'activation', 'brand activation',
        'experiential', 'to chuc su kien', 'tiec cuoi', 'wedding', 'decor',
        'trang tri tiec', 'khai truong', 'khanh thanh', 'hoi nghi', 'hoi thao',
        'conference', 'mice', 'gala', 'gala dinner', 'year end party', 'yep',
        'tat nien', 'concert', 'le hoi', 'festival', 'am thanh anh sang'
      ],
      inferSignals: ['su kien', 'event', 'activation', 'tiec cuoi', 'decor', 'hoi nghi', 'gala', 'brand activation', 'experiential'],
      related: [
        { niche: 'agency-b2b', reason: 'Creative Agency & Truyền thông Thương hiệu', weight: 0.90 },
        { niche: 'hospitality', reason: 'Địa điểm tổ chức Khách sạn & Resort', weight: 0.80 },
        { niche: 'camera-photo', reason: 'Trình diễn Hình ảnh & Visual Nghệ thuật', weight: 0.72 }
      ]
    },
    'agency-b2b': {
      label: 'Agency, Pháp lý & Dịch vụ B2B',
      industries: ['phong-thuy', 'landing-page-lap-mang', 'lap-mang-fpt'],
      synonyms: [
        'agency', 'creative agency', 'marketing', 'marketing agency', 'quang cao',
        'advertising', 'digital marketing', 'seo', 'google ads', 'truyen thong',
        'communications', 'pr', 'branding', 'thiet ke thuong hieu',
        'dich vu doanh nghiep', 'tu van doanh nghiep', 'consulting',
        'luat', 'luat su', 'hang luat', 'law', 'law firm', 'lawyer', 'phap ly',
        'ke toan', 'accounting', 'tai chinh', 'phong thuy', 'lap mang',
        'vien thong', 'telecom', 'thiet ke web'
      ],
      inferSignals: ['marketing agency', 'brando', 'hang luat', 'law firm', 'google ads'],
      related: [
        { niche: 'event-decor', reason: 'Creative & Experiential Event Agency', weight: 0.90 },
        { niche: 'study-immigration', reason: 'Tư vấn Pháp lý Quốc tế & Phễu LeadGen', weight: 0.80 },
        { niche: 'education-training', reason: 'Đào tạo Digital & Phễu tư vấn dịch vụ', weight: 0.74 }
      ]
    }
  };

  function normalizeVN(str) {
    if (!str) return '';
    return String(str)
      .replace(/f\s*&\s*b/gi, ' fnb ')
      .replace(/e\s*-\s*commerce/gi, ' ecommerce ')
      .replace(/e\s*-\s*learning/gi, ' elearning ')
      .replace(/m\.i\.c\.e/gi, ' mice ')
      .replace(/eb\s*-\s*([35])/gi, ' eb$1 ')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .replace(/Đ/g, 'D')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, ' ')
      .trim();
  }

  function hasNormalizedPhrase(haystack, phrase) {
    if (!haystack || !phrase) return false;
    return (` ${haystack} `).includes(` ${phrase} `);
  }

  const ITEM_SEARCH_INDEX = new Map();
  // Từ điển từ vựng đã chuẩn hóa kèm độ ưu tiên để tự sửa lỗi gõ sai chính tả (Typo Rescue)
  const SEARCH_VOCAB_WEIGHTS = new Map();

  function registerVocabTokens(normStr, weight) {
    if (!normStr) return;
    normStr.split(' ').forEach(w => {
      if (w.length >= 3) {
        const prev = SEARCH_VOCAB_WEIGHTS.get(w) || 0;
        if (weight > prev) SEARCH_VOCAB_WEIGHTS.set(w, weight);
      }
    });
  }

  function buildSearchIndex() {
    ITEM_SEARCH_INDEX.clear();
    SEARCH_VOCAB_WEIGHTS.clear();

    // Nạp từ vựng ưu tiên cao từ đồ thị ngách và phong cách
    Object.values(SMART_NICHE_GRAPH).forEach(cfg => {
      (cfg.synonyms || []).forEach(syn => registerVocabTokens(normalizeVN(syn), 100));
      (cfg.inferSignals || []).forEach(sig => registerVocabTokens(normalizeVN(sig), 95));
    });
    Object.values(STYLE_FORMAT_CONCEPTS).forEach(sc => {
      (sc.triggers || []).forEach(tr => registerVocabTokens(normalizeVN(tr), 95));
    });

    WEBSITES_DATA.forEach(item => {
      const extraTags = ITEM_EXTRA_TAGS[String(item.id)] || '';
      const rawTags = item.search_tags || '';
      const shortIndLabel = getShortIndustryLabel(item);
      const domainBase = String(item.domain || '').split('.')[0].replace(/-/g, ' ');
      const nameNorm = normalizeVN(`${item.name} ${item.short_name} ${item.domain} ${domainBase}`);
      const tagsNorm = normalizeVN(`${extraTags} ${rawTags} ${item.tag || ''}`);
      const vibeNorm = normalizeVN(`${item.vibe_name || ''} ${item.vibe || ''}`);
      const metaNorm = normalizeVN(`${vibeNorm} ${shortIndLabel} ${item.industry} ${tagsNorm}`);
      const descNorm = normalizeVN(`${item.desc} ${item.location}`);
      const baseFullNorm = `${nameNorm} ${metaNorm} ${descNorm}`.trim();
      const headNorm = `${nameNorm} ${metaNorm}`.trim();

      // Tự động nhận diện các nhãn phong cách & định dạng website cho từng mẫu
      const styles = new Set();
      const autoStyleTokens = [];
      Object.entries(STYLE_FORMAT_CONCEPTS).forEach(([sKey, sCfg]) => {
        if (sCfg.detectInItem(item, baseFullNorm)) {
          styles.add(sKey);
          sCfg.triggers.forEach(tr => autoStyleTokens.push(normalizeVN(tr)));
        }
      });

      const styleNorm = autoStyleTokens.join(' ');
      const fullNorm = `${baseFullNorm} ${styleNorm}`.trim();
      const fullWords = Array.from(new Set(fullNorm.split(' ').filter(Boolean)));
      const nameWords = Array.from(new Set(nameNorm.split(' ').filter(Boolean)));
      const metaWords = Array.from(new Set(`${metaNorm} ${styleNorm}`.trim().split(' ').filter(Boolean)));
      const descWords = Array.from(new Set(descNorm.split(' ').filter(Boolean)));

      registerVocabTokens(nameNorm, 90);
      registerVocabTokens(metaNorm, 80);
      registerVocabTokens(descNorm, 50);

      const niches = new Set();
      let hasExplicitIndustry = false;

      Object.entries(SMART_NICHE_GRAPH).forEach(([nicheKey, cfg]) => {
        if (cfg.industries && cfg.industries.includes(item.industry)) {
          niches.add(nicheKey);
          hasExplicitIndustry = true;
        }
      });

      // Bổ sung ngách ngữ nghĩa từ tags (với ngành đã gán cứng) hoặc từ headNorm (với du-an-thuc-te)
      Object.entries(SMART_NICHE_GRAPH).forEach(([nicheKey, cfg]) => {
        if (!cfg.inferSignals) return;
        const sourceToCheck = hasExplicitIndustry ? tagsNorm : headNorm;
        if (sourceToCheck && cfg.inferSignals.some(sig => hasNormalizedPhrase(sourceToCheck, sig))) {
          niches.add(nicheKey);
        }
      });

      ITEM_SEARCH_INDEX.set(item.id, {
        nameNorm,
        vibeNorm,
        tagsNorm,
        metaNorm: `${metaNorm} ${styleNorm}`.trim(),
        descNorm,
        fullNorm,
        nameWords,
        metaWords,
        descWords,
        fullWords,
        styles,
        niches
      });
    });
  }

  // Khoảng cách Damerau-Levenshtein (bắt cả lỗi gõ thiếu, dư, sai phím và đảo 2 ký tự liền kề)
  function damerauLevenshtein(a, b, maxDist) {
    const la = a.length;
    const lb = b.length;
    if (Math.abs(la - lb) > maxDist) return maxDist + 1;
    const dp = Array.from({ length: la + 1 }, () => new Array(lb + 1).fill(0));
    for (let i = 0; i <= la; i++) dp[i][0] = i;
    for (let j = 0; j <= lb; j++) dp[0][j] = j;

    for (let i = 1; i <= la; i++) {
      let rowMin = maxDist + 1;
      for (let j = 1; j <= lb; j++) {
        const cost = a[i - 1] === b[j - 1] ? 0 : 1;
        let val = Math.min(
          dp[i - 1][j] + 1,
          dp[i][j - 1] + 1,
          dp[i - 1][j - 1] + cost
        );
        if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
          val = Math.min(val, dp[i - 2][j - 2] + 1);
        }
        dp[i][j] = val;
        if (val < rowMin) rowMin = val;
      }
      if (rowMin > maxDist) return maxDist + 1;
    }
    return dp[la][lb];
  }

  function hasExactOrPrefixInVocab(tok) {
    if (SEARCH_VOCAB_WEIGHTS.has(tok)) return true;
    if (tok.length >= 4) {
      for (const w of SEARCH_VOCAB_WEIGHTS.keys()) {
        if (w.startsWith(tok)) return true;
      }
    }
    return false;
  }

  function rescueQueryTypos(tokens) {
    let changed = false;
    const rescued = tokens.map(tok => {
      if (tok.length < 5 || /\d/.test(tok) || SEARCH_STOP_WORDS.has(tok)) return tok;
      if (hasExactOrPrefixInVocab(tok)) return tok;

      const maxDist = tok.length >= 8 ? 2 : 1;
      let bestWord = tok;
      let bestDist = maxDist + 1;
      let bestWeight = -1;

      for (const [cand, weight] of SEARCH_VOCAB_WEIGHTS.entries()) {
        if (cand.length < 4) continue;
        if (Math.abs(cand.length - tok.length) > maxDist) continue;
        // Ký tự đầu phải khớp (hoặc đảo 2 ký tự đầu) để tránh sửa nhầm sang từ khác nghĩa
        const sameStart = cand[0] === tok[0] || (cand.length >= 2 && cand[0] === tok[1] && cand[1] === tok[0]);
        if (!sameStart) continue;

        const d = damerauLevenshtein(tok, cand, maxDist);
        if (d <= maxDist) {
          if (d < bestDist || (d === bestDist && weight > bestWeight)) {
            bestDist = d;
            bestWord = cand;
            bestWeight = weight;
          }
        }
      }

      if (bestWord !== tok) changed = true;
      return bestWord;
    });

    return { tokens: rescued, changed };
  }

  function detectQueryStyles(normQuery) {
    const matchedStyles = [];
    const consumedWords = new Set();
    Object.entries(STYLE_FORMAT_CONCEPTS).forEach(([sKey, sCfg]) => {
      for (const tr of sCfg.triggers) {
        const normTr = normalizeVN(tr);
        if (hasNormalizedPhrase(normQuery, normTr)) {
          if (!matchedStyles.includes(sKey)) matchedStyles.push(sKey);
          normTr.split(' ').forEach(w => consumedWords.add(w));
        }
      }
    });
    return { matchedStyles, consumedWords };
  }

  function detectQueryNiches(normQuery, meaningfulTokens) {
    const matched = new Map();
    const consumedWordsByNiche = new Map();
    const querySet = new Set(normQuery.split(' ').filter(Boolean));

    const recordConsumed = (nKey, syn) => {
      if (!consumedWordsByNiche.has(nKey)) consumedWordsByNiche.set(nKey, new Set());
      const s = consumedWordsByNiche.get(nKey);
      syn.split(' ').filter(Boolean).forEach(w => s.add(w));
    };

    // Bước 1: Khớp cụm từ đồng nghĩa trực tiếp trong câu tìm kiếm
    Object.entries(SMART_NICHE_GRAPH).forEach(([nicheKey, cfg]) => {
      let bestScore = 0;
      cfg.synonyms.forEach(rawSyn => {
        const syn = normalizeVN(rawSyn);
        if (!syn) return;
        if (hasNormalizedPhrase(normQuery, syn)) {
          bestScore = Math.max(bestScore, syn.length * 12);
          recordConsumed(nicheKey, syn);
        } else {
          const synWords = syn.split(' ').filter(Boolean);
          if (synWords.length >= 2 && synWords.every(w => querySet.has(w))) {
            bestScore = Math.max(bestScore, syn.length * 8);
            recordConsumed(nicheKey, syn);
          }
        }
      });

      if (bestScore > 0) {
        matched.set(nicheKey, bestScore);
      }
    });

    // Bước 2: Fallback tiền tố khi người dùng đang gõ dở 1 từ khóa (>= 4 ký tự, vd: "photog", "nhiep", "furni")
    if (matched.size === 0 && meaningfulTokens.length > 0) {
      Object.entries(SMART_NICHE_GRAPH).forEach(([nicheKey, cfg]) => {
        let bestScore = 0;
        cfg.synonyms.forEach(rawSyn => {
          const syn = normalizeVN(rawSyn);
          const synWords = syn.split(' ').filter(Boolean);
          if (synWords.length === 1) {
            meaningfulTokens.forEach(tok => {
              if (tok === syn || (tok.length >= 4 && syn.startsWith(tok))) {
                bestScore = Math.max(bestScore, tok.length * 6);
                if (!consumedWordsByNiche.has(nicheKey)) consumedWordsByNiche.set(nicheKey, new Set());
                consumedWordsByNiche.get(nicheKey).add(tok);
              }
            });
          }
        });
        if (bestScore > 0) {
          matched.set(nicheKey, bestScore);
        }
      });
    }

    const sortedEntries = Array.from(matched.entries()).sort((a, b) => b[1] - a[1]);
    // Chỉ giữ các ngách có điểm tiệm cận ngách mạnh nhất để không kéo nhầm ngách phụ yếu
    const topScore = sortedEntries.length > 0 ? sortedEntries[0][1] : 0;
    const filteredKeys = sortedEntries
      .filter((entry, idx) => idx === 0 || entry[1] >= topScore * 0.65)
      .map(entry => entry[0]);

    const consumedWords = new Set();
    filteredKeys.forEach(k => {
      const ws = consumedWordsByNiche.get(k);
      if (ws) ws.forEach(w => consumedWords.add(w));
    });

    return { detectedNiches: filteredKeys, consumedWords };
  }

  function tokenMatchLevel(wordsList, haystackStr, tok) {
    if (!tok) return 0;
    if (hasNormalizedPhrase(haystackStr, tok)) return 2; // Khớp trọn từ
    if (tok.length >= 4 && wordsList && wordsList.some(w => w.startsWith(tok))) return 1; // Khớp tiền tố
    return 0;
  }

  function getIndustryRankMap() {
    const industryOrder = [];
    for (let i = WEBSITES_DATA.length - 1; i >= 0; i--) {
      const ind = WEBSITES_DATA[i].industry;
      if (!industryOrder.includes(ind)) industryOrder.push(ind);
    }
    return Object.fromEntries(industryOrder.map((ind, idx) => [ind, idx]));
  }

  function getSmartSearchResults() {
    if (ITEM_SEARCH_INDEX.size !== WEBSITES_DATA.length) {
      buildSearchIndex();
    }

    const rawQuery = currentSearchRaw || currentSearch;
    const origNormQuery = normalizeVN(rawQuery);
    const industryRank = currentIndustry === 'all' ? getIndustryRankMap() : null;

    if (!origNormQuery) {
      const baseList = WEBSITES_DATA.filter(item => {
        if (isPitchMode && !selectedPitchIds.has(item.id)) return false;
        if (currentIndustry !== 'all' && item.industry !== currentIndustry) return false;
        return true;
      });
      baseList.sort((a, b) => {
        const aCopied = copiedFbIds.has(String(a.id)) ? 1 : 0;
        const bCopied = copiedFbIds.has(String(b.id)) ? 1 : 0;
        if (bCopied !== aCopied) return bCopied - aCopied;
        if (industryRank) return (industryRank[a.industry] ?? 999) - (industryRank[b.industry] ?? 999);
        return 0;
      });
      return {
        direct: baseList,
        related: [],
        metaById: new Map(),
        detectedNiches: [],
        unlockedIndustry: false,
        correctedTo: ''
      };
    }

    const rawTokens = origNormQuery.split(' ').filter(Boolean);
    const rescueInfo = rescueQueryTypos(rawTokens);
    const activeTokens = rescueInfo.tokens;
    const normQuery = activeTokens.join(' ');
    const correctedTo = rescueInfo.changed ? normQuery : '';

    const meaningfulTokens = activeTokens.filter(t => t.length >= 2 && !SEARCH_STOP_WORDS.has(t));
    const queryTokens = meaningfulTokens.length > 0 ? meaningfulTokens : activeTokens;

    const { detectedNiches, consumedWords: nicheConsumedWords } = detectQueryNiches(normQuery, queryTokens);
    const { matchedStyles, consumedWords: styleConsumedWords } = detectQueryStyles(normQuery);

    // Các từ khóa bổ nghĩa (địa điểm, chất liệu, phong cách, thương hiệu phụ...) nằm ngoài từ khóa nhận diện ngách chính
    const qualifierTokens = detectedNiches.length > 0
      ? queryTokens.filter(t => !nicheConsumedWords.has(t))
      : [];

    const matchesPhraseOrPrefix = (wordsList, haystack, q) => {
      if (!haystack || !q) return 0;
      if (hasNormalizedPhrase(haystack, q)) return 2;
      if (!q.includes(' ') && q.length >= 4 && wordsList && wordsList.some(w => w.startsWith(q))) return 1;
      return 0;
    };

    // Bản đồ ngách liên quan (Cận ngách)
    const relatedNicheMap = new Map();
    detectedNiches.forEach((nKey, idx) => {
      const cfg = SMART_NICHE_GRAPH[nKey];
      if (!cfg || !cfg.related) return;
      const decay = idx === 0 ? 1 : 0.78;
      cfg.related.forEach(rel => {
        if (detectedNiches.includes(rel.niche)) return;
        const score = rel.weight * decay;
        const prev = relatedNicheMap.get(rel.niche);
        if (!prev || score > prev.score) {
          relatedNicheMap.set(rel.niche, { score, reason: rel.reason });
        }
      });
    });

    const pool = WEBSITES_DATA.filter(item => {
      if (isPitchMode && !selectedPitchIds.has(item.id)) return false;
      return true;
    });

    const rawDirect = [];
    const relatedCandidates = [];
    const metaById = new Map();

    const itemMatchesQualifier = (idxData) => {
      if (qualifierTokens.length === 0) return true;
      // Kiểm tra style concept trước (vd: "nội thất minimalist" khớp với mẫu có nhãn "Tối giản")
      const remainingAfterStyle = matchedStyles.length > 0 && matchedStyles.every(s => idxData.styles.has(s))
        ? qualifierTokens.filter(t => !styleConsumedWords.has(t))
        : qualifierTokens;
      return remainingAfterStyle.every(t => tokenMatchLevel(idxData.fullWords, idxData.fullNorm, t) > 0);
    };

    pool.forEach(item => {
      const idxData = ITEM_SEARCH_INDEX.get(item.id);
      if (!idxData) return;

      let directScore = 0;
      let matchKind = '';
      let matchedNicheLabel = '';

      // Tầng 1A: Khớp cụm từ trực tiếp trên Tên / Meta+Tags / Mô tả
      const nameHit = matchesPhraseOrPrefix(idxData.nameWords, idxData.nameNorm, normQuery);
      const metaHit = matchesPhraseOrPrefix(idxData.metaWords, idxData.metaNorm, normQuery);
      const descHit = matchesPhraseOrPrefix(idxData.descWords, idxData.descNorm, normQuery);

      if (nameHit > 0) {
        directScore = nameHit === 2 ? 145 : 122;
        matchKind = 'literal';
      } else if (metaHit > 0) {
        directScore = metaHit === 2 ? 112 : 94;
        matchKind = 'literal';
      } else if (descHit > 0) {
        directScore = descHit === 2 ? 90 : 78;
        matchKind = 'literal';
      }

      // Tầng 1B: Khớp toàn bộ các từ khóa thành phần (Multi-token AND match, kể cả khi kết hợp nhiều chiều)
      if (directScore === 0 && queryTokens.length >= 2 && detectedNiches.length === 0) {
        const levels = queryTokens.map(t => tokenMatchLevel(idxData.fullWords, idxData.fullNorm, t));
        if (levels.every(lv => lv > 0)) {
          const exactCount = levels.filter(lv => lv === 2).length;
          directScore = 84 + exactCount * 4;
          matchKind = 'token';
        }
      }

      // Tầng 1C: Tìm thuần theo Phong cách / Định dạng website (vd: "minimalist", "dark mode", "landing page")
      if (directScore === 0 && detectedNiches.length === 0 && matchedStyles.length > 0) {
        const extraNonStyle = queryTokens.filter(t => !styleConsumedWords.has(t));
        if (matchedStyles.every(s => idxData.styles.has(s)) &&
            extraNonStyle.every(t => tokenMatchLevel(idxData.fullWords, idxData.fullNorm, t) > 0)) {
          const inVibe = matchedStyles.some(s =>
            STYLE_FORMAT_CONCEPTS[s].triggers.some(tr => hasNormalizedPhrase(idxData.vibeNorm, normalizeVN(tr)))
          );
          directScore = inVibe ? 104 : 86;
          matchKind = 'style';
          matchedNicheLabel = matchedStyles.map(s => STYLE_FORMAT_CONCEPTS[s].label).join(' + ');
        }
      }

      // Tầng 2: Khớp cùng Ngách Ngữ Nghĩa (Micro-Niche Isolation)
      let inDetectedNiche = false;
      for (let i = 0; i < detectedNiches.length; i++) {
        const nKey = detectedNiches[i];
        if (idxData.niches.has(nKey)) {
          inDetectedNiche = true;
          const nicheScore = i === 0 ? 78 : 66;
          if (nicheScore > directScore) {
            directScore = nicheScore;
            matchKind = 'niche';
            matchedNicheLabel = SMART_NICHE_GRAPH[nKey].label;
          } else if (!matchedNicheLabel) {
            matchedNicheLabel = SMART_NICHE_GRAPH[nKey].label;
          }
          break;
        }
      }

      const passesQualifier = itemMatchesQualifier(idxData);

      if (directScore > 0) {
        // Cộng điểm chi tiết theo vị trí khớp của từng token để xếp mẫu sát nhất lên số 1
        queryTokens.forEach(t => {
          if (tokenMatchLevel(idxData.nameWords, idxData.nameNorm, t) > 0) directScore += 14;
          else if (tokenMatchLevel(idxData.metaWords, idxData.metaNorm, t) > 0) directScore += 8;
          else if (tokenMatchLevel(idxData.descWords, idxData.descNorm, t) > 0) directScore += 4;
        });
        if (passesQualifier && qualifierTokens.length > 0) {
          directScore += 32;
        }
        if (currentIndustry !== 'all' && item.industry === currentIndustry) {
          directScore += 6;
        }

        rawDirect.push({
          item,
          idxData,
          directScore,
          matchKind,
          matchedNicheLabel,
          inDetectedNiche,
          passesQualifier
        });
        return;
      }

      // Tầng 3: Mẫu Cận Ngách / Cùng Cấu Trúc Chuyển Đổi
      let bestRelScore = 0;
      let bestRelReason = '';
      idxData.niches.forEach(nKey => {
        const relInfo = relatedNicheMap.get(nKey);
        if (relInfo && relInfo.score > bestRelScore) {
          bestRelScore = relInfo.score;
          bestRelReason = relInfo.reason;
        }
      });

      if (bestRelScore > 0) {
        const styleHits = queryTokens.filter(t => tokenMatchLevel(idxData.fullWords, idxData.fullNorm, t) > 0).length;
        const totalRelScore = Math.round(bestRelScore * 100) + styleHits * 8;
        metaById.set(item.id, {
          score: totalRelScore,
          badgeType: 'related',
          badgeText: `💡 ${bestRelReason}`
        });
        relatedCandidates.push(item);
      }
    });

    // Lọc tinh đa chiều (Compound Qualifier Refinement):
    // Nếu người dùng gõ "Ngách + Điều kiện phụ" (vd: "sự kiện dark mode", "khách sạn phú quốc", "landing page ô tô")
    // và có ít nhất 1 mẫu thỏa mãn cả hai, chỉ giữ mẫu thỏa mãn cả hai ở Khớp đúng, chuyển phần còn lại của ngách xuống Gần ngách!
    const hasStrictCompoundMatches = qualifierTokens.length > 0 && rawDirect.some(entry => entry.passesQualifier);
    const directCandidates = [];

    rawDirect.forEach(entry => {
      if (hasStrictCompoundMatches && !entry.passesQualifier) {
        const fallbackLabel = entry.matchedNicheLabel || getShortIndustryLabel(entry.item);
        metaById.set(entry.item.id, {
          score: 115 + (entry.directScore % 20),
          badgeType: 'related',
          badgeText: `💡 Cùng ngách: ${fallbackLabel}`
        });
        relatedCandidates.push(entry.item);
        return;
      }

      const badgeText = (entry.matchKind === 'niche' && entry.matchedNicheLabel)
        ? `🎯 Ngách: ${entry.matchedNicheLabel}`
        : (entry.matchKind === 'style' && entry.matchedNicheLabel)
          ? `✨ Phong cách: ${entry.matchedNicheLabel}`
          : '';

      metaById.set(entry.item.id, {
        score: entry.directScore,
        badgeType: 'direct',
        badgeText
      });
      directCandidates.push(entry.item);
    });

    const sortByScoreThenCopied = (a, b) => {
      const sa = metaById.get(a.id)?.score || 0;
      const sb = metaById.get(b.id)?.score || 0;
      if (sb !== sa) return sb - sa;
      const aCopied = copiedFbIds.has(String(a.id)) ? 1 : 0;
      const bCopied = copiedFbIds.has(String(b.id)) ? 1 : 0;
      return bCopied - aCopied;
    };

    directCandidates.sort(sortByScoreThenCopied);
    relatedCandidates.sort(sortByScoreThenCopied);

    return {
      direct: directCandidates,
      related: relatedCandidates.slice(0, 12),
      metaById,
      detectedNiches,
      unlockedIndustry: !isPitchMode && currentIndustry !== 'all',
      correctedTo
    };
  }"""


def main():
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. Enrich WEBSITES_DATA with bilingual search_tags for 100% of items
    data_match = re.search(r"(const\s+WEBSITES_DATA\s*=\s*)(\[\s*\{.*?\}\s*\])(;)", html, re.S)
    if not data_match:
        raise RuntimeError("Could not locate WEBSITES_DATA in index.html")

    websites = json.loads(data_match.group(2))
    for item in websites:
        item["search_tags"] = build_item_tags(item)

    assert len(websites) >= 124, f"Expected >= 124 items, got {len(websites)}"
    missing_tags = [w["id"] for w in websites if not w.get("search_tags") or len(w["search_tags"].split()) < 6]
    assert not missing_tags, f"Items with insufficient search_tags: {missing_tags}"

    formatted_json = json.dumps(websites, ensure_ascii=False, indent=4)
    # Match indentation style in index.html (2 spaces before array items if needed, json.dumps indent=4 matches lines 2658-2676!)
    html = html[:data_match.start()] + data_match.group(1) + formatted_json + data_match.group(3) + html[data_match.end():]

    # 2. Replace Smart Search JS engine block
    engine_pattern = re.compile(
        r"  // BỘ MÁY TÌM KIẾM[^\n]*\n.*?  // LẤY DANH SÁCH WEBSITE ĐANG HIỂN THỊ",
        re.S,
    )
    if not engine_pattern.search(html):
        raise RuntimeError("Could not locate Smart Search engine block in index.html")

    html = engine_pattern.sub(
        lambda _: SMART_SEARCH_V2_JS + "\n\n  // LẤY DANH SÁCH WEBSITE ĐANG HIỂN THỊ",
        html,
        count=1,
    )

    # 3. Update search placeholder & subheading & typo banner feedback
    html = html.replace(
        'placeholder="Tìm tên, ngành nghề hoặc nhu cầu (vd: đồ ăn, bds, spa...)"',
        'placeholder="Tìm tên, ngành, tiếng Anh hoặc phong cách (vd: photo, đồ ăn, luxury, bds...)"',
    )
    html = html.replace(
        "subHeadingEl.textContent = 'Tự động nhận diện ngách, từ đồng nghĩa tiếng Việt và gợi ý mẫu cận ngách liên quan';",
        "subHeadingEl.textContent = 'Tự động nhận diện song ngữ Anh – Việt, phong cách giao diện, sửa lỗi gõ sai và gợi ý mẫu cận ngách';",
    )
    html = html.replace(
        "const { direct, related, metaById, detectedNiches, unlockedIndustry } = getSmartSearchResults();",
        "const { direct, related, metaById, detectedNiches, unlockedIndustry, correctedTo } = getSmartSearchResults();",
    )
    html = html.replace(
        "const nicheNote = nicheLabels.length > 0\n          ? ` • Nhận diện ngách: <strong>${escapeHtml(nicheLabels.join(', '))}</strong>`\n          : '';",
        "const typoNote = correctedTo\n          ? ` • Tự hiểu: <strong>\"${escapeHtml(correctedTo)}\"</strong>`\n          : '';\n        const nicheNote = nicheLabels.length > 0\n          ? ` • Nhận diện ngách: <strong>${escapeHtml(nicheLabels.join(', '))}</strong>`\n          : '';",
    )
    html = html.replace(
        "<span>🔍 ${scopeText}${nicheNote} — Khớp đúng:",
        "<span>🔍 ${scopeText}${typoNote}${nicheNote} — Khớp đúng:",
    )

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"[OK] Successfully enriched {len(websites)}/{len(websites)} websites and upgraded Smart Search V2 in index.html.")


if __name__ == "__main__":
    main()
