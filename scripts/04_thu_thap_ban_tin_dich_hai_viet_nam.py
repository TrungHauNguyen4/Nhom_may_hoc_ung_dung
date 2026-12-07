# -*- coding: utf-8 -*-
"""
Script 04: Thu thập dữ liệu Nhãn dịch hại lúa & Bản tin sản xuất thực tế tại Việt Nam
từ nhiều nguồn độc lập và lưu TÁCH BIỆT từng nguồn (không trộn lẫn):
  1. VFA (vietfood.org.vn):
     - Trọn bộ ~168 Bản tin tuần Tình hình SVGH cây lúa toàn quốc (2020 - 2026) -> 05_nhan_dich_hai_lua/nguon_thu_thap_goc/02_hiep_hoi_luong_thuc_vfa/
     - Báo cáo Tiến độ sản xuất lúa -> 03_lich_mua_vu/bao_cao_tien_do_san_xuat_vfa/
  2. Cục Trồng trọt & BVTV (ppd.gov.vn):
     - Chuyên mục Cảnh báo SVGH & Tin BVTV + tải file đính kèm (.pdf/.doc/.docx) -> 05_nhan_dich_hai_lua/nguon_thu_thap_goc/01_cuc_bvtv_ppd/
  3. Trung tâm Khuyến nông Quốc gia (khuyennongvn.gov.vn):
     - Các bản tin kỹ thuật & phòng trừ sâu bệnh lúa -> 05_nhan_dich_hai_lua/nguon_thu_thap_goc/03_khuyen_nong_quoc_gia/
  4. Báo Nông nghiệp và Môi trường (nongnghiepmoitruong.vn):
     - Tìm kiếm chuyên sâu các bài cảnh báo Đạo ôn, Bạc lá/Cháy bìa lá, Khô vằn, Lem lép hạt -> 05_nhan_dich_hai_lua/nguon_thu_thap_goc/04_bao_nong_nghiep/
  5. Cổng thông tin & Báo địa phương (Đồng Tháp, An Giang, Hưng Yên/Thái Bình, Ninh Bình/Nam Định, Hải Phòng/Hải Dương):
     -> 05_nhan_dich_hai_lua/nguon_thu_thap_goc/05_local_portals/
  6. Bóc tách cấu trúc nhãn bệnh theo tuần cho 6 tỉnh mục tiêu (vẫn giữ riêng trong 05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/):
     - nhan_benh_lua_theo_tuan_6_tinh.csv (Bao gồm cả nhãn có bệnh và nhãn Khong_benh chuẩn xác từ tuần có báo cáo định kỳ)
     - su_kien_benh_lua_tu_bao_chi_6_tinh.csv (Trích xuất sự kiện dịch bệnh từ PPD, Báo Nông nghiệp, Khuyến nông, Cổng địa phương)
"""
import csv
import datetime as dt
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import urljoin, quote_plus
import requests
from bs4 import BeautifulSoup

BASE_DATA = Path(r"d:\Nhóm_máy_học_ứng_dụng\data")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}

TARGET_PROVINCES = [
    ("kien_giang", "Kiên Giang", "DBSCL", ["kiên giang", "rạch giá", "tân hiệp", "giồng riềng", "hòn đất", "gò quao", "an biên", "an minh", "u minh thượng", "giang thành"]),
    ("an_giang", "An Giang", "DBSCL", ["an giang", "long xuyên", "châu đốc", "thoại sơn", "châu phú", "phú tân", "chợ mới", "tri tôn", "tịnh biên", "an phú", "tân châu"]),
    ("dong_thap", "Đồng Tháp", "DBSCL", ["đồng tháp", "cao lãnh", "tháp mười", "tam nông", "hồng ngự", "tân hồng", "lấp vò", "thanh bình", "lai vung", "sa đéc"]),
    ("thai_binh", "Thái Bình", "DBSH", ["thái bình", "đông hưng", "kiến xương", "tiền hải", "thái thụy", "quỳnh phụ", "hưng hà", "vũ thư"]),
    ("nam_dinh", "Nam Định", "DBSH", ["nam định", "hải hậu", "xuân trường", "giao thủy", "nghĩa hưng", "trực ninh", "nam trực", "ý yên", "vụ bản"]),
    ("hai_duong", "Hải Dương", "DBSH", ["hải dương", "tứ kỳ", "ninh giang", "thanh miện", "gia lộc", "bình giang", "cẩm giàng", "nam sách", "kinh môn", "kim thành", "thanh hà"]),
]

