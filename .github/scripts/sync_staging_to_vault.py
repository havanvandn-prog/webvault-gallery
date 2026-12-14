# -*- coding: utf-8 -*-
"""Sync approved staging samples from web_nhap_staging.html into index.html."""

import argparse
import html
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "index.html"
STAGING_PATH = ROOT / "web_nhap_staging.html"
STAGING_JSON_PATH = ROOT / "_Luu_Tru_Ky_Thuat" / "03_Du_Lieu_Tam_Va_Test" / "staging_all_candidates.json"

DEFAULT_TOPICS_PRIORITY = [
    "thu-y-quoc-te",
    "thu-y-tone-cam",
    "dat-do-an",
    "bat-dong-san-du-an",
]


def normalize_url_key(url: str, domain: str) -> str:
    raw = (url or "").strip().lower()
    if raw:
        parsed = urlparse(raw if "://" in raw else f"https://{raw}")
        host = (parsed.netloc or "").lower()
        if host.startswith("www."):
            host = host[4:]
        path = (parsed.path or "/").rstrip("/")
        if host:
            return f"{host}{path}"
    d = (domain or "").strip().lower()
    if d.startswith("www."):
        d = d[4:]
    return d


def extract_json_array(text: str, var_name: str) -> tuple[list, int, int]:
    pattern = re.compile(rf"const {re.escape(var_name)}\s*=\s*(\[.*?\n\]);", re.DOTALL)
    m = pattern.search(text)
    if not m:
        raise RuntimeError(f"Không tìm thấy mảng `{var_name}` trong file HTML.")
    return json.loads(m.group(1)), m.start(1), m.end(1)


def extract_staging_topic_labels(staging_html: str) -> tuple[dict[str, str], dict[str, str]]:
    """Extract clean sidebar labels and full topic headings from web_nhap_staging.html."""
    sidebar_labels: dict[str, str] = {}
    btn_pattern = re.compile(
        r'<button\b[^>]*data-industry="([^"]+)"[^>]*>(.*?)</button>',
        re.DOTALL,
    )
    for ind, inner in btn_pattern.findall(staging_html):
        if ind == "all":
            continue
        cleaned = re.sub(r"<span\b[^>]*>.*?</span>", "", inner, flags=re.DOTALL)
        cleaned = html.unescape(re.sub(r"<[^>]+>", "", cleaned)).strip()
        cleaned = re.sub(r"\s*\(Mới\)\s*$", "", cleaned, flags=re.IGNORECASE).strip()
        if cleaned:
            sidebar_labels[ind] = cleaned

    full_titles: dict[str, str] = {}
    m_map = re.search(r"const topicMapName = \{(.*?)\n    \};", staging_html, re.DOTALL)
    if m_map:
        for ind, title in re.findall(r"'([^']+)'\s*:\s*'([^']+)'", m_map.group(1)):
            cleaned_title = re.sub(r"\s*—\s*\d+\s*Mẫu Mới", "", title).strip()
            full_titles[ind] = cleaned_title

    return sidebar_labels, full_titles


def ensure_fb_image(item: dict, root: Path, dry_run: bool = False) -> tuple[str, float]:
    """Ensure a 1080x1920 PNG exists for Facebook/Zalo clipboard copy."""
    existing_fb = (item.get("fb") or "").replace("\\", "/").strip()
    if existing_fb and (root / existing_fb).exists():
        kb = round((root / existing_fb).stat().st_size / 1024, 1)
        return existing_fb, kb

    slug = item.get("slug") or re.sub(r"[^a-z0-9]+", "_", (item.get("domain") or item.get("id") or "sample").lower()).strip("_")
    target_rel = existing_fb or f"Kho_Anh_Webp/{slug}_fb.png"
    target_path = root / target_rel
    if target_path.exists():
        return target_rel, round(target_path.stat().st_size / 1024, 1)

    source_rel = (item.get("full") or item.get("thumb") or "").replace("\\", "/").strip()
    source_path = root / source_rel if source_rel else None
    if not source_path or not source_path.exists() or dry_run:
        return existing_fb or source_rel, float(item.get("fb_kb") or item.get("full_kb") or 0)

    try:
        from PIL import Image

        with Image.open(source_path) as im:
            im = im.convert("RGB")
            w, h = im.size
            target_w, target_h = 1080, 1920
            scale = target_w / max(w, 1)
            new_h = max(1, int(round(h * scale)))
            resized = im.resize((target_w, new_h), Image.Resampling.LANCZOS)
            if new_h >= target_h:
                cropped = resized.crop((0, 0, target_w, target_h))
            else:
                canvas = Image.new("RGB", (target_w, target_h), (16, 16, 20))
                canvas.paste(resized, (0, 0))
                cropped = canvas
            target_path.parent.mkdir(parents=True, exist_ok=True)
            cropped.save(target_path, format="PNG", optimize=True)
        kb = round(target_path.stat().st_size / 1024, 1)
        return target_rel, kb
    except Exception as exc:
        print(f"[!] Không tạo được _fb.png cho {item.get('id')}: {exc}")
        return existing_fb or source_rel, float(item.get("fb_kb") or item.get("full_kb") or 0)


