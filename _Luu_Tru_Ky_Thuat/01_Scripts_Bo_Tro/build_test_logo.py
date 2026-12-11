# -*- coding: utf-8 -*-
import os

BASE_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
TEST_PATH = os.path.join(BASE_DIR, "test_logo.html")

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    html = f.read()

# Thay title để dễ phân biệt tab test
html = html.replace(
    "<title>WebVault — Thư Viện Mẫu Website Cao Cấp</title>",
    "<title>[TEST LOGO] WebVault — Chọn Mẫu Logo</title>",
    1,
)

switcher_css_and_html = """
<!-- LOGO TEST SWITCHER WIDGET -->
<style>
  .logo-test-dock {
    position: fixed;
    bottom: 18px;
    right: 18px;
    z-index: 9999;
    background: rgba(16, 16, 22, 0.96);
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 14px;
    padding: 12px 14px;
    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65);
    color: #f4f4f5;
    font-family: 'Inter', sans-serif;
    max-width: calc(100vw - 36px);
    width: 680px;
  }
  .logo-test-dock.collapsed .logo-test-body {
    display: none;
  }
  .logo-test-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  .logo-test-title {
    font-size: 13px;
    font-weight: 700;
    color: #fff;
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .logo-test-badge {
    font-size: 11px;
    font-weight: 700;
    background: rgba(255, 59, 48, 0.18);
    color: #ff6b5b;
    border: 1px solid rgba(255, 59, 48, 0.35);
    padding: 2px 8px;
    border-radius: 6px;
  }
  .logo-test-toggle-btn {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    color: #fff;
    font-size: 11.5px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 7px;
    cursor: pointer;
  }
  .logo-test-toggle-btn:hover {
    background: rgba(255, 255, 255, 0.16);
  }
  .logo-test-body {
    margin-top: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .logo-options-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 8px;
  }
  .logo-opt-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    padding: 8px 6px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.04);
    border: 1.5px solid rgba(255, 255, 255, 0.1);
    color: #d4d4d8;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .logo-opt-btn:hover {
    background: rgba(255, 255, 255, 0.09);
    border-color: rgba(255, 255, 255, 0.28);
    color: #fff;
  }
  .logo-opt-btn.active {
    background: rgba(255, 59, 48, 0.14);
    border-color: #ff3b30;
    color: #fff;
    box-shadow: 0 0 0 1px rgba(255, 59, 48, 0.3);
  }
  .logo-opt-thumb {
    width: 38px;
    height: 38px;
    border-radius: 8px;
    object-fit: cover;
    background: #09090b;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 16px;
    color: #fff;
  }
  .logo-opt-thumb.is-orig {
    background: linear-gradient(135deg, #ff3b30, #ff6b5b);
  }
  .logo-controls-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    padding-top: 8px;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    font-size: 11.5px;
    color: #a1a1aa;
  }
  .logo-ctrl-group {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }
  .logo-pill-btn {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #e4e4e7;
    padding: 4px 9px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
  }
  .logo-pill-btn.active {
    background: #ff3b30;
    border-color: #ff3b30;
    color: #fff;
  }
  .brand-logo-badge.logo-img-mode {
    background: transparent !important;
    box-shadow: none !important;
    padding: 0;
    overflow: hidden;
    flex-shrink: 0;
  }
  .brand-logo-badge.logo-img-mode img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
  .brand-logo-badge.logo-img-mode.style-contain img {
    object-fit: contain;
  }
  @media (max-width: 720px) {
    .logo-test-dock {
      left: 12px;
      right: 12px;
      bottom: 12px;
      width: auto;
    }
    .logo-options-grid {
      grid-template-columns: repeat(4, minmax(0, 1fr));
    }
  }
</style>

<div class="logo-test-dock" id="logoTestDock">
  <div class="logo-test-header">
    <div class="logo-test-title">
      <span>Duyệt Logo Website</span>
      <span class="logo-test-badge" id="logoCurrentLabel">Đang xem: Mẫu 1</span>
    </div>
    <button type="button" class="logo-test-toggle-btn" id="logoDockToggleBtn" onclick="toggleLogoDock()">Thu gọn</button>
  </div>

  <div class="logo-test-body">
    <div class="logo-options-grid" id="logoOptionsGrid">
      <button type="button" class="logo-opt-btn" data-id="orig" onclick="applyTestLogo('orig')">
        <div class="logo-opt-thumb is-orig">W</div>
        <span>Gốc</span>
      </button>
      <button type="button" class="logo-opt-btn active" data-id="1" onclick="applyTestLogo('1')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_1.png" alt="Mẫu 1">
        <span>Mẫu 1</span>
      </button>
      <button type="button" class="logo-opt-btn" data-id="2" onclick="applyTestLogo('2')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_2.jpg" alt="Mẫu 2">
        <span>Mẫu 2</span>
      </button>
      <button type="button" class="logo-opt-btn" data-id="3" onclick="applyTestLogo('3')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_3.png" alt="Mẫu 3">
        <span>Mẫu 3</span>
      </button>
      <button type="button" class="logo-opt-btn" data-id="4" onclick="applyTestLogo('4')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_4.jpg" alt="Mẫu 4">
        <span>Mẫu 4</span>
      </button>
      <button type="button" class="logo-opt-btn" data-id="5" onclick="applyTestLogo('5')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_5.jpg" alt="Mẫu 5">
        <span>Mẫu 5</span>
      </button>
      <button type="button" class="logo-opt-btn" data-id="6" onclick="applyTestLogo('6')">
        <img class="logo-opt-thumb" src="_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_6.jpg" alt="Mẫu 6">
        <span>Mẫu 6</span>
      </button>
    </div>

    <div class="logo-controls-row">
      <div class="logo-ctrl-group">
        <span>Cỡ logo:</span>
        <button type="button" class="logo-pill-btn" data-size="32" onclick="setLogoSize(32)">32px</button>
        <button type="button" class="logo-pill-btn active" data-size="38" onclick="setLogoSize(38)">38px</button>
        <button type="button" class="logo-pill-btn" data-size="44" onclick="setLogoSize(44)">44px</button>
        <button type="button" class="logo-pill-btn" data-size="52" onclick="setLogoSize(52)">52px</button>
        <button type="button" class="logo-pill-btn" data-size="75" onclick="setLogoSize(75)">75px</button>
      </div>
      <div class="logo-ctrl-group">
        <span>Bo góc:</span>
        <button type="button" class="logo-pill-btn active" data-shape="rounded" onclick="setLogoShape('rounded')">Bo 8px</button>
        <button type="button" class="logo-pill-btn" data-shape="circle" onclick="setLogoShape('circle')">Tròn</button>
        <button type="button" class="logo-pill-btn" data-shape="contain" onclick="setLogoShape('contain')">Nguyên khung</button>
      </div>
    </div>
  </div>
</div>

<script>
  const TEST_LOGOS = {
    'orig': { label: 'Gốc (Chữ W đỏ)', src: null },
    '1': { label: 'Mẫu 1 (Chữ W cầu vồng)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_1.png' },
    '2': { label: 'Mẫu 2 (Trình duyệt + Con trỏ)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_2.jpg' },
    '3': { label: 'Mẫu 3 (Chữ W cầu vồng)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_3.png' },
    '4': { label: 'Mẫu 4 (3 Thiết bị Responsive)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_4.jpg' },
    '5': { label: 'Mẫu 5 (Xếp quạt thẻ web)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_5.jpg' },
    '6': { label: 'Mẫu 6 (Khối lục giác 3D)', src: '_Luu_Tru_Ky_Thuat/02_Screenshots_Debug_Va_Khao_Sat/logo_test/logo_6.jpg' }
  };

  let currentTestLogoId = '1';
  let currentLogoSize = 38;
  let currentLogoShape = 'rounded';

  function toggleLogoDock() {
    const dock = document.getElementById('logoTestDock');
    const btn = document.getElementById('logoDockToggleBtn');
    const collapsed = dock.classList.toggle('collapsed');
    btn.textContent = collapsed ? 'Mở bảng chọn' : 'Thu gọn';
  }

  function applyTestLogo(id) {
    currentTestLogoId = id;
    document.querySelectorAll('.logo-opt-btn').forEach(b => {
      b.classList.toggle('active', b.dataset.id === id);
    });
    const info = TEST_LOGOS[id] || TEST_LOGOS['orig'];
    document.getElementById('logoCurrentLabel').textContent = 'Đang xem: ' + info.label;
    renderAllLogoBadges();
    updateTestFavicon(info.src);
  }

  function setLogoSize(px) {
    currentLogoSize = px;
    document.querySelectorAll('[data-size]').forEach(b => {
      b.classList.toggle('active', Number(b.dataset.size) === px);
    });
    renderAllLogoBadges();
  }

  function setLogoShape(shape) {
    currentLogoShape = shape;
    document.querySelectorAll('[data-shape]').forEach(b => {
      b.classList.toggle('active', b.dataset.shape === shape);
    });
    renderAllLogoBadges();
  }

  function renderAllLogoBadges() {
    const info = TEST_LOGOS[currentTestLogoId] || TEST_LOGOS['orig'];
    const badges = document.querySelectorAll('.brand-logo-badge');
    badges.forEach(badge => {
      const isMobile = !!badge.closest('.mobile-brand-mini');
      const targetSize = isMobile ? Math.min(currentLogoSize, 34) : currentLogoSize;

      if (!info.src) {
        badge.classList.remove('logo-img-mode', 'style-contain');
        badge.style.width = (isMobile ? 28 : targetSize) + 'px';
        badge.style.height = (isMobile ? 28 : targetSize) + 'px';
        badge.style.borderRadius = currentLogoShape === 'circle' ? '50%' : '8px';
        badge.textContent = 'W';
      } else {
        badge.classList.add('logo-img-mode');
        badge.classList.toggle('style-contain', currentLogoShape === 'contain');
        badge.style.width = targetSize + 'px';
        badge.style.height = targetSize + 'px';
        badge.style.borderRadius = currentLogoShape === 'circle' ? '50%' : (currentLogoShape === 'contain' ? '4px' : '8px');
        badge.innerHTML = '<img src="' + info.src + '" alt="WebVault Logo">';
      }
    });
  }

  function updateTestFavicon(src) {
    const links = document.querySelectorAll('link[rel="icon"], link[rel="apple-touch-icon"]');
    links.forEach(link => {
      if (!link.dataset.origHref) link.dataset.origHref = link.getAttribute('href');
      link.setAttribute('href', src || link.dataset.origHref);
    });
  }

  // Khởi tạo mặc định Mẫu 1 để xem ngay khi mở trang
  applyTestLogo('1');
</script>
</body>
"""

assert "</body>" in html, "Không tìm thấy thẻ </body> trong index.html"
html = html.replace("</body>", switcher_css_and_html, 1)

with open(TEST_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("Đã tạo thành công:", TEST_PATH)
