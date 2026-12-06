# -*- coding: utf-8 -*-
import json, pathlib, re

BASE = pathlib.Path(r"d:\AI Agent\Website\Tìm mẫu website")
TEMP = BASE / "_Luu_Tru_Ky_Thuat" / "03_Du_Lieu_Tam_Va_Test"
BUILD_PY = BASE / "_Luu_Tru_Ky_Thuat" / "01_Scripts_Bo_Tro" / "build_multi_staging.py"

idx_html = (BASE / "index.html").read_text(encoding="utf-8")
m = re.search(r"const WEBSITES_DATA = (\[.*?\n\]);", idx_html, re.S)
approved_data = json.loads(m.group(1))
approved_industries = set(x["industry"] for x in approved_data)

st_path = TEMP / "staging_all_candidates.json"
st_data = json.loads(st_path.read_text(encoding="utf-8"))

to_remove_industries = sorted(set(x["industry"] for x in st_data) & approved_industries)
print("Approved industries found in staging:", to_remove_industries)

removed_items = [x for x in st_data if x["industry"] in approved_industries]
kept_items = [x for x in st_data if x["industry"] not in approved_industries]
print(f"Staging items: total={len(st_data)}, removing={len(removed_items)}, keeping={len(kept_items)}")

# Protected asset paths (used by index.html or kept staging items)
protected = set()
for item in approved_data + kept_items:
    for k in ("thumb", "full", "fb", "image"):
        v = item.get(k)
        if v:
            protected.add(v.replace("\\", "/"))

# Check candidate files to delete from removed_items
deleted_files = []
for item in removed_items:
    for k in ("thumb", "full", "fb", "image"):
        v = item.get(k)
        if not v:
            continue
        norm = v.replace("\\", "/")
        if norm in protected:
            continue
        p = BASE / norm
        if p.exists() and p.is_file():
            p.unlink()
            deleted_files.append(norm)

print(f"Deleted unreferenced asset files: {len(deleted_files)}")

# Save cleaned staging_all_candidates.json
st_path.write_text(json.dumps(kept_items, ensure_ascii=False, indent=2), encoding="utf-8")

# Update build_multi_staging.py template cleanly:
# Extract the tpl string from staging_all / current web_nhap_staging.html or build_multi_staging.py
py_text = BUILD_PY.read_text(encoding="utf-8")
m_tpl = re.search(r"template = ('.*')\n\nhtml_out =", py_text, re.S)
assert m_tpl, "template literal not found in build_multi_staging.py"
import ast
tpl = ast.literal_eval(m_tpl.group(1))

# 1. Remove <button class="staging-tab-btn" data-industry="<ind>" ...>...</button> for each removed industry
for ind in to_remove_industries:
    pat = rf'\n?\s*<button class="staging-tab-btn[^"]*" data-industry="{re.escape(ind)}"[\s\S]*?</button>'
    tpl = re.sub(pat, "", tpl)

# 2. Update sidebarTotalTopics count in HTML
remaining_industries = sorted(set(x["industry"] for x in kept_items))
tpl = re.sub(r'(<span id="sidebarTotalTopics">)\d+(</span>)', rf'\g<1>{len(remaining_industries)}\g<2>', tpl)

# 3. Update badgeAll initial text
tpl = re.sub(r'(<span class="tab-badge" id="badgeAll">)\d+(</span>)', rf'\g<1>{len(kept_items)}\g<2>', tpl)

# 4. Update build_multi_staging.py with formatted triple-quoted or repr template
new_py = (
    "# -*- coding: utf-8 -*-\n"
    "import json, os, sys\n\n"
    "sys.stdout.reconfigure(encoding='utf-8')\n\n"
    'BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))\n'
    'candidates_file = os.path.join(BASE_DIR, "_Luu_Tru_Ky_Thuat", "03_Du_Lieu_Tam_Va_Test", "staging_all_candidates.json")\n\n'
    'with open(candidates_file, "r", encoding="utf-8") as f:\n'
    "    candidates = json.load(f)\n\n"
    "js_candidates = json.dumps(candidates, ensure_ascii=False, indent=2)\n\n"
    "template = " + repr(tpl) + "\n\n"
    'html_out = template.replace("__CANDIDATES_JSON__", js_candidates)\n'
    'out_file = os.path.join(BASE_DIR, "web_nhap_staging.html")\n'
    'with open(out_file, "w", encoding="utf-8") as f:\n'
    "    f.write(html_out)\n\n"
    'print(f"[+] Đã tạo mới web_nhap_staging.html chuẩn Đa Ngành ({len(candidates)} mẫu nháp)!")\n'
)
BUILD_PY.write_text(new_py, encoding="utf-8")
print(f"Updated build_multi_staging.py: removed {len(to_remove_industries)} approved tabs, remaining tabs={len(remaining_industries)}")
