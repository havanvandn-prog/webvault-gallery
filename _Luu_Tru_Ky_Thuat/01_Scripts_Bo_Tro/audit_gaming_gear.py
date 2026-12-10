# -*- coding: utf-8 -*-
import os, sys, json
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
SKILL_SCRIPTS = r"C:\Users\ADMIN\.gemini\config\skills\tim-mau-website\scripts"
if SKILL_SCRIPTS not in sys.path:
    sys.path.append(SKILL_SCRIPTS)

from capture_engine import audit_candidate_quick

BASE_DIR = r"d:\AI Agent\Website\Tìm mẫu website"
OUT_PATH = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "gg01_health_audit.json")

CANDIDATES = [
    # --- NHÓM VIỆT NAM (38 ứng viên) ---
    {"group": "VN", "slug": "gg_phongcachxanh", "url": "https://phongcachxanh.vn/", "name": "Phong Cách Xanh"},
    {"group": "VN", "slug": "gg_soigear", "url": "https://soigear.vn/", "name": "Sói Gear"},
    {"group": "VN", "slug": "gg_kicap", "url": "https://kicap.vn/", "name": "Kicap"},
    {"group": "VN", "slug": "gg_gearvn", "url": "https://gearvn.com/", "name": "GEARVN"},
    {"group": "VN", "slug": "gg_xgear", "url": "https://xgear.net/", "name": "XGEAR"},
    {"group": "VN", "slug": "gg_memoryzone", "url": "https://memoryzone.com.vn/", "name": "MemoryZone"},
    {"group": "VN", "slug": "gg_playzone", "url": "https://playzone.vn/", "name": "Playzone"},
    {"group": "VN", "slug": "gg_gearshop", "url": "https://gearshop.vn/", "name": "Gearshop"},
    {"group": "VN", "slug": "gg_techspace", "url": "https://techspace.vn/", "name": "TechSpace Việt Nam"},
    {"group": "VN", "slug": "gg_lacdau", "url": "https://lacdau.com/", "name": "Lạc Đấu"},
    {"group": "VN", "slug": "gg_eagear", "url": "https://eagear.vn/", "name": "EA Gear"},
    {"group": "VN", "slug": "gg_vuabanphim", "url": "https://vuabanphim.vn/", "name": "Vua Bàn Phím"},
    {"group": "VN", "slug": "gg_vietgear", "url": "https://vietgear.vn/", "name": "Vietgear"},
    {"group": "VN", "slug": "gg_apshop", "url": "https://apshop.vn/", "name": "APShop"},
    {"group": "VN", "slug": "gg_tncstore", "url": "https://tncstore.vn/", "name": "TNC Store"},
    {"group": "VN", "slug": "gg_nguyencongpc", "url": "https://nguyencongpc.vn/", "name": "Nguyễn Công PC"},
    {"group": "VN", "slug": "gg_hacom", "url": "https://hacom.vn/", "name": "HACOM"},
    {"group": "VN", "slug": "gg_anphatpc", "url": "https://anphatpc.com.vn/", "name": "An Phát Computer"},
    {"group": "VN", "slug": "gg_mygear", "url": "https://mygear.vn/", "name": "MyGear"},
    {"group": "VN", "slug": "gg_hotgear", "url": "https://hotgear.vn/", "name": "Hotgear"},
    {"group": "VN", "slug": "gg_kccshop", "url": "https://kccshop.vn/", "name": "KCCSHOP"},
    {"group": "VN", "slug": "gg_npcshop", "url": "https://npcshop.vn/", "name": "NPCshop"},
    {"group": "VN", "slug": "gg_akkovn", "url": "https://akkogear.com.vn/", "name": "Akko Việt Nam"},
    {"group": "VN", "slug": "gg_keychronvn", "url": "https://keychron.vn/", "name": "Keychron Việt Nam"},
    {"group": "VN", "slug": "gg_edra", "url": "https://e-dra.vn/", "name": "E-Dra Việt Nam"},
    {"group": "VN", "slug": "gg_dareuvn", "url": "https://dareu.com.vn/", "name": "DareU Việt Nam"},
    {"group": "VN", "slug": "gg_hyperwork", "url": "https://hyperwork.vn/", "name": "HyperWork"},
    {"group": "VN", "slug": "gg_siliconz", "url": "https://siliconz.vn/", "name": "SiliconZ"},
    {"group": "VN", "slug": "gg_vaithuhay", "url": "https://vaithuhay.com/", "name": "Vaithuhay"},
    {"group": "VN", "slug": "gg_mokbstore", "url": "https://mokbstore.com/", "name": "MOKB Store"},
    {"group": "VN", "slug": "gg_moncapkey", "url": "https://moncapkey.com/", "name": "Mon Capkey"},
    {"group": "VN", "slug": "gg_mechkeyshop", "url": "https://mechkeyshop.com/", "name": "Mechkey Shop"},
    {"group": "VN", "slug": "gg_nshop", "url": "https://nshop.com.vn/", "name": "nShop"},
    {"group": "VN", "slug": "gg_phucanh", "url": "https://phucanh.vn/", "name": "Phúc Anh"},
    {"group": "VN", "slug": "gg_owlgaming", "url": "https://owlgaming.vn/", "name": "Owl Gaming"},
    {"group": "VN", "slug": "gg_azgear", "url": "https://azgear.vn/", "name": "AZGear"},
    {"group": "VN", "slug": "gg_thinkpro", "url": "https://thinkpro.vn/", "name": "ThinkPro"},
    {"group": "VN", "slug": "gg_thegioigear", "url": "https://thegioigear.com/", "name": "Thế Giới Gear"},

    # --- NHÓM QUỐC TẾ (22 ứng viên) ---
    {"group": "INTL", "slug": "gg_wooting", "url": "https://wooting.io/", "name": "Wooting"},
    {"group": "INTL", "slug": "gg_pulsar", "url": "https://www.pulsar.gg/", "name": "Pulsar Gaming Gears"},
    {"group": "INTL", "slug": "gg_lamzu", "url": "https://lamzu.com/", "name": "Lamzu"},
    {"group": "INTL", "slug": "gg_nuphy", "url": "https://nuphy.com/", "name": "NuPhy"},
    {"group": "INTL", "slug": "gg_keychron_global", "url": "https://www.keychron.com/", "name": "Keychron Global"},
    {"group": "INTL", "slug": "gg_steelseries", "url": "https://steelseries.com/", "name": "SteelSeries"},
    {"group": "INTL", "slug": "gg_glorious", "url": "https://www.gloriousgaming.com/", "name": "Glorious Gaming"},
    {"group": "INTL", "slug": "gg_logitechg", "url": "https://www.logitechg.com/", "name": "Logitech G"},
    {"group": "INTL", "slug": "gg_razer", "url": "https://www.razer.com/", "name": "Razer"},
    {"group": "INTL", "slug": "gg_corsair", "url": "https://www.corsair.com/", "name": "Corsair"},
    {"group": "INTL", "slug": "gg_endgamegear", "url": "https://www.endgamegear.com/", "name": "Endgame Gear"},
    {"group": "INTL", "slug": "gg_melgeek", "url": "https://www.melgeek.com/", "name": "MelGeek"},
    {"group": "INTL", "slug": "gg_lofree", "url": "https://www.lofree.co/", "name": "Lofree"},
    {"group": "INTL", "slug": "gg_higround", "url": "https://higround.co/", "name": "Higround"},
    {"group": "INTL", "slug": "gg_gravastar", "url": "https://www.gravastar.com/", "name": "GravaStar"},
    {"group": "INTL", "slug": "gg_drunkdeer", "url": "https://www.drunkdeer.com/", "name": "DrunkDeer"},
    {"group": "INTL", "slug": "gg_hyperx", "url": "https://hyperx.com/", "name": "HyperX"},
    {"group": "INTL", "slug": "gg_zowie", "url": "https://zowie.benq.com/en-us/index.html", "name": "BenQ ZOWIE"},
    {"group": "INTL", "slug": "gg_akko_global", "url": "https://en.akkogear.com/", "name": "Akko Global"},
    {"group": "INTL", "slug": "gg_finalmouse", "url": "https://finalmouse.com/", "name": "Finalmouse"},
    {"group": "INTL", "slug": "gg_arbiterstudio", "url": "https://arbiterstudio.com/", "name": "Arbiter Studio"},
    {"group": "INTL", "slug": "gg_modedesigns", "url": "https://modedesigns.com/", "name": "Mode Designs"},
]