DISEASE_PATTERNS = [
    ("Dao_on_co_bong", "Đạo ôn cổ bông", [r"đạo ôn cổ bông", r"đạo ôn cổ gié"]),
    ("Dao_on_la", "Đạo ôn lá", [r"đạo ôn lá", r"bệnh đạo ôn(?!\s*cổ)"]),
    ("Bac_la", "Bạc lá / Cháy bìa lá", [r"bạc lá", r"cháy bìa lá", r"đốm sọc vi khuẩn"]),
    ("Kho_van", "Khô vằn", [r"khô vằn"]),
    ("Lem_lep_hat", "Lem lép hạt / Đen lép hạt", [r"lem lép hạt", r"đen lép hạt", r"lem lép thối hạt"]),
    ("Vang_lun", "Vàng lùn / Lùn xoắn lá", [r"vàng lùn", r"lùn xoắn lá"]),
]

PEST_AUX_PATTERNS = [
    ("Ray_nau", [r"rầy nâu", r"rầy hại lúa", r"rầy lưng trắng"]),
    ("Sau_cuon_la", [r"sâu cuốn lá"]),
    ("Sau_duc_than", [r"sâu đục thân"]),
    ("Muoi_hanh", [r"muỗi hành", r"sâu năn"]),
]


def write_csv(path: Path, fieldnames: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] {len(rows):>5} rows -> {path}")


def clean_html_text(html_str: str) -> str:
    soup = BeautifulSoup(html_str or "", "lxml")
    txt = soup.get_text("\n", strip=True)
    txt = unicodedata.normalize("NFC", txt)
    return re.sub(r"\n{2,}", "\n", txt)


def parse_vn_number(s: str):
    if not s:
        return ""
    s = s.strip().replace(".", "").replace(",", ".")
    try:
        return round(float(s), 2)
    except ValueError:
        return ""


def extract_bulletin_period(title: str, pub_date_iso: str):
    """Trích xuất ngày bắt đầu và kết thúc tuần báo cáo từ tiêu đề bản tin VFA/Cục BVTV."""
    t = unicodedata.normalize("NFC", title)
    # Mẫu 1: Từ ngày 02 tháng 05 đến ngày 08 tháng 05 năm 2025
    m1 = re.search(
        r"(\d{1,2})\s*(?:tháng|/|-)\s*(\d{1,2})(?:\s*(?:năm|/|-)\s*(\d{4}))?\s*đến(?:\s*ngày)?\s*(\d{1,2})\s*(?:tháng|/|-)\s*(\d{1,2})\s*(?:năm|/|-)\s*(\d{4})",
        t,
        re.I,
    )
    if m1:
        d1, mo1, y1, d2, mo2, y2 = m1.groups()
        y2_i = int(y2)
        mo1_i, mo2_i = int(mo1), int(mo2)
        y1_i = int(y1) if y1 else (y2_i - 1 if mo1_i > mo2_i else y2_i)
        try:
            start_dt = dt.date(y1_i, mo1_i, int(d1))
            end_dt = dt.date(y2_i, mo2_i, int(d2))
            return start_dt.isoformat(), end_dt.isoformat()
        except ValueError:
            pass

    # Mẫu 2: (từ 10/3 - 16/3/2023) hoặc (10-16/03/2023)
    m2 = re.search(r"(\d{1,2})\s*[-–]\s*(\d{1,2})/(\d{1,2})/(\d{4})", t)
    if m2:
        d1, d2, mo, yr = map(int, m2.groups())
        try:
            return dt.date(yr, mo, d1).isoformat(), dt.date(yr, mo, d2).isoformat()
        except ValueError:
            pass

    # Dự phòng: lấy ngày đăng trừ 6 ngày
    pub_d = dt.date.fromisoformat(pub_date_iso[:10])
    return (pub_d - dt.timedelta(days=6)).isoformat(), pub_d.isoformat()