def build_search_tags(item: dict) -> str:
    parts = [
        item.get("industry", "").replace("-", " "),
        item.get("industry_name", ""),
        item.get("category", ""),
        item.get("category_vn", ""),
        item.get("tag", "").replace("-", " "),
        item.get("location", ""),
        item.get("vibe", ""),
        item.get("short_name", ""),
    ]
    return " ".join(p.strip() for p in parts if p and p.strip())


def clean_js_single_quote(val: str) -> str:
    return (val or "").replace("\\", "\\\\").replace("'", "\\'")


def update_index_html(
    index_html: str,
    websites_data: list[dict],
    w_start: int,
    w_end: int,
    new_items: list[dict],
    sidebar_labels: dict[str, str],
    full_titles: dict[str, str],
) -> str:
    if not new_items:
        return index_html

    updated_data = websites_data + new_items
    new_json = json.dumps(updated_data, ensure_ascii=False, indent=4)
    out = index_html[:w_start] + new_json + index_html[w_end:]

    total_count = len(updated_data)
    out = re.sub(
        r'(<span class="nav-count" id="countAll">)\d+(</span>)',
        rf"\g<1>{total_count}\g<2>",
        out,
        count=1,
    )

    counts_by_ind: dict[str, int] = {}
    for w in updated_data:
        ind = w.get("industry", "")
        counts_by_ind[ind] = counts_by_ind.get(ind, 0) + 1

    touched_industries = []
    for item in new_items:
        ind = item["industry"]
        if ind not in touched_industries:
            touched_industries.append(ind)

    for ind in touched_industries:
        ind_count = counts_by_ind.get(ind, 0)
        existing_nav_pat = re.compile(
            rf'(<li class="nav-item" onclick="setIndustry\(\'{re.escape(ind)}\', this\)">[\s\S]*?<span class="nav-count">)\d+(</span>\s*</li>)'
        )
        if existing_nav_pat.search(out):
            out = existing_nav_pat.sub(rf"\g<1>{ind_count}\g<2>", out, count=1)
        else:
            label = sidebar_labels.get(ind) or new_items[0].get("industry_name") or ind
            for candidate in new_items:
                if candidate["industry"] == ind:
                    label = sidebar_labels.get(ind) or candidate.get("short_industry") or label
                    break
            anchor_pat = re.compile(
                r'(<li class="nav-item active" onclick="setIndustry\(\'all\', this\)">\s*<span>Tất Cả Danh Mục</span>\s*<span class="nav-count" id="countAll">\d+</span>\s*</li>)'
            )
            new_li = (
                f"\n        <li class=\"nav-item\" onclick=\"setIndustry('{ind}', this)\">\n"
                f"          <span>{html.escape(label)}</span>\n"
                f"          <span class=\"nav-count\">{ind_count}</span>\n"
                f"        </li>"
            )
            out = anchor_pat.sub(rf"\g<1>{new_li}", out, count=1)

        # Ensure industryMap contains this industry
        m_ind_map = re.search(r"(const industryMap = \{[\s\S]*?)(\n    \};)", out)
        if m_ind_map and f"'{ind}':" not in m_ind_map.group(1):
            full_label = full_titles.get(ind) or sidebar_labels.get(ind) or ind
            entry = f",\n      '{clean_js_single_quote(ind)}': '{clean_js_single_quote(full_label)}'"
            body = m_ind_map.group(1).rstrip()
            out = out[: m_ind_map.start(1)] + body + entry + m_ind_map.group(2) + out[m_ind_map.end(2) :]

        # Ensure SHORT_INDUSTRY_LABELS contains this industry
        m_short_map = re.search(r"(const SHORT_INDUSTRY_LABELS = \{[\s\S]*?)(\n  \};)", out)
        if m_short_map and f"'{ind}':" not in m_short_map.group(1):
            short_label = sidebar_labels.get(ind) or ind
            entry = f",\n    '{clean_js_single_quote(ind)}': '{clean_js_single_quote(short_label)}'"
            body = m_short_map.group(1).rstrip()
            out = out[: m_short_map.start(1)] + body + entry + m_short_map.group(2) + out[m_short_map.end(2) :]

    return out