def run():
    results = []
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(audit_candidate_quick, c["url"], 10): c for c in CANDIDATES}
        for fut in as_completed(futs):
            c = futs[fut]
            try:
                res = fut.result(timeout=15)
            except Exception as e:
                res = {"url": c["url"], "is_healthy": False, "reason": str(e)[:60], "tier": "FAIL", "quick_score": 0, "legacy_flags": []}
            res["group"] = c["group"]
            res["slug"] = c["slug"]
            res["name"] = c["name"]
            results.append(res)

    order = {c["slug"]: i for i, c in enumerate(CANDIDATES)}
    results.sort(key=lambda x: order[x["slug"]])

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    for grp in ["VN", "INTL"]:
        print(f"\n=== {grp} RESULTS ===")
        sub = [r for r in results if r["group"] == grp]
        ok_cnt = sum(1 for r in sub if r["is_healthy"])
        print(f"Healthy: {ok_cnt}/{len(sub)}")
        for r in sub:
            flags = ",".join(r.get("legacy_flags", []))
            print(f"[{r['tier']:13s}] score={r['quick_score']:3d} | {r.get('load_time_s',0):4.1f}s | {r['slug']:18s} | {r['url']:38s} | flags={flags} | {r.get('reason','')[:40]}")

if __name__ == "__main__":
    run()