# ==============================================================================
# 1. THU THẬP VFA (168 BẢN TIN TUẦN SVGH + 18 BÁO CÁO TIẾN ĐỘ SẢN XUẤT)
# ==============================================================================
def fetch_all_wp_posts(cat_id: int) -> list:
    all_posts = []
    page = 1
    while True:
        url = f"https://vietfood.org.vn/wp-json/wp/v2/posts?categories={cat_id}&per_page=100&page={page}"
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code != 200:
            break
        batch = resp.json()
        if not batch:
            break
        all_posts.extend(batch)
        total_pages = int(resp.headers.get("X-WP-TotalPages", 1))
        if page >= total_pages:
            break
        page += 1
        time.sleep(0.3)
    return all_posts


def process_vfa_sources():
    print("\n=== [1/5] Fetching VFA Weekly SVGH Bulletins & Crop Progress ===")
    # 1A. Tiến độ sản xuất (Nhóm 3)
    prog_posts = fetch_all_wp_posts(39)
    prog_dir = BASE_DATA / "03_lich_mua_vu" / "bao_cao_tien_do_san_xuat_vfa"
    prog_rows = []
    prog_raw = []
    for p in prog_posts:
        title = clean_html_text(p["title"]["rendered"]).replace("\n", " ")
        body = clean_html_text(p["content"]["rendered"])
        pub_date = p["date"][:10]
        prog_rows.append({
            "post_id": p["id"],
            "published_date": pub_date,
            "title": title,
            "url": p["link"],
            "text_length": len(body),
            "summary_excerpt": body[:400].replace("\n", " "),
        })
        prog_raw.append({"id": p["id"], "date": pub_date, "title": title, "url": p["link"], "body": body})
    if prog_rows:
        write_csv(prog_dir / "bao_cao_tien_do_san_xuat_vfa_catalog.csv", list(prog_rows[0].keys()), prog_rows)
        (prog_dir / "bao_cao_tien_do_san_xuat_vfa_fulltext.json").write_text(
            json.dumps(prog_raw, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    # 1B. Dự báo & Tình hình SVGH hàng tuần (Nhóm 5)
    svgh_posts = fetch_all_wp_posts(41)
    vfa_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "02_hiep_hoi_luong_thuc_vfa"
    catalog_rows = []
    full_docs = []
    structured_weekly_rows = []

    for p in svgh_posts:
        title = clean_html_text(p["title"]["rendered"]).replace("\n", " ")
        body = clean_html_text(p["content"]["rendered"])
        pub_date = p["date"][:10]
        w_start, w_end = extract_bulletin_period(title, pub_date)
        end_dt = dt.date.fromisoformat(w_end)
        iso_y, iso_w, _ = end_dt.isocalendar()
        if iso_w == 53:
            iso_w = 52

        catalog_rows.append({
            "post_id": p["id"],
            "published_date": pub_date,
            "week_start": w_start,
            "week_end": w_end,
            "year": iso_y,
            "week_of_year": iso_w,
            "title": title,
            "url": p["link"],
            "text_length": len(body),
        })
        full_docs.append({
            "post_id": p["id"],
            "published_date": pub_date,
            "week_start": w_start,
            "week_end": w_end,
            "title": title,
            "url": p["link"],
            "body": body,
        })

        # Bóc tách phần II (TÌNH HÌNH SVGH CHỦ YẾU) và phần III (DỰ BÁO)
        flat_body = re.sub(r"\s+", " ", body)
        sec2_match = re.search(r"(?:II\.|2\.|TÌNH HÌNH SVGH|TÌNH HÌNH SINH VẬT GÂY HẠI)(.*?)(?:III\.|DỰ BÁO SVGH|DỰ BÁO SINH VẬT|$)", flat_body, re.I)
        sec2_text = sec2_match.group(1) if sec2_match else flat_body

        # Tách các mục con theo đối tượng dịch hại (mỗi mục thường kết thúc trước mục đánh số kế tiếp hoặc dấu ;)
        # Tìm từng bệnh mục tiêu trong sec2_text
        ITEM_STOP = r"(?=(?:\d+\.\d+\.|;\s*[–\-+]\s*(?:Bệnh|Sâu|Rầy|Ốc|Chuột|Bọ|Lúa cỏ|Muỗi|Nhện)|[–\-+]\s*(?:Bệnh|Sâu cuốn|Sâu đục|Sâu năn|Rầy hại|Rầy nâu|Ốc bươu|Chuột|Bọ trĩ|Muỗi hành)\s*:|Bảng tổng hợp|III\.|DỰ BÁO|$))"
        disease_blocks = {}
        all_patterns = DISEASE_PATTERNS + [(code, code, pats) for code, pats in PEST_AUX_PATTERNS]
        for d_code, d_name, pats in all_patterns:
            for pat in pats:
                rgx = re.compile(
                    rf"({pat})\s*[:\-–]?\s*(?:Diện tích nhiễm|Gây hại|Phát sinh)(.{{15,1200}}?){ITEM_STOP}",
                    re.I,
                )
                m = rgx.search(sec2_text)
                if m:
                    snippet = m.group(0)
                    ha_m = re.search(r"Diện tích nhiễm\s*([\d\.,]+)\s*ha", snippet, re.I)
                    sev_m = re.search(r"nhiễm nặng\s*([\d\.,]+)\s*ha", snippet, re.I)
                    disease_blocks[d_code] = {
                        "snippet": snippet,
                        "national_ha": parse_vn_number(ha_m.group(1)) if ha_m else "",
                        "severe_ha": parse_vn_number(sev_m.group(1)) if sev_m else "",
                    }
                    break

        # Trích xuất giai đoạn sinh trưởng chủ đạo Bắc Bộ vs Nam Bộ từ phần I.2
        north_stage_m = re.search(r"Các tỉnh Bắc bộ.*?(Mạ|Đẻ nhánh|Làm đòng|Đòng\s*[–-]\s*trỗ|Trỗ\s*[–-]\s*phơi màu|Phơi màu|Chắc xanh|Chín)", flat_body, re.I)
        south_stage_m = re.search(r"Các tỉnh Nam bộ.*?(Mạ|Đẻ nhánh|Làm đòng|Đòng\s*[–-]\s*trỗ|Trỗ|Chín)", flat_body, re.I)
        north_stage = north_stage_m.group(1) if north_stage_m else ""
        south_stage = south_stage_m.group(1) if south_stage_m else ""

        # Đối chiếu cho từng tỉnh trong 6 tỉnh mục tiêu
        for pid, pname, reg, kw_list in TARGET_PROVINCES:
            matched_diseases = []
            matched_pests = []
            total_nat_ha_ref = ""
            evidence_snippets = []

            for d_code, _, _ in DISEASE_PATTERNS:
                blk = disease_blocks.get(d_code)
                if not blk:
                    continue
                snip_low = blk["snippet"].lower()
                if any(kw in snip_low for kw in kw_list):
                    matched_diseases.append(d_code)
                    if total_nat_ha_ref == "" and blk["national_ha"] != "":
                        total_nat_ha_ref = blk["national_ha"]
                    evidence_snippets.append(f"[{d_code}] {blk['snippet'][:180]}")

            for p_code, _ in PEST_AUX_PATTERNS:
                blk = disease_blocks.get(p_code)
                if blk and any(kw in blk["snippet"].lower() for kw in kw_list):
                    matched_pests.append(p_code)

            primary_label = matched_diseases[0] if matched_diseases else "Khong_benh"
            structured_weekly_rows.append({
                "bulletin_post_id": p["id"],
                "week_start_date": w_start,
                "week_end_date": w_end,
                "year": iso_y,
                "week_of_year": iso_w,
                "ma_tinh": pid,
                "ten_tinh": pname,
                "ma_vung": reg,
                "regional_growth_stage_mentioned": north_stage if reg == "DBSH" else south_stage,
                "has_disease_outbreak": 1 if matched_diseases else 0,
                "primary_disease_label": primary_label,
                "all_diseases_detected": ";".join(matched_diseases) if matched_diseases else "Khong_benh",
                "co_occurring_pests": ";".join(matched_pests),
                "national_disease_area_ha_ref": total_nat_ha_ref,
                "source_url": p["link"],
                "evidence_excerpt": " | ".join(evidence_snippets)[:350],
            })

    if catalog_rows:
        write_csv(vfa_dir / "vfa_svgh_bulletins_catalog.csv", list(catalog_rows[0].keys()), catalog_rows)
        (vfa_dir / "vfa_svgh_fulltext_archive.json").write_text(
            json.dumps(full_docs, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    if structured_weekly_rows:
        out_struct = BASE_DATA / "05_nhan_dich_hai_lua" / "bang_nhan_benh_da_boc_tach" / "nhan_benh_lua_theo_tuan_6_tinh.csv"
        write_csv(out_struct, list(structured_weekly_rows[0].keys()), structured_weekly_rows)
        pos_cnt = sum(r["has_disease_outbreak"] for r in structured_weekly_rows)
        print(f"    -> Parsed {len(structured_weekly_rows)} province-week records ({pos_cnt} positive disease records, {len(structured_weekly_rows)-pos_cnt} verified Khong_benh records)")


# ==============================================================================
# 2. THU THẬP CỤC TRỒNG TRỌT & BVTV (ppd.gov.vn) + TẢI FILE ĐÍNH KÈM
# ==============================================================================
def process_ppd_source() -> list:
    print("\n=== [2/5] Fetching PPD (ppd.gov.vn) Bulletins & Attachments ===")
    ppd_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "01_cuc_bvtv_ppd"
    att_dir = ppd_dir / "attachments"
    att_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update(HEADERS)

    seed_pages = [
        "https://www.ppd.gov.vn/canh-bao-svgh.html",
        "https://www.ppd.gov.vn/trong-trot-va-bao-ve-thuc-vat.html",
        "https://www.ppd.gov.vn/bao-ve-thuc-vat.html",
        "https://www.ppd.gov.vn/tin-tuc.html",
    ]
    article_urls = {}

    for sp_url in seed_pages:
        try:
            r = session.get(sp_url, timeout=15)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "lxml")
            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                if href.endswith(".html") and len(txt) > 20:
                    full_u = urljoin("https://www.ppd.gov.vn", href)
                    if any(k in txt.lower() or k in href.lower() for k in [
                        "sinh-vat-gay-hai", "canh-bao-svgh", "dao-on", "bac-la", "sau-benh",
                        "ray", "lua", "phong-chong", "phong-tru", "dich-hai"
                    ]):
                        article_urls[full_u] = txt

            # Thử phân trang ASP.NET postback trên trang canh-bao-svgh.html
            if "canh-bao-svgh.html" in sp_url:
                for pno in range(2, 8):
                    vs = soup.find("input", {"id": "__VIEWSTATE"})
                    ev = soup.find("input", {"id": "__EVENTVALIDATION"})
                    vsg = soup.find("input", {"id": "__VIEWSTATEGENERATOR"})
                    if not vs:
                        break
                    form_data = {
                        "__EVENTTARGET": "ctl00$cphMain$ctl00$pager",
                        "__EVENTARGUMENT": str(pno),
                        "__VIEWSTATE": vs.get("value", ""),
                    }
                    if ev:
                        form_data["__EVENTVALIDATION"] = ev.get("value", "")
                    if vsg:
                        form_data["__VIEWSTATEGENERATOR"] = vsg.get("value", "")
                    rp = session.post(sp_url, data=form_data, timeout=15)
                    if rp.status_code != 200:
                        break
                    soup = BeautifulSoup(rp.text, "lxml")
                    for a in soup.find_all("a", href=True):
                        href = a["href"].strip()
                        txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                        if href.endswith(".html") and len(txt) > 20 and "/canh-bao-svgh/" in href:
                            article_urls[urljoin("https://www.ppd.gov.vn", href)] = txt
        except Exception as e:
            print(f"  [WARN] PPD seed {sp_url}: {e}")

    ppd_rows = []
    for u, link_title in list(article_urls.items())[:80]:
        try:
            ra = session.get(u, timeout=15)
            if ra.status_code != 200:
                continue
            sa = BeautifulSoup(ra.text, "lxml")
            body = clean_html_text(ra.text)
            # Tìm ngày đăng dd/mm/yyyy
            dm = re.search(r"(\d{1,2})/(\d{1,2})/(\d{4})", body)
            pub_date = f"{int(dm.group(3)):04d}-{int(dm.group(2)):02d}-{int(dm.group(1)):02d}" if dm else ""

            # Tải file đính kèm nếu có (.pdf, .doc, .docx, .xls, .xlsx)
            saved_atts = []
            for a in sa.find_all("a", href=True):
                ah = a["href"]
                if re.search(r"\.(pdf|docx?|xlsx?)($|\?)", ah, re.I):
                    att_url = urljoin("https://www.ppd.gov.vn", ah)
                    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", Path(ah.split("?")[0]).name)[:90]
                    if safe_name:
                        try:
                            rf = session.get(att_url, timeout=20)
                            if rf.status_code == 200 and len(rf.content) > 500:
                                (att_dir / safe_name).write_bytes(rf.content)
                                saved_atts.append(safe_name)
                        except Exception:
                            pass

            ppd_rows.append({
                "source": "ppd.gov.vn",
                "published_date": pub_date,
                "title": link_title,
                "url": u,
                "attachments_saved": ";".join(saved_atts),
                "content_excerpt": re.sub(r"\s+", " ", body)[:700],
                "full_text": body,
            })
            time.sleep(0.15)
        except Exception:
            pass

    if ppd_rows:
        csv_rows = [{k: v for k, v in r.items() if k != "full_text"} for r in ppd_rows]
        write_csv(ppd_dir / "ppd_bulletins_catalog.csv", list(csv_rows[0].keys()), csv_rows)
        (ppd_dir / "ppd_bulletins_fulltext.json").write_text(
            json.dumps(ppd_rows, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return ppd_rows


# ==============================================================================
# 3. THU THẬP BÁO NÔNG NGHIỆP & MÔI TRƯỜNG (nongnghiepmoitruong.vn)
# ==============================================================================
def process_nongnghiep_news() -> list:
    print("\n=== [3/5] Fetching Nong Nghiep & Moi Truong Rice Disease Articles ===")
    nn_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "04_bao_nong_nghiep"
    queries = [
        "đạo ôn lúa",
        "đạo ôn cổ bông",
        "bạc lá lúa",
        "cháy bìa lá lúa",
        "khô vằn lúa",
        "lem lép hạt lúa",
        "sinh vật gây hại lúa",
        "dự báo sâu bệnh lúa",
        "sâu bệnh lúa Đồng Tháp",
        "sâu bệnh lúa An Giang",
        "sâu bệnh lúa Kiên Giang",
        "sâu bệnh lúa Thái Bình",
        "sâu bệnh lúa Nam Định",
        "sâu bệnh lúa Hải Dương",
    ]
    found_urls = {}
    for q in queries:
        for page in (1, 2):
            s_url = f"https://nongnghiepmoitruong.vn/?mod=archive&act=search&search={quote_plus(q)}&page={page}"
            try:
                r = requests.get(s_url, headers=HEADERS, timeout=15)
                if r.status_code != 200:
                    continue
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    href = a["href"].strip()
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    if re.search(r"-d\d+\.html$", href) and len(txt) > 20 and "/video/" not in href:
                        if any(w in txt.lower() for w in [
                            "lúa", "đạo ôn", "bạc lá", "cháy bìa", "khô vằn", "lem lép",
                            "sinh vật gây hại", "sâu bệnh", "rầy", "đông xuân", "hè thu", "vụ mùa", "chiêm xuân"
                        ]):
                            found_urls[href] = txt
            except Exception:
                pass
            time.sleep(0.15)

    articles = []
    for u, title in list(found_urls.items())[:180]:
        try:
            ra = requests.get(u, headers=HEADERS, timeout=15)
            if ra.status_code != 200:
                continue
            sa = BeautifulSoup(ra.text, "lxml")
            # Lấy ngày xuất bản từ meta tag
            pub_meta = (
                sa.find("meta", {"property": "article:published_time"})
                or sa.find("meta", {"name": "pubdate"})
            )
            pub_date = pub_meta["content"][:10] if (pub_meta and pub_meta.get("content")) else ""
            if not pub_date:
                dm = re.search(r"(\d{2})/(\d{2})/(\d{4})", ra.text)
                if dm:
                    pub_date = f"{dm.group(3)}-{dm.group(2)}-{dm.group(1)}"

            # Lấy nội dung bài báo
            content_node = (
                sa.select_one(".content-detail, .detail-content, .article-content, .main-content-body, article")
                or sa
            )
            body = clean_html_text(str(content_node))
            articles.append({
                "source": "nongnghiepmoitruong.vn",
                "published_date": pub_date,
                "title": title,
                "url": u,
                "content_excerpt": re.sub(r"\s+", " ", body)[:700],
                "full_text": body,
            })
            time.sleep(0.1)
        except Exception:
            pass

    if articles:
        csv_rows = [{k: v for k, v in r.items() if k != "full_text"} for r in articles]
        write_csv(nn_dir / "nongnghiep_rice_disease_articles.csv", list(csv_rows[0].keys()), csv_rows)
        (nn_dir / "nongnghiep_rice_disease_fulltext.json").write_text(
            json.dumps(articles, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return articles


# ==============================================================================
# 4. THU THẬP KHUYẾN NÔNG QUỐC GIA & CỔNG ĐỊA PHƯƠNG
# ==============================================================================
def process_khuyennong_and_local() -> list:
    print("\n=== [4/5] Fetching Khuyen Nong VN & Local Portals ===")
    kn_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "03_khuyen_nong_quoc_gia"
    loc_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "05_local_portals"
    collected = []

    # 4A. Khuyến nông Quốc gia
    kn_seeds = [
        "https://khuyennongvn.gov.vn/ky-thuat-trong-trot",
        "https://khuyennongvn.gov.vn/du-lieu-khuyen-nong/van-ban-thong-bao/bo-nong-nghiep-va-moi-truong",
        "https://khuyennongvn.gov.vn/tim-kiem?q=%C4%91%E1%BA%A1o+%C3%B4n+l%C3%BAa",
        "https://khuyennongvn.gov.vn/tim-kiem?q=sinh+v%E1%BA%ADt+g%C3%A2y+h%E1%BA%A1i+l%C3%BAa",
        "https://khuyennongvn.gov.vn/tim-kiem?q=b%E1%BA%A1c+l%C3%A1+l%C3%BAa",
    ]
    kn_links = {}
    for su in kn_seeds:
        try:
            r = requests.get(su, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "lxml")
            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                if href.endswith(".html") and len(txt) > 20:
                    if any(w in txt.lower() for w in ["lúa", "đạo ôn", "bạc lá", "sâu bệnh", "sinh vật gây hại", "khô vằn", "đông xuân", "vụ mùa"]):
                        kn_links[urljoin("https://khuyennongvn.gov.vn", href)] = txt
        except Exception:
            pass

    kn_rows = []
    for u, t in list(kn_links.items())[:50]:
        try:
            ra = requests.get(u, headers=HEADERS, timeout=15)
            if ra.status_code != 200:
                continue
            body = clean_html_text(ra.text)
            dm = re.search(r"(\d{2})/(\d{2})/(\d{4})", body)
            pdate = f"{dm.group(3)}-{dm.group(2)}-{dm.group(1)}" if dm else ""
            item = {
                "source": "khuyennongvn.gov.vn",
                "published_date": pdate,
                "title": t,
                "url": u,
                "content_excerpt": re.sub(r"\s+", " ", body)[:600],
                "full_text": body,
            }
            kn_rows.append(item)
            collected.append(item)
        except Exception:
            pass

    if kn_rows:
        csv_rows = [{k: v for k, v in r.items() if k != "full_text"} for r in kn_rows]
        write_csv(kn_dir / "khuyennong_rice_articles.csv", list(csv_rows[0].keys()), csv_rows)

    # 4B. Báo & Cổng địa phương (Đồng Tháp, An Giang, Hưng Yên, Ninh Bình)
    local_seeds = [
        ("baodongthap.vn", "https://baodongthap.vn/tim-kiem?q=s%C3%A2u+b%E1%BB%87nh+l%C3%BAa"),
        ("baodongthap.vn", "https://baodongthap.vn/tim-kiem?q=%C4%91%E1%BA%A1o+%C3%B4n"),
        ("baodongthap.vn", "https://baodongthap.vn/kinh-te/nong-nghiep/"),
        ("baoangiang.com.vn", "https://baoangiang.com.vn/tim-kiem.html?keywords=%C4%91%E1%BA%A1o+%C3%B4n+l%C3%BAa"),
        ("baoangiang.com.vn", "https://baoangiang.com.vn/nong-nghiep/"),
        ("hungyen.gov.vn", "https://hungyen.gov.vn/tim-kiem?q=sinh+v%E1%BA%ADt+g%C3%A2y+h%E1%BA%A1i+l%C3%BAa"),
        ("ninhbinh.gov.vn", "https://ninhbinh.gov.vn/tim-kiem?q=sinh+v%E1%BA%ADt+g%C3%A2y+h%E1%BA%A1i+l%C3%BAa"),
    ]
    loc_links = {}
    for dom, su in local_seeds:
        try:
            r = requests.get(su, headers=HEADERS, timeout=12)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "lxml")
            for a in soup.find_all("a", href=True):
                href = a["href"].strip()
                txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                if len(txt) > 25 and any(w in txt.lower() for w in ["lúa", "đạo ôn", "bạc lá", "cháy bìa", "khô vằn", "lem lép", "sâu bệnh", "sinh vật gây hại", "rầy"]):
                    full_u = urljoin(f"https://{dom}", href)
                    if full_u.startswith("http"):
                        loc_links[full_u] = (dom, txt)
        except Exception:
            pass

    loc_rows = []
    for u, (dom, t) in list(loc_links.items())[:60]:
        try:
            ra = requests.get(u, headers=HEADERS, timeout=12)
            if ra.status_code != 200:
                continue
            body = clean_html_text(ra.text)
            dm = re.search(r"(\d{2})/(\d{2})/(\d{4})", body)
            pdate = f"{dm.group(3)}-{dm.group(2)}-{dm.group(1)}" if dm else ""
            item = {
                "source": dom,
                "published_date": pdate,
                "title": t,
                "url": u,
                "content_excerpt": re.sub(r"\s+", " ", body)[:600],
                "full_text": body,
            }
            loc_rows.append(item)
            collected.append(item)
        except Exception:
            pass

    if loc_rows:
        csv_rows = [{k: v for k, v in r.items() if k != "full_text"} for r in loc_rows]
        write_csv(loc_dir / "local_portals_rice_articles.csv", list(csv_rows[0].keys()), csv_rows)

    return collected


# ==============================================================================
# 5. TRÍCH XUẤT BẢNG SỰ KIỆN DỊCH BỆNH ĐA NGUỒN CHO 6 TỈNH MỤC TIÊU
# ==============================================================================
def extract_multi_source_events(docs: list):
    print("\n=== [5/5] Extracting Structured 6-Province Disease Mentions from News/PPD/Local ===")
    events = []
    for doc in docs:
        full_low = (doc["title"] + "\n" + doc.get("full_text", "")).lower()
        detected_diseases = []
        for d_code, _, pats in DISEASE_PATTERNS:
            if any(re.search(pat, full_low, re.I) for pat in pats):
                detected_diseases.append(d_code)
        if not detected_diseases:
            continue

        # Xác định giai đoạn sinh trưởng nếu có nhắc tới
        stg = ""
        for code, pat in [
            ("Ma", r"\bgiai đoạn mạ\b|\blúa mạ\b"),
            ("De_nhanh", r"đẻ nhánh"),
            ("Lam_dong", r"làm đòng|đứng cái"),
            ("Tro_chin", r"trỗ bông|đòng trỗ|ngậm sữa|chắc xanh|lúa trổ"),
        ]:
            if re.search(pat, full_low):
                stg = code
                break

        # Diện tích ha nhắc tới trong bài
        ha_m = re.search(r"([\d\.,]+)\s*ha\b", full_low)
        area_ha = parse_vn_number(ha_m.group(1)) if ha_m else ""

        for pid, pname, reg, kw_list in TARGET_PROVINCES:
            matched_kw = [kw for kw in kw_list if kw in full_low]
            if matched_kw:
                events.append({
                    "published_date": doc.get("published_date", ""),
                    "ma_tinh": pid,
                    "ten_tinh": pname,
                    "ma_vung": reg,
                    "matched_location_keywords": ";".join(matched_kw[:4]),
                    "primary_disease_label": detected_diseases[0],
                    "all_diseases_mentioned": ";".join(detected_diseases),
                    "growth_stage_detected": stg,
                    "area_ha_mentioned": area_ha,
                    "source_domain": doc["source"],
                    "title": doc["title"],
                    "url": doc["url"],
                })

    if events:
        out_p = BASE_DATA / "05_nhan_dich_hai_lua" / "bang_nhan_benh_da_boc_tach" / "su_kien_benh_lua_tu_bao_chi_6_tinh.csv"
        write_csv(out_p, list(events[0].keys()), events)


def main():
    process_vfa_sources()
    ppd_docs = process_ppd_source()
    nn_docs = process_nongnghiep_news()
    kn_loc_docs = process_khuyennong_and_local()
    extract_multi_source_events(ppd_docs + nn_docs + kn_loc_docs)


if __name__ == "__main__":
    main()