def update_staging_html(
    staging_html: str,
    kept_candidates: list[dict],
    removed_industries: list[str],
) -> str:
    _, c_start, c_end = extract_json_array(staging_html, "CANDIDATES")
    new_json = json.dumps(kept_candidates, ensure_ascii=False, indent=2)
    out = staging_html[:c_start] + new_json + staging_html[c_end:]

    remaining_inds = []
    for c in kept_candidates:
        ind = c.get("industry", "")
        if ind and ind not in remaining_inds:
            remaining_inds.append(ind)

    # Remove empty industry tab buttons
    for ind in removed_industries:
        if ind in remaining_inds:
            continue
        btn_pat = re.compile(
            rf'\n?\s*<button class="staging-tab-btn[^"]*" data-industry="{re.escape(ind)}"[\s\S]*?</button>'
        )
        out = btn_pat.sub("", out)

    # Update badgeAll and sidebarTotalTopics
    out = re.sub(
        r'(<span class="tab-badge" id="badgeAll">)\d+(</span>)',
        rf"\g<1>{len(kept_candidates)}\g<2>",
        out,
        count=1,
    )
    out = re.sub(
        r'(<span id="sidebarTotalTopics">)\d+(</span>)',
        rf"\g<1>{len(remaining_inds)}\g<2>",
        out,
        count=1,
    )

    # Pick next default topic if current default was removed
    next_default = remaining_inds[0] if remaining_inds else "all"
    m_cur = re.search(r"let currentTopic = '([^']+)';", out)
    if m_cur and m_cur.group(1) not in remaining_inds and m_cur.group(1) != "all":
        old_default = m_cur.group(1)
        out = out.replace(f"let currentTopic = '{old_default}';", f"let currentTopic = '{next_default}';", 1)
        out = out.replace(
            f"const indParam = params.get('industry') || params.get('topic') || '{old_default}';",
            f"const indParam = params.get('industry') || params.get('topic') || '{next_default}';",
            1,
        )

    # Ensure exactly one tab has active class matching next_default (if none currently active)
    if not re.search(r'class="staging-tab-btn active"', out):
        out = out.replace(
            f'<button class="staging-tab-btn" data-industry="{next_default}"',
            f'<button class="staging-tab-btn active" data-industry="{next_default}"',
            1,
        )

    return out


