import re
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from bs4 import BeautifulSoup
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

RAW_DATA = """
- BDS Công Viên Tâm Linh Lạc Hồng Viên: https://landing.havanvan.id.vn/lac-hong-vien
Giải pháp AI Livestream KOL/KOC: Ilive.vtvcab.online
Đi Vô Tư Tại Nhật Bản Cùng CarefreeGo (Tour Du Lịch Nhật Bản): https://www.carefreegojp.com/
Giải pháp AI Livestream KOL/KOC: https://livestream.happyglobal.click/
- Dự án BĐS Niko: https://www.nikogarden.vn/, https://www.nikotower.vn/
Công ty kiến trúc xây dựng: https://landing.havanvan.id.vn/palm
Du học ngắn hạn: explorer.fec.edu.vn
Dạy bằng lái xe: https://banglaixegiadinh.com/
trungthu.hafood.vn
- Spa Massage: https://amorspadanang.com/
https://landing.havanvan.id.vn/phan-than-so
- Khóa học Sale Master:  https://salemaster.pfn.vn/
- Nối mi: https://eyelashdanang.com/
https://3mproshops.vn/
- Spa Massage: https://amorspadanang.com/
- BĐS - Lumiere Prime Hills: https://landing.havanvan.id.vn/globalgatedemo
- Dịch vụ chụp ảnh: https://landing.havanvan.id.vn/dich-vu-chup-anh-phuclee
- Dịch vụ chụp ảnh: https://landing.havanvan.id.vn/dich-vu-chup-anh-phuclee
- Khoá Học X2 Doanh Số Nhà Thuốc: https://khoahoc.dotphadoanhsonhathuoc.com/
- Ghế tựa ô tô: https://landing.havanvan.id.vn/ghe-tua-oto-2
https://www.vinhomeshalong.info/
- Nail & Spa: https://www.sunamdanang.com/
https://landing.havanvan.id.vn/cloneclanca
https://landing.havanvan.id.vn/democlone
Khóa tiếng anh IELTS cấp tốc - IKES: https://landing.havanvan.id.vn/demokesielts
Phần mềm quảng lý F&B - Saas: https://landing.havanvan.id.vn/van-ipos-2
Khóa học đột phá bán hàng: https://landing.havanvan.id.vn/ban-hang-dot-pha
Dịch vụ vận hành sàn tiktok, thuê tkqc facebook ads, google ads: https://landing.havanvan.id.vn/happy-global
Đi Vô Tư Tại Nhật Bản Cùng CarefreeGo (Tour Du Lịch Nhật Bản): https://www.carefreegojp.com/
- BDS Bất động sản Vinhome Hạ Long Xanh: https://halongxanh.quangninh.vn
https://www.wearegreatest.com/
- Viên Thải Độc Ruột Ego Pure: https://landing.havanvan.id.vn/ege-pure
Chai hít kích dục - sinh lý: https://www.poppertayninh.vn/
- Du học đức: https://www.duhocngheducgla.com/
- BDS DreamGardenCity (Wordpress): dreamlands.com.vn - http://preview.ldpdemo.com/69281527ca534900123bf512
- Dịch vụ Content xây dựng THCN bằng AI: https://landing.havanvan.id.vn/personal-ver2
- BDS Công Viên Tâm Linh Lạc Hồng Viên: https://landing.havanvan.id.vn/lac-hong-vien
- Remarketing BDS MT EastMark City: https://landing.havanvan.id.vn/mt1, https://landing.havanvan.id.vn/mt2
- Nước Hoa YZS Solid Perfume: https://landing.havanvan.id.vn/nuoc-hoa-yzs
- BDS MT EastMark City: https://landing.havanvan.id.vn/mteastmark-ver2
- Khóa học miễn phí năng lượng số: https://landing.havanvan.id.vn/nang-luong-so-2
- Dạy bằng lái xe: https://www.hoclaixeotob1b2.com/
- Bất động sản VinHome: vinhomesparadisecity.com
Du học ngắn hạn: explorer.fec.edu.vn
- Trà cỏ mây cải thiện sinh lý: https://landing.havanvan.id.vn/demo-tra-thao-duoc
- Khóa học kiến trúc sư: https://landing.havanvan.id.vn/kien-truc-su-cap-2
- BĐS Sun Feliza Suites Cầu Giấy: https://landing.havanvan.id.vn/sunfeliza
- Khóa học tài chính chạy nợ nâng cao: https://landing.havanvan.id.vn/chay-no-nang-cao
- Dự án BĐS - The Fullton: https://landing.havanvan.id.vn/the-fullton
- Thanh Canxi Ván Sữa Hữu Cơ: https://landing.havanvan.id.vn/kjmaloe
- Bánh trung thu cho doanh nghiệp 2025: https://landing.havanvan.id.vn/haduy-trung-thu-2025
- Giới thiệu doanh nghiệp: https://landing.havanvan.id.vn/viet-minh-global
- Chứng chỉ tiếng anh: https://landing.havanvan.id.vn/vstep
- Khóa học AI X10 Hiệu Suất Doanh Nghiệp: https://landing.havanvan.id.vn/khoa-hoc-ai-duong-thanh-son
- Khóa Học Kinh Doanh Mô Hình Tiêu Dùng Xanh: https://landing.havanvan.id.vn/demo-khoa-hoc-tieu-dung-xanh
- BĐS - Lumiere Prime Hills: https://landing.havanvan.id.vn/demo-lumiere-prime-hills
- Dịch vụ tư vấn biển số xe phong thuỷ: https://landing.havanvan.id.vn/gia-trang-gatsign
- Giải Pháp Theo Dõi Đóng Hàng Camera VPack: https://landing.havanvan.id.vn/vpack
- Trung tâm tiếng anh HDI: https://landing.havanvan.id.vn/hdi-demo
- Khoá học kinh doanh hệ thống: https://landing.havanvan.id.vn/kinh-doanh-1000x
- Khoá học thiết kế video AI: https://www.dinhanmmo.com/khoa-hoc-thiet-ke-video-ai
- Huấn luyện vóc dáng: https://www.kenfitpro.com/60-ngay-lot-xac
- Vòng quay may mắn: http://quatang.nongnghiepdemen.vn/qua-tang-1
- Bất động sản - Kiều:  https://landing.havanvan.id.vn/ki-ta
- Khoá Học X2 Doanh Số Nhà Thuốc: https://khoahoc.dotphadoanhsonhathuoc.com/
- Nail & Spa: https://www.sunamdanang.com/
Thẻ ví cộng đồng: card.kubicard.com
- Khóa học tiếng anh học sinh/sinh viên: https://www.havanvan.id.vn/tieng-anh-dau-xanh
unstudio.vn
- Viên giải bia rượu: https://landing.havanvan.id.vn/giai-bia-ruou-demo-final
- Quần âu cao cấp: https://landing.havanvan.id.vn/quan-ao-nam-cao-cap-2
- BĐS - Vinhome Wonder City: landing.havanvan.id.vn/vinhome-wonder-city-demo
- Tour du lịch: https://namninh.vansuthongtravel.vn/
- Bộ dao nhập khẩu: https://www.bodaonhapkhau.com/
Sách thẩm mỹ: https://www.sachfillerbotox.com/
Bất động sản: https://www.vinhomesdanphuong.online
https://vantai.thanhhungchuyennha.com/
https://phuongdongland.vn/vinhomes-global-gate
Prodfile: gialoi.com.vn/business-profile
https://www.wearegreatest.com/
Chai hít kích dục - sinh lý: https://www.poppertayninh.vn/
Tóc giả: https://landing.havanvan.id.vn/toc-gia
- Khoá Học Điều Quan Trọng Nhất: https://www.dieuquantrongnhat.com/
- Du học đức: https://www.duhocngheducgla.com/
- Sách cải thiện trí nhớ: https://landing.havanvan.id.vn/demo-sach-ghi-nho
https://www.teamnhatue.com/seminar-x888
https://www.nentangdinhtuyenyoga.com/
http://www.mlsthammy.click/
Du học ngắn hạn: https://traihequocte.fec.edu.vn/
https://www.tiktokagency.vn/coach-tiktok-ads
- Khoá học BẺ KHOÁ BÍ QUYẾT THÀNH CÔNG TRONG ĐẦU TƯ TÀI CHÍNH: https://landing.havanvan.id.vn/demo-tai-chinh
https://www.noithathuyhoang.com/
https://sunvalue.dinhgiatructuyen.com.vn/
https://anphatwindoor.noithatap.com/
Khóa học Piano: https://www.phimartcenter.com/
unstudio.vn
https://www.beyondda.com/dien-thoai-i16-pro
https://khuyenmai.hilo.com.vn/
kubicard.com/
dongphuc.thientrang.vn
www.mermarcourse.com/
https://www.chovayquaicloud.com
https://vn.passio.eco/idollive (Ecomobi)
https://newgatedental.com
"https://landing.havanvan.id.vn/suaomikami1
https://landing.havanvan.id.vn/suaomikami2"
unstudio.vn
https://tuyendung.minhtamkhaisang.vn/massage-dau
https://tuyendung.minhtamkhaisang.com/vali
https://www.denmaxem.shop/thien-loc-mat-ong
http://www.shopnoidianhatchatluong.com
https://www.laundrycleans.com
https://www.visinhaquarista.com
https://www.visinhaquarista.com
https://www.diorstore.asia
event.batgialoi.vn/eng
event.batgialoi.vn/eng
"""

