# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts")
from capture_engine import audit_candidate_quick

CANDIDATES = [
    # === NHÓM VN 1: PHÒNG HỌC THÔNG MINH, MÀN HÌNH TƯƠNG TÁC & CÔNG NGHỆ GIÁO DỤC ===
    {"group": "VN-SmartClass", "name": "Sao Mai Education", "url": "https://saomaiedu.com/"},
    {"group": "VN-SmartClass", "name": "Maxhub Việt Nam", "url": "https://maxhubvietnam.vn/"},
    {"group": "VN-SmartClass", "name": "Kamnex Smart Education", "url": "https://kamnex.com/"},
    {"group": "VN-SmartClass", "name": "Đại Nam Corp (Màn hình tương tác)", "url": "https://dainamcorp.net/"},
    {"group": "VN-SmartClass", "name": "Starview Asia", "url": "https://starviewint.asia/"},
    {"group": "VN-SmartClass", "name": "Megatechco (Giải pháp trường học)", "url": "https://megatechco.vn/"},
    {"group": "VN-SmartClass", "name": "Vertex Display VN", "url": "https://vertex-display.com.vn/"},
    {"group": "VN-SmartClass", "name": "Thiết Bị Tương Tác VN", "url": "https://thietbituongtac.vn/"},
    {"group": "VN-SmartClass", "name": "VN Sup (Thiết bị giáo dục thông minh)", "url": "https://vnsup.com/"},
    {"group": "VN-SmartClass", "name": "Suối Hoa (Phòng Lab Ngoại Ngữ)", "url": "https://suoihoa.com.vn/"},

    # === NHÓM VN 2: THIẾT BỊ STEM, ROBOTICS & PHÒNG THÍ NGHIỆM ===
    {"group": "VN-STEM", "name": "OhStem Education", "url": "https://ohstem.vn/"},
    {"group": "VN-STEM", "name": "Robot STEAM Việt Nam", "url": "https://robotsteam.vn/"},
    {"group": "VN-STEM", "name": "ROBOHUB Vietnam", "url": "https://robohub.vn/"},
    {"group": "VN-STEM", "name": "Hương Sơn Co (STEM Lab)", "url": "https://huongsonco.com.vn/"},
    {"group": "VN-STEM", "name": "VNSEA EDU", "url": "https://vnsea.edu.vn/"},
    {"group": "VN-STEM", "name": "Daisonec (Thiết bị STEM)", "url": "https://daisonec.com/"},
    {"group": "VN-STEM", "name": "Hoàng Phúc JSC (STEM & Lab)", "url": "https://hoangphucjsc.com/"},

    # === NHÓM VN 3: THIẾT BỊ TRƯỜNG HỌC, BẢNG VIẾT & NỘI THẤT HỌC ĐƯỜNG ===
    {"group": "VN-School", "name": "Bảng Tân Hà (Tân Hà Corp)", "url": "https://tanhacorp.vn/"},
    {"group": "VN-School", "name": "Thế Giới Bảng", "url": "https://thegioibang.com/"},
    {"group": "VN-School", "name": "Bảng Tốt", "url": "https://www.bangtot.com/"},
    {"group": "VN-School", "name": "Bảng Từ Tốt", "url": "https://bangtutot.vn/"},
    {"group": "VN-School", "name": "Nhà máy Sông Việt (EEC)", "url": "https://thietbigiaoduc.org.vn/"},
    {"group": "VN-School", "name": "Thiết Bị Giáo Dục 2", "url": "https://thietbigiaoduc2.edu.vn/"},
    {"group": "VN-School", "name": "STB (Sách & Thiết bị trường học HCM)", "url": "https://www.stb.com.vn/"},
    {"group": "VN-School", "name": "Thiết Bị Giáo Dục Trường Việt", "url": "https://giaoductruongviet.com/"},
    {"group": "VN-School", "name": "Thiết Bị Giáo Dục Thái Sơn", "url": "https://thietbigiaoducthaison.com/"},
    {"group": "VN-School", "name": "Thiết Bị Dạy Học Edu", "url": "https://thietbidayhoc.edu.vn/"},
    {"group": "VN-School", "name": "Thiết Bị Tương Lai", "url": "https://thietbituonglai.vn/"},
    {"group": "VN-School", "name": "Bàn Ghế Học Sinh VN", "url": "https://banghehocsinh.vn/"},
    {"group": "VN-School", "name": "Nội Thất Nice Life", "url": "https://noithatnicelife.vn/"},
    {"group": "VN-School", "name": "Nội Thất Phát Phát", "url": "https://noithatphatphat.com/"},

    # === NHÓM VN 4: BÀN HỌC THÔNG MINH CHỐNG GÙ & THIẾT BỊ MẦM NON / MONTESSORI ===
    {"group": "VN-Preschool-Ergo", "name": "Bàn Học Thông Minh BSUC", "url": "https://banhocthongminhbsuc.com/"},
    {"group": "VN-Preschool-Ergo", "name": "D'ERGO Việt Nam", "url": "https://dergo.vn/"},
    {"group": "VN-Preschool-Ergo", "name": "IK KIDS Việt Nam", "url": "https://ikkids.com/"},
    {"group": "VN-Preschool-Ergo", "name": "Thiết Bị Mầm Non Thành Phố", "url": "https://thietbimamnon.com/"},
    {"group": "VN-Preschool-Ergo", "name": "Đồ Chơi Mầm Non Vân Anh", "url": "https://dochoimamnon.vn/"},
    {"group": "VN-Preschool-Ergo", "name": "Thiết Bị Giáo Dục Mầm Non Việt Seed", "url": "https://thietbigiaoducmamnon.com/"},
    {"group": "VN-Preschool-Ergo", "name": "Nội Thất Mầm Non Hoa Mai", "url": "https://noithatmamnonhoamai.com/"},
    {"group": "VN-Preschool-Ergo", "name": "Đồ Chơi Đoàn Khang", "url": "https://dochoidoankhang.vn/"},
    {"group": "VN-Preschool-Ergo", "name": "Pikaboo (Giáo cụ Montessori)", "url": "https://pikaboo.com.vn/"},
    {"group": "VN-Preschool-Ergo", "name": "Đồ Chơi Xuất Khẩu (Montessori)", "url": "https://dochoixuatkhau.vn/"},

    # === NHÓM QUỐC TẾ (GLOBAL BENCHMARKS — UI/UX & CRO HIỆN ĐẠI) ===
    {"group": "Global-Furniture", "name": "VS Furniture (Đức)", "url": "https://www.vs.de/en/"},
    {"group": "Global-Furniture", "name": "Smith System (Mỹ)", "url": "https://smithsystem.com/"},
    {"group": "Global-Furniture", "name": "Virco School Furniture (Mỹ)", "url": "https://www.virco.com/"},
    {"group": "Global-Furniture", "name": "Copernicus Educational (Canada)", "url": "https://www.copernicused.com/"},
    {"group": "Global-Furniture", "name": "Meteor Education (Mỹ)", "url": "https://meteoreducation.com/"},
    {"group": "Global-Furniture", "name": "Community Playthings (Mỹ/Anh)", "url": "https://www.communityplaythings.com/"},
    {"group": "Global-Furniture", "name": "Guidecraft (Mỹ)", "url": "https://guidecraft.com/"},
    {"group": "Global-Furniture", "name": "KI Education Furniture (Mỹ)", "url": "https://www.ki.com/"},
    {"group": "Global-EdTech", "name": "SMART Technologies (Canada)", "url": "https://www.smarttech.com/"},
    {"group": "Global-EdTech", "name": "Promethean World (Mỹ/Anh)", "url": "https://www.prometheanworld.com/"},
    {"group": "Global-EdTech", "name": "Newline Interactive (Mỹ)", "url": "https://newline-interactive.com/"},
    {"group": "Global-EdTech", "name": "Clear Touch Interactive (Mỹ)", "url": "https://www.getcleartouch.com/"},
    {"group": "Global-STEM", "name": "LEGO Education (Đan Mạch)", "url": "https://education.lego.com/en-us/"},
    {"group": "Global-STEM", "name": "Makeblock Education (Global)", "url": "https://www.makeblock.com/"},
    {"group": "Global-STEM", "name": "Sphero Education (Mỹ)", "url": "https://sphero.com/"},
    {"group": "Global-STEM", "name": "Vernier Science Education (Mỹ)", "url": "https://www.vernier.com/"},
    {"group": "Global-STEM", "name": "PASCO Scientific (Mỹ)", "url": "https://www.pasco.com/"},
    {"group": "Global-STEM", "name": "Pitsco Education (Mỹ)", "url": "https://www.pitsco.com/"},
]

def run_one(c):
    res = audit_candidate_quick(c["url"], timeout=10)
    res["group"] = c["group"]
    res["name"] = c["name"]
    return res

results = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(run_one, c) for c in CANDIDATES]
    for fut in as_completed(futs):
        r = fut.result()
        results.append(r)

results.sort(key=lambda x: (x["group"].startswith("Global"), -x["quick_score"], x["load_time_s"]))

out_path = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "thiet_bi_giao_duc_quick_audit.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

vn_pass = [r for r in results if not r["group"].startswith("Global") and r["is_healthy"]]
gl_pass = [r for r in results if r["group"].startswith("Global") and r["is_healthy"]]
print(f"TOTAL: {len(results)} | VN HEALTHY: {len(vn_pass)} | GLOBAL HEALTHY: {len(gl_pass)}")
print("-" * 110)
for r in results:
    status = "OK" if r["is_healthy"] else "FAIL"
    flags = ",".join(r.get("legacy_flags", []))
    print(f"[{status:4}] [{r['quick_score']:3}] [{r['load_time_s']:4.1f}s] [{r['group']:17}] {r['name']:36} | {r['final_url']} | flags={flags} | {r['reason'] if not r['is_healthy'] else ''}")