def collect_asset_paths(items: list[dict]) -> set[str]:
    paths: set[str] = set()
    for item in items:
        for k in ("thumb", "full", "fb", "image"):
            v = (item.get(k) or "").replace("\\", "/").strip()
            if v:
                paths.add(v)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync approved staging samples to index.html")
    parser.add_argument("--approved-ids", default=os.environ.get("APPROVED_IDS", ""))
    parser.add_argument("--scope", default=os.environ.get("SYNC_SCOPE", "current_topic"), choices=["current_topic", "all"])
    parser.add_argument("--industry", default=os.environ.get("SYNC_INDUSTRY", ""))
    parser.add_argument("--delete-unused-images", default=os.environ.get("DELETE_UNUSED_IMAGES", "true"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    approved_ids = {s.strip() for s in args.approved_ids.split(",") if s.strip()}
    scope = args.scope
    target_industry = args.industry.strip()
    delete_unused = str(args.delete_unused_images).strip().lower() in ("1", "true", "yes", "on")

    if scope == "current_topic" and (not target_industry or target_industry == "all"):
        print("[!] Scope 'current_topic' nhưng không có industry hợp lệ -> chuyển sang 'all'.")
        scope = "all"

    index_html = INDEX_PATH.read_text(encoding="utf-8")
    staging_html = STAGING_PATH.read_text(encoding="utf-8")

    websites_data, w_start, w_end = extract_json_array(index_html, "WEBSITES_DATA")
    candidates, _, _ = extract_json_array(staging_html, "CANDIDATES")
    sidebar_labels, full_titles = extract_staging_topic_labels(staging_html)

    if scope == "current_topic":
        in_scope = [c for c in candidates if c.get("industry") == target_industry]
        kept_candidates = [c for c in candidates if c.get("industry") != target_industry]
    else:
        in_scope = list(candidates)
        kept_candidates = []

    approved_candidates = [c for c in in_scope if str(c.get("id", "")).strip() in approved_ids]
    rejected_candidates = [c for c in in_scope if str(c.get("id", "")).strip() not in approved_ids]

    existing_keys = {normalize_url_key(w.get("url", ""), w.get("domain", "")) for w in websites_data}
    max_num_id = 0
    for w in websites_data:
        try:
            max_num_id = max(max_num_id, int(str(w.get("id", "0"))))
        except ValueError:
            pass

    new_items: list[dict] = []
    skipped_dups: list[str] = []
    for c in approved_candidates:
        key = normalize_url_key(c.get("url", ""), c.get("domain", ""))
        if key in existing_keys:
            skipped_dups.append(f"{c.get('id')} ({c.get('domain')})")
            continue
        existing_keys.add(key)
        max_num_id += 1
        new_id = f"{max_num_id:02d}"

        thumb_rel = (c.get("thumb") or "").replace("\\", "/").strip()
        full_rel = (c.get("full") or "").replace("\\", "/").strip()
        fb_rel, fb_kb = ensure_fb_image(c, ROOT, dry_run=args.dry_run)

        thumb_kb = c.get("thumb_kb")
        if thumb_kb is None and thumb_rel and (ROOT / thumb_rel).exists():
            thumb_kb = round((ROOT / thumb_rel).stat().st_size / 1024, 1)
        full_kb = c.get("full_kb")
        if full_kb is None and full_rel and (ROOT / full_rel).exists():
            full_kb = round((ROOT / full_rel).stat().st_size / 1024, 1)

        new_items.append({
            "id": new_id,
            "name": c.get("name") or c.get("short_name") or c.get("domain", ""),
            "short_name": c.get("short_name") or c.get("name") or c.get("domain", ""),
            "url": c.get("url", ""),
            "domain": c.get("domain", ""),
            "industry": c["industry"],
            "tag": c.get("tag") or c["industry"],
            "vibe": c.get("vibe") or "Hiện Đại & Chuyên Nghiệp",
            "vibe_name": c.get("vibe_name") or c.get("vibe") or c.get("category_vn") or "Hiện Đại & Chuyên Nghiệp",
            "location": c.get("location") or "Việt Nam",
            "desc": c.get("desc") or "",
            "search_tags": c.get("search_tags") or build_search_tags(c),
            "thumb": thumb_rel,
            "full": full_rel,
            "fb": fb_rel,
            "thumb_kb": thumb_kb or 0,
            "full_kb": full_kb or 0,
            "fb_kb": fb_kb or 0,
        })

    removed_industries = sorted({c.get("industry", "") for c in in_scope if c.get("industry")})

    updated_index = update_index_html(
        index_html, websites_data, w_start, w_end, new_items, sidebar_labels, full_titles
    )
    updated_staging = update_staging_html(staging_html, kept_candidates, removed_industries)

    deleted_files: list[str] = []
    if delete_unused:
        protected_assets = collect_asset_paths(websites_data + new_items + kept_candidates)
        candidate_assets = collect_asset_paths(rejected_candidates)
        for rel_path in sorted(candidate_assets):
            if rel_path in protected_assets:
                continue
            target = ROOT / rel_path
            if target.exists() and target.is_file():
                if not args.dry_run:
                    target.unlink()
                deleted_files.append(rel_path)

    if not args.dry_run:
        if new_items:
            INDEX_PATH.write_text(updated_index, encoding="utf-8")
        STAGING_PATH.write_text(updated_staging, encoding="utf-8")
        if STAGING_JSON_PATH.exists():
            STAGING_JSON_PATH.write_text(
                json.dumps(kept_candidates, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

    summary_lines = [
        f"Phạm vi: {scope}" + (f" ({target_industry})" if scope == "current_topic" else ""),
        f"Đã chọn duyệt: {len(approved_candidates)} mẫu | Thêm mới vào index.html: {len(new_items)} mẫu",
        f"Trùng bỏ qua: {len(skipped_dups)}",
        f"Đã xóa khỏi Trạm Kiểm Duyệt: {len(in_scope)} mẫu (còn lại: {len(kept_candidates)} mẫu)",
        f"Ảnh thừa đã xóa: {len(deleted_files)} file" if delete_unused else "Giữ nguyên ảnh thừa (delete_unused_images=false)",
    ]
    for line in summary_lines:
        print("[+]", line)

    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_file and not args.dry_run:
        with open(summary_file, "a", encoding="utf-8") as sf:
            sf.write("## Đồng Bộ Trạm Kiểm Duyệt -> WebVault\n\n")
            for line in summary_lines:
                sf.write(f"- {line}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