def parse_entries(raw_text):
    entries = []
    seen_urls = set()
    url_pattern = re.compile(r'(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s,"]*)?')

    for line in raw_text.splitlines():
        line = line.strip().strip('"').strip()
        if not line or line == '-':
            continue
        if line.startswith('- '):
            line = line[2:].strip()

        matches = list(url_pattern.finditer(line))
        if not matches:
            continue

        # Extract project name (text before the first URL, cleaned up)
        first_url_start = matches[0].start()
        project_name = line[:first_url_start].strip(' :-–')
        if not project_name:
            project_name = "(Không có tiêu đề)"

        for m in matches:
            raw_url = m.group(0).strip('.,;)"\'')
            norm_url = raw_url if raw_url.startswith(('http://', 'https://')) else f'https://{raw_url}'
            # Normalize trailing slash for deduplication
            dedup_key = norm_url.rstrip('/').lower()
            if dedup_key not in seen_urls:
                seen_urls.add(dedup_key)
                entries.append({
                    'project': project_name,
                    'raw_url': raw_url,
                    'url': norm_url
                })
    return entries

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
}

def check_url(item):
    url = item['url']
    result = {
        **item,
        'status': 'Chết',
        'http_code': '',
        'title': '',
        'final_url': '',
        'note': ''
    }
    try:
        resp = requests.get(url, headers=HEADERS, timeout=12, allow_redirects=True, verify=False)
        result['http_code'] = str(resp.status_code)
        result['final_url'] = resp.url
        if 200 <= resp.status_code < 400:
            result['status'] = 'Live'
            try:
                soup = BeautifulSoup(resp.text[:15000], 'html.parser')
                if soup.title and soup.title.string:
                    result['title'] = ' '.join(soup.title.string.split())[:120]
            except Exception:
                pass
            if resp.url.rstrip('/').lower() != url.rstrip('/').lower():
                result['note'] = f'Chuyển hướng tới {resp.url}'
        else:
            result['status'] = 'Chết'
            result['note'] = f'HTTP {resp.status_code}'
    except requests.exceptions.Timeout:
        result['note'] = 'Hết thời gian chờ (Timeout)'
    except requests.exceptions.ConnectionError as e:
        err_str = str(e)
        if 'NameResolutionError' in err_str or 'getaddrinfo failed' in err_str:
            result['note'] = 'Lỗi DNS / Tên miền không tồn tại'
        elif 'ConnectionRefusedError' in err_str:
            result['note'] = 'Từ chối kết nối (Connection Refused)'
        else:
            result['note'] = 'Lỗi kết nối (Connection Error)'
    except Exception as e:
        result['note'] = f'Lỗi: {str(e)[:80]}'
    return result

def export_excel(results, output_path):
    wb = openpyxl.Workbook()
    ws_all = wb.active
    ws_all.title = "Tong_Hop_Link"

    ws_dead = wb.create_sheet(title="Link_Da_Chet")

    # Styles
    font_title = Font(name="Arial", size=14, bold=True, color="FFFFFF")
    font_header = Font(name="Arial", size=11, bold=True, color="FFFFFF")
    font_body = Font(name="Arial", size=10, bold=False, color="111827")
    font_live = Font(name="Arial", size=10, bold=True, color="065F46")
    font_dead = Font(name="Arial", size=10, bold=True, color="991B1B")
    font_stat_label = Font(name="Arial", size=10, bold=True, color="374151")
    font_stat_val = Font(name="Arial", size=14, bold=True, color="1E3A8A")

    fill_navy = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    fill_stat = PatternFill(start_color="EFF6FF", end_color="EFF6FF", fill_type="solid")
    fill_live = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")
    fill_dead = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    fill_zebra = PatternFill(start_color="F9FAFB", end_color="F9FAFB", fill_type="solid")

    align_left = Alignment(horizontal="left", vertical="center", wrap_text=True)
    thin_side = Side(border_style="thin", color="D1D5DB")
    border_cell = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    total = len(results)
    live_list = [r for r in results if r['status'] == 'Live']
    dead_list = [r for r in results if r['status'] == 'Chết']
    live_pct = f"{(len(live_list)/total*100):.1f}%" if total else "0%"

    def build_sheet(ws, title_text, data_rows):
        ws.freeze_panes = None
        # Title banner
        ws.merge_cells("A1:G1")
        ws["A1"] = title_text
        ws["A1"].font = font_title
        ws["A1"].fill = fill_navy
        ws["A1"].alignment = align_left
        ws.row_dimensions[1].height = 32

        # Stat cards row 2-3
        stats = [
            ("Tổng link duy nhất", total),
            ("Đang hoạt động (Live)", len(live_list)),
            ("Đã chết / Lỗi", len(dead_list)),
            ("Tỷ lệ Live", live_pct),
        ]
        for idx, (lbl, val) in enumerate(stats, start=1):
            c_lbl = ws.cell(row=2, column=idx, value=lbl)
            c_val = ws.cell(row=3, column=idx, value=val)
            c_lbl.font = font_stat_label
            c_val.font = font_stat_val
            c_lbl.fill = fill_stat
            c_val.fill = fill_stat
            c_lbl.alignment = align_left
            c_val.alignment = align_left
            c_lbl.border = border_cell
            c_val.border = border_cell
        ws.row_dimensions[2].height = 22
        ws.row_dimensions[3].height = 26

        # Table Headers at row 5
        headers = ["STT", "Tên dự án / Mô tả", "URL kiểm tra", "Trạng thái", "Mã HTTP", "Tiêu đề trang (Title)", "Ghi chú / Lỗi chi tiết"]
        for col_idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=5, column=col_idx, value=h)
            cell.font = font_header
            cell.fill = fill_navy
            cell.alignment = align_left
            cell.border = border_cell
        ws.row_dimensions[5].height = 28

        col_widths = [8, 34, 46, 14, 12, 38, 40]
        for i, w in enumerate(col_widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w

        for r_idx, item in enumerate(data_rows, start=1):
            row_num = 5 + r_idx
            vals = [
                r_idx,
                item['project'],
                item['url'],
                item['status'],
                item['http_code'] if item['http_code'] else "-",
                item['title'] if item['title'] else "-",
                item['note'] if item['note'] else "-"
            ]
            max_lines = 1
            for c_idx, val in enumerate(vals, start=1):
                cell = ws.cell(row=row_num, column=c_idx, value=val)
                cell.alignment = align_left
                cell.border = border_cell
                if c_idx == 4:
                    if val == 'Live':
                        cell.font = font_live
                        cell.fill = fill_live
                    else:
                        cell.font = font_dead
                        cell.fill = fill_dead
                else:
                    cell.font = font_body
                    if r_idx % 2 == 0:
                        cell.fill = fill_zebra

                # Estimate wrapped lines
                text_str = str(val)
                w = col_widths[c_idx - 1]
                lines = max(1, (len(text_str) // max(1, w - 3)) + 1)
                if lines > max_lines:
                    max_lines = lines

            ws.row_dimensions[row_num].height = max(22, max_lines * 16 + 6)

    build_sheet(ws_all, "BÁO CÁO KIỂM TRA TRẠNG THÁI LANDING PAGE (TỔNG HỢP)", results)
    build_sheet(ws_dead, "DANH SÁCH LANDING PAGE ĐÃ CHẾT / LỖI CẦN XỬ LÝ", dead_list)

    wb.save(output_path)

if __name__ == "__main__":
    entries = parse_entries(RAW_DATA)
    print(f"Tổng số URL duy nhất cần kiểm tra: {len(entries)}")
    results = [None] * len(entries)
    with ThreadPoolExecutor(max_workers=20) as executor:
        future_to_idx = {executor.submit(check_url, item): i for i, item in enumerate(entries)}
        for future in as_completed(future_to_idx):
            idx = future_to_idx[future]
            results[idx] = future.result()

    out_file = r"d:\AI Agent\Website\Tìm mẫu website\Kiem_Tra_Link_Landing_Page.xlsx"
    export_excel(results, out_file)
    live_cnt = sum(1 for r in results if r['status'] == 'Live')
    dead_cnt = len(results) - live_cnt
    print(f"Hoàn tất! Live: {live_cnt} | Chết: {dead_cnt} | File: {out_file}")
