# -*- coding: utf-8 -*-
"""
Script 04 (Phiên bản Thẩm định Đa nhãn - Q1, Q3, Q5, R2, R3, R6, T3):
  1. Đọc an toàn kho lưu trữ toàn văn gốc đã thu thập (168 bản tin tuần VFA, 16 văn bản Cục BVTV,
     97 bài Báo Nông nghiệp, 8 bài Khuyến nông) để đảm bảo tính tái lập 100% (không mất dữ liệu cũ).
  2. Thu thập BỔ SUNG chuyên sâu nguồn nhãn cho 3 tỉnh ĐBSH (Thái Bình, Nam Định, Hải Dương) từ:
     - Chi cục TT&BVTV Hải Phòng mới (chicuctrongtrotvabaovethucvat.haiphong.gov.vn - phụ trách cả Hải Dương sau 07/2025)
     - Sở NN&MT Hưng Yên mới & cổng huyện Đông Hưng, Kiến Xương (sonnmt.hungyen.gov.vn, donghung/kienxuong.hungyen.gov.vn)
     - Sở NN&MT Ninh Bình mới & cổng huyện Nam Trực, Hải Hậu, Giao Thủy, Nghĩa Hưng (sonnmt.ninhbinh.gov.vn, *.ninhbinh.gov.vn)
     - Báo Hải Dương (baohaiduong.vn)
     - Truy vấn chuyên sâu ĐBSH trên Báo Nông nghiệp & Môi trường (nongnghiepmoitruong.vn), Cục TT&BVTV (ppd.gov.vn),
       và Khuyến nông Quốc gia (khuyennongvn.gov.vn).
     Lưu tách biệt tại: data/05_nhan_dich_hai_lua/nguon_thu_thap_goc/05_bo_sung_mien_bac_dbsh/
  3. Chuẩn hóa bóc tách ĐA NHÃN (4 cờ nhị phân):
     - co_dao_on (gộp Dao_on_la + Dao_on_co_bong), co_bac_la, co_kho_van, co_lem_lep
     - Ánh xạ đầy đủ từ khóa huyện -> tỉnh gốc theo bảng `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` (loại từ khóa trùng tên liên tỉnh).
     - Bóc tách giai đoạn lúa theo tỉnh (nếu có) làm cột tham khảo R6 (không đưa vào mô hình).
     - Gắn `nguon_nhan` ('vfa', 'chi_cuc_tinh', 'cuc_ttbvtv', 'bao_chi') và `do_tin_cay_nhan` ('cao', 'thap') theo đúng R2.
     - Kiểm tra tự động (T3): Mọi bản tin tuần VFA phải bóc tách được >= 1 khối SVGH; cảnh báo nếu tỉ lệ không bệnh theo tháng bất thường.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import re
import time
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote_plus, urljoin

import requests
from bs4 import BeautifulSoup

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_DATA = PROJECT_ROOT / "data"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
}
PHIEN_BAN_REGEX = "v2.0_multilabel_2026_12"
NGAY_SAP_NHAP_HANH_CHINH = "2025-07-01"

# Các tên huyện bị trùng ở nhiều tỉnh khác nhau trên cả nước -> không khớp đơn lẻ nếu không đi kèm tên tỉnh
AMBIGUOUS_DISTRICT_KEYWORDS = {
    "châu thành",
    "tam nông",
    "thanh bình",
    "phú tân",
    "tân châu",
    "chợ mới",
    "an phú",
}

DISEASE_PATTERNS = [
    ("Dao_on_co_bong", "Đạo ôn cổ bông", [r"đạo ôn cổ bông", r"đạo ôn cổ gié", r"đạo ôn hại cổ bông"]),
    ("Dao_on_la", "Đạo ôn lá", [r"đạo ôn lá", r"đạo ôn hại lá", r"bệnh đạo ôn(?!\s*(?:cổ|hại cổ))", r"\bđạo ôn\b(?!\s*(?:cổ|hại cổ))"]),
    ("Bac_la", "Bạc lá / Cháy bìa lá", [r"bạc lá", r"cháy bìa lá", r"đốm sọc vi khuẩn"]),
    ("Kho_van", "Khô vằn", [r"khô vằn"]),
    ("Lem_lep_hat", "Lem lép hạt / Đen lép hạt", [r"lem lép hạt", r"đen lép hạt", r"lem lép thối hạt"]),
    ("Vang_lun", "Vàng lùn / Lùn xoắn lá", [r"vàng lùn", r"lùn xoắn lá"]),
]

PEST_AUX_PATTERNS = [
    ("Ray_nau", [r"rầy nâu", r"rầy hại lúa", r"rầy lưng trắng", r"rầy các loại"]),
    ("Sau_cuon_la", [r"sâu cuốn lá"]),
    ("Sau_duc_than", [r"sâu đục thân"]),
    ("Muoi_hanh", [r"muỗi hành", r"sâu năn"]),
    ("Oc_buou_vang", [r"ốc bươu vàng"]),
    ("Chuot", [r"chuột"]),
]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] {len(rows):>5} dong -> {path}")


def clean_html_text(html_str: str) -> str:
    soup = BeautifulSoup(html_str or "", "lxml")
    for bad in soup(["script", "style", "noscript"]):
        bad.decompose()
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


def load_province_keyword_map() -> list[tuple[str, str, str, list[str]]]:
    """
    Đọc bảng `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` để xây dựng danh sách từ khóa
    tỉnh gốc + các huyện đặc trưng (không trùng tên liên tỉnh) cho 6 tỉnh mục tiêu.
    """
    map_path = BASE_DATA / "01_vi_tri_dia_ly" / "anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv"
    by_prov: dict[str, dict] = {}
    with map_path.open("r", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            pid = r["ma_tinh"]
            if pid not in by_prov:
                by_prov[pid] = {
                    "ten_tinh": r["ten_tinh_goc"],
                    "ma_vung": r["ma_vung"],
                    "keywords": [unicodedata.normalize("NFC", r["ten_tinh_goc"]).lower()],
                }
            kw = unicodedata.normalize("NFC", r["tu_khoa_tim_kiem"]).strip().lower()
            if kw and kw not in AMBIGUOUS_DISTRICT_KEYWORDS and kw not in by_prov[pid]["keywords"]:
                by_prov[pid]["keywords"].append(kw)

    # Bổ sung biến thể chính tả phổ biến (ví dụ Trạm Kim Môn = Kinh Môn tại Hải Dương)
    if "hai_duong" in by_prov and "kim môn" not in by_prov["hai_duong"]["keywords"]:
        by_prov["hai_duong"]["keywords"].append("kim môn")

    order = ["kien_giang", "an_giang", "dong_thap", "thai_binh", "nam_dinh", "hai_duong"]
    return [(pid, by_prov[pid]["ten_tinh"], by_prov[pid]["ma_vung"], by_prov[pid]["keywords"]) for pid in order]


def keyword_in_text(kw: str, text_low: str) -> bool:
    """Khớp từ khóa địa danh theo ranh giới từ để tránh khớp nhầm chuỗi con."""
    pat = rf"(?<![\wÀ-ỹ]){re.escape(kw)}(?![\wÀ-ỹ])"
    return re.search(pat, text_low, re.I) is not None


def diseases_to_four_flags(codes: list[str] | set[str]) -> dict[str, int]:
    s = set(codes)
    return {
        "co_dao_on": 1 if ("Dao_on_la" in s or "Dao_on_co_bong" in s) else 0,
        "co_bac_la": 1 if "Bac_la" in s else 0,
        "co_kho_van": 1 if "Kho_van" in s else 0,
        "co_lem_lep": 1 if "Lem_lep_hat" in s else 0,
    }


def extract_date_from_text(title: str, body: str, url: str = "") -> str:
    """Trích xuất ngày đăng YYYY-MM-DD từ tiêu đề, URL hoặc nội dung bài viết."""
    combined_title = unicodedata.normalize("NFC", title or "")
    # Ưu tiên khoảng ngày trong tiêu đề thông báo: từ ngày dd/mm/yyyy - dd/mm/yyyy
    m_range = re.search(
        r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{4}))?\s*(?:[-–]|đến)\s*(?:ngày\s*)?(\d{1,2})[/-](\d{1,2})[/-](\d{4})",
        combined_title,
        re.I,
    )
    if m_range:
        _, _, _, d2, mo2, y2 = m_range.groups()
        try:
            return dt.date(int(y2), int(mo2), int(d2)).isoformat()
        except ValueError:
            pass

    for src in (combined_title, url, (body or "")[:2500]):
        for m in re.finditer(r"(\d{1,2})[/-](\d{1,2})[/-](20(?:1\d|2[0-6]))", src):
            d_i, m_i, y_i = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if 1 <= m_i <= 12 and 1 <= d_i <= 31:
                try:
                    return dt.date(y_i, m_i, d_i).isoformat()
                except ValueError:
                    continue
        m_iso = re.search(r"(20(?:1\d|2[0-6]))-(\d{2})-(\d{2})", src)
        if m_iso:
            try:
                return dt.date(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))).isoformat()
            except ValueError:
                pass
    return ""


def extract_stage_for_province_or_region(flat_body: str, kw_list: list[str], reg: str) -> str:
    """
    Trích xuất giai đoạn lúa thực tế đang chiếm diện tích lớn nhất trên đồng ruộng từ Phần I.2
    của bản tin VFA (chỉ làm cột tham khảo kiểm chứng tỉ lệ khớp R6, không đưa vào mô hình):
      1. Cắt đúng mục `2.1. Các tỉnh Bắc Bộ` (cho ĐBSH) hoặc `2.4. Các tỉnh Nam Bộ` (cho ĐBSCL).
      2. Nếu có câu văn nêu đích danh tỉnh/huyện kèm giai đoạn -> ưu tiên lấy giai đoạn đó.
      3. Ngược lại, quét các cặp `(Giai đoạn sinh trưởng + Diện tích hiện tại ha)` trên đồng ruộng
         (bỏ cột 'Thu hoạch' đã gặt xong và tránh khớp nhầm 'Trà chính vụ' thành 'chín'), cộng dồn
         diện tích theo từng nhóm giai đoạn và chọn giai đoạn có diện tích đứng ruộng lớn nhất.
    """
    STAGE_TOKEN = (
        r"(Gieo\s*[–\-]\s*mũi\s*chông|Bén\s*rễ\s*[–\-]\s*hồi\s*xanh|Gieo\s*mạ|\bMạ\b"
        r"|Cuối\s*đẻ\s*nhánh\s*[–\-]\s*Phân\s*hóa\s*đòng|Đẻ\s*nhánh(?:\s*[–\-]\s*làm\s*đòng)?"
        r"|Đứng\s*cái\s*[–\-]?\s*(?:Làm\s*)?đòng|Phân\s*hóa\s*đòng|Làm\s*đòng"
        r"|Đòng\s*(?:già\s*)?[–\-]\s*tr[ỗổ](?:\s*[–\-]\s*ngậm\s*sữa)?|Tr[ỗổ]\s*[–\-]\s*phơi\s*màu|Tr[ỗổ]\s*bông|\bTr[ỗổ]\b"
        r"|Ngậm\s*sữa\s*[–\-]\s*Chắc\s*xanh|Chắc\s*xanh|Đỏ\s*đuôi(?:\s*[–\-]\s*Chín)?|\bChín\b(?!\s*h\b)(?!h))"
    )

    sec1_m = re.search(r"^(.*?)(?:II\.|2\.\s*TÌNH HÌNH SVGH|TÌNH HÌNH SVGH|TÌNH HÌNH SINH VẬT GÂY HẠI)", flat_body, re.I)
    sec1_text = sec1_m.group(1) if sec1_m else flat_body[:4500]

    if reg == "DBSH":
        reg_m = re.search(r"2\.1\.\s*Các tỉnh Bắc\s*Bộ(.*?)(?:2\.2\.|$)", sec1_text, re.I)
    else:
        reg_m = re.search(r"2\.4\.\s*Các tỉnh Nam\s*Bộ(.*?)$", sec1_text, re.I)
    reg_text = reg_m.group(1) if reg_m else sec1_text

    # 1. Kiểm tra câu nêu đích danh tỉnh
    for sent in re.split(r"[\.;\n]", reg_text):
        sent_low = sent.lower()
        if any(keyword_in_text(kw, sent_low) for kw in kw_list):
            sm = re.search(STAGE_TOKEN, sent, re.I)
            if sm:
                return sm.group(1).strip()

    # 2. Quét cặp (giai đoạn -> diện tích ha) để lấy giai đoạn chiếm diện tích lớn nhất trên đồng
    pair_rgx = re.compile(
        rf"{STAGE_TOKEN}(?:\s*[–\-]\s*Thu\s*hoạch)?\s+([\d\.]+(?:,\d+)?)\b",
        re.I,
    )
    area_by_label: dict[str, float] = defaultdict(float)
    for m in pair_rgx.finditer(reg_text):
        lbl = m.group(1).strip()
        val = parse_vn_number(m.group(2))
        if isinstance(val, (int, float)) and val > 0:
            area_by_label[lbl] += float(val)

    if area_by_label:
        best_lbl = max(area_by_label.items(), key=lambda kv: kv[1])[0]
        return best_lbl

    # 3. Dự phòng cho định dạng bản tin cũ (2020-2022 viết dạng câu văn không kẻ bảng)
    sm_all = list(re.finditer(STAGE_TOKEN, reg_text, re.I))
    return sm_all[0].group(1).strip() if sm_all else ""


# ==============================================================================
# 1. ĐỌC & BÓC TÁCH ĐA NHÃN 168 BẢN TIN ĐỊNH KỲ HÀNG TUẦN VFA (CÓ KIỂM ĐỊNH T3)
# ==============================================================================
def parse_vfa_archive_multilabel(target_provinces: list) -> list[dict]:
    print("\n=== [1/4] Bóc tách Đa nhãn từ Kho lưu trữ 168 Bản tin tuần VFA (kèm kiểm tra tự động T3) ===")
    vfa_json = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "02_hiep_hoi_luong_thuc_vfa" / "toan_van_168_ban_tin_svgh_tuan.json"
    if not vfa_json.exists():
        raise FileNotFoundError(f"Không tìm thấy kho bản tin VFA: {vfa_json}")

    docs = json.loads(vfa_json.read_text(encoding="utf-8"))
    ITEM_STOP = r"(?=(?:\d+\.\d+\.|;\s*[–\-+]\s*(?:Bệnh|Sâu|Rầy|Ốc|Chuột|Bọ|Lúa cỏ|Muỗi|Nhện)|[–\-+]\s*(?:Bệnh|Sâu cuốn|Sâu đục|Sâu năn|Rầy hại|Rầy nâu|Ốc bươu|Chuột|Bọ trĩ|Muỗi hành)\s*[:]|Bảng tổng hợp|III\.|DỰ BÁO|$))"

    structured_rows = []
    zero_block_bulletins = []

    for doc in docs:
        post_id = doc["ma_ban_tin"]
        w_start = doc["ngay_bat_dau_tuan"]
        w_end = doc["ngay_ket_thuc_tuan"]
        title = doc["tieu_de"]
        url = doc["duong_dan_nguon"]
        body = unicodedata.normalize("NFC", doc["noi_dung_toan_van"])

        end_dt = dt.date.fromisoformat(w_end)
        iso_y, iso_w, _ = end_dt.isocalendar()
        if iso_w == 53:
            iso_w = 52

        flat_body = re.sub(r"\s+", " ", body)
        sec2_match = re.search(
            r"(?:II\.|2\.|TÌNH HÌNH SVGH|TÌNH HÌNH SINH VẬT GÂY HẠI)(.*?)(?:III\.|DỰ BÁO SVGH|DỰ BÁO SINH VẬT|$)",
            flat_body,
            re.I,
        )
        sec2_text = sec2_match.group(1) if sec2_match else flat_body
        sec3_match = re.search(r"(?:III\.|DỰ BÁO SVGH|DỰ BÁO SINH VẬT)(.*)$", flat_body, re.I)
        sec3_text = sec3_match.group(1) if sec3_match else ""

        # Dùng finditer để gộp TẤT CẢ các đoạn mô tả của cùng 1 bệnh trong Phần II (sửa lỗi đoạn nháp bị cắt giữa chừng)
        disease_blocks: dict[str, dict] = {}
        all_patterns = DISEASE_PATTERNS + [(code, code, pats) for code, pats in PEST_AUX_PATTERNS]
        for d_code, _, pats in all_patterns:
            snippets = []
            nat_ha = ""
            for pat in pats:
                rgx = re.compile(
                    rf"({pat})\s*[:\-–]?\s*(?:Diện tích nhiễm|Gây hại|Phát sinh|Xuất hiện|Hại)(.{{10,1400}}?){ITEM_STOP}",
                    re.I,
                )
                for m in rgx.finditer(sec2_text):
                    snip = m.group(0)
                    snippets.append(snip)
                    if nat_ha == "":
                        ha_m = re.search(r"Diện tích nhiễm\s*([\d\.,]+)\s*ha", snip, re.I)
                        if ha_m:
                            nat_ha = parse_vn_number(ha_m.group(1))
            if snippets:
                disease_blocks[d_code] = {
                    "snippet": " || ".join(snippets),
                    "national_ha": nat_ha,
                }

        # Kiểm tra dự phòng nếu bản tin viết câu tự do trong Phần II (không có cụm "Diện tích nhiễm")
        if not disease_blocks:
            for d_code, _, pats in all_patterns:
                for pat in pats:
                    for sent in re.split(r"[;\.]", sec2_text):
                        if re.search(pat, sent, re.I) and len(sent.strip()) > 20:
                            disease_blocks[d_code] = {"snippet": sent.strip(), "national_ha": ""}
                            break

        if not disease_blocks:
            zero_block_bulletins.append((post_id, w_end, title))

        # Trích xuất tóm tắt dự báo vùng ở Phần III (lưu tham khảo)
        north_fc_m = re.search(r"(?:Các tỉnh\s*)?Bắc\s*Bộ\s*[:\-]?(.*?)(?:b\)|Các tỉnh Bắc Trung Bộ|Các tỉnh Duyên hải|$)", sec3_text, re.I)
        south_fc_m = re.search(r"(?:Các tỉnh\s*)?(?:Nam\s*Bộ|ĐBSCL)\s*[:\-]?(.*?)(?:Trên cây trồng khác|IV\.|$)", sec3_text, re.I)
        north_fc_codes = [c for c, _, pats in DISEASE_PATTERNS if north_fc_m and any(re.search(p, north_fc_m.group(1), re.I) for p in pats)]
        south_fc_codes = [c for c, _, pats in DISEASE_PATTERNS if south_fc_m and any(re.search(p, south_fc_m.group(1), re.I) for p in pats)]

        for pid, pname, reg, kw_list in target_provinces:
            matched_diseases = []
            matched_pests = []
            total_nat_ha_ref = ""
            evidence_snippets = []

            for d_code, _, _ in DISEASE_PATTERNS:
                blk = disease_blocks.get(d_code)
                if not blk:
                    continue
                snip_low = blk["snippet"].lower()
                if any(keyword_in_text(kw, snip_low) for kw in kw_list):
                    matched_diseases.append(d_code)
                    if total_nat_ha_ref == "" and blk["national_ha"] != "":
                        total_nat_ha_ref = blk["national_ha"]
                    evidence_snippets.append(f"[{d_code}] {blk['snippet'][:180]}")

            for p_code, _ in PEST_AUX_PATTERNS:
                blk = disease_blocks.get(p_code)
                if blk and any(keyword_in_text(kw, blk["snippet"].lower()) for kw in kw_list):
                    matched_pests.append(p_code)

            flags = diseases_to_four_flags(matched_diseases)
            has_4_target = int(any(flags.values()))

            # Quy tắc độ tin cậy nhãn R2 (đã chốt):
            # - ĐBSCL: vùng giám sát trọng tâm của VFA -> 'cao'
            # - ĐBSH: nếu VFA có ghi nhận rõ bệnh mục tiêu tại tỉnh -> 'cao'; nếu không nhắc tên tỉnh ở phần bệnh -> 'thap'
            if reg == "DBSCL":
                confidence = "cao"
            else:
                confidence = "cao" if has_4_target == 1 else "thap"

            stage_ref = extract_stage_for_province_or_region(flat_body, kw_list, reg)
            fc_list = north_fc_codes if reg == "DBSH" else south_fc_codes

            structured_rows.append({
                "ma_ban_tin": post_id,
                "ngay_bat_dau_tuan": w_start,
                "ngay_ket_thuc_tuan": w_end,
                "nam": iso_y,
                "tuan_trong_nam": iso_w,
                "ma_tinh": pid,
                "ten_tinh": pname,
                "ma_vung": reg,
                "giai_doan_lua_ghi_nhan": stage_ref,
                "co_dao_on": flags["co_dao_on"],
                "co_bac_la": flags["co_bac_la"],
                "co_kho_van": flags["co_kho_van"],
                "co_lem_lep": flags["co_lem_lep"],
                "co_bung_phat_benh": has_4_target,
                "nhan_benh_chinh": matched_diseases[0] if matched_diseases else "Khong_benh",
                "tat_ca_benh_ghi_nhan": ";".join(matched_diseases) if matched_diseases else "Khong_benh",
                "du_bao_benh_tuan_toi_theo_vung": ";".join(fc_list),
                "sau_hai_di_kem": ";".join(matched_pests),
                "dien_tich_nhiem_ca_nuoc_ha": total_nat_ha_ref,
                "nguon_nhan": "vfa",
                "do_tin_cay_nhan": confidence,
                "phien_ban_regex": PHIEN_BAN_REGEX,
                "duong_dan_nguon": url,
                "trich_doan_bang_chung": " | ".join(evidence_snippets)[:380],
            })

    # Kiểm tra tự động T3: mọi bản tin tuần phải tìm thấy >= 1 khối SVGH
    print(f"    [KIỂM ĐỊNH T3] Tổng số bản tin VFA: {len(docs)} | Số bản tin không tìm thấy khối SVGH: {len(zero_block_bulletins)}")
    assert len(zero_block_bulletins) == 0, f"Phát hiện bản tin VFA đổi định dạng không khớp regex: {zero_block_bulletins[:3]}"

    # Cảnh báo tỉ lệ không bệnh theo tháng ở ĐBSCL (nếu tháng nào 100% không bệnh trên >= 18 dòng)
    monthly_stats = defaultdict(lambda: [0, 0])
    for r in structured_rows:
        if r["ma_vung"] == "DBSCL":
            ym = r["ngay_ket_thuc_tuan"][:7]
            monthly_stats[ym][0] += 1
            monthly_stats[ym][1] += int(r["co_bung_phat_benh"] == 0)
    high_zero_months = [ym for ym, (tot, z) in sorted(monthly_stats.items()) if tot >= 18 and (z / tot) > 0.85]
    if high_zero_months:
        print(f"    [CẢNH BÁO T3] Các tháng ĐBSCL có tỉ lệ 0-bệnh > 85%: {high_zero_months}")

    out_struct = BASE_DATA / "05_nhan_dich_hai_lua" / "bang_nhan_benh_da_boc_tach" / "nhan_benh_lua_theo_tuan_6_tinh.csv"
    write_csv(out_struct, list(structured_rows[0].keys()), structured_rows)
    return structured_rows


# ==============================================================================
# 2. THU THẬP BỔ SUNG NGUỒN NHÃN ĐBSH (CHI CỤC TỈNH, BÁO TỈNH, CỤC BVTV, BÁO NN)
# ==============================================================================
def crawl_northern_dbsh_supplements() -> list[dict]:
    print("\n=== [2/4] Thu thập bổ sung nguồn nhãn ĐBSH (Thái Bình/Hưng Yên, Nam Định/Ninh Bình, Hải Dương/Hải Phòng) ===")
    out_dir = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "05_bo_sung_mien_bac_dbsh"
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_json = out_dir / "toan_van_bo_sung_mien_bac_dbsh.json"

    existing_by_url: dict[str, dict] = {}
    if cache_json.exists():
        for item in json.loads(cache_json.read_text(encoding="utf-8")):
            existing_by_url[item["url"]] = item

    session = requests.Session()
    session.headers.update(HEADERS)
    candidate_links: dict[str, tuple[str, str, str]] = {}  # url -> (domain, nguon_nhan, link_title)

    # 2A. Chi cục TT&BVTV Hải Phòng mới (phụ trách cả Hải Dương sau 07/2025)
    hp_seeds = [
        "https://chicuctrongtrotvabaovethucvat.haiphong.gov.vn/ti%CC%80nh-hi%CC%80nh-sinh-vat-gay-hai",
        "https://chicuctrongtrotvabaovethucvat.haiphong.gov.vn/baovethucvat",
        "https://chicuctrongtrotvabaovethucvat.haiphong.gov.vn/tro%CC%80ng-tro%CC%A3t",
    ]
    for su in hp_seeds:
        try:
            r = session.get(su, timeout=12)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    href = a["href"].strip()
                    if len(txt) > 20 and any(k in txt.lower() for k in ["đạo ôn", "bạc lá", "khô vằn", "sinh vật gây hại", "sâu cuốn lá", "rầy", "lúa"]):
                        full_u = urljoin("https://chicuctrongtrotvabaovethucvat.haiphong.gov.vn", href)
                        candidate_links[full_u] = ("chicuctrongtrotvabaovethucvat.haiphong.gov.vn", "chi_cuc_tinh", txt)
        except Exception as e:
            print(f"  [WARN] HP Chi cuc {su}: {e}")

    # 2B. Sở NN&MT Hưng Yên mới & Cổng huyện Đông Hưng, Kiến Xương (khu vực Thái Bình)
    hy_seeds = [
        ("sonnmt.hungyen.gov.vn", "https://sonnmt.hungyen.gov.vn/chuyen-muc-du-bao-c262-1.html"),
        ("sonnmt.hungyen.gov.vn", "https://sonnmt.hungyen.gov.vn/chuyen-muc-du-bao-c262-2.html"),
        ("donghung.hungyen.gov.vn", "https://donghung.hungyen.gov.vn"),
        ("kienxuong.hungyen.gov.vn", "https://kienxuong.hungyen.gov.vn"),
    ]
    for dom, su in hy_seeds:
        try:
            r = session.get(su, timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    href = a["href"].strip()
                    if len(txt) > 20 and any(k in txt.lower() for k in ["sinh vật gây hại", "đạo ôn", "bạc lá", "khô vằn", "sâu bệnh", "lúa xuân", "lúa mùa"]):
                        candidate_links[urljoin(f"https://{dom}", href)] = (dom, "chi_cuc_tinh", txt)
        except Exception:
            pass

    # 2C. Sở NN&MT Ninh Bình mới & Cổng huyện Nam Trực, Hải Hậu, Giao Thủy, Nghĩa Hưng (khu vực Nam Định)
    nb_seeds = [
        ("sonnmt.ninhbinh.gov.vn", "https://sonnmt.ninhbinh.gov.vn/trong-trot-va-bvtv-75.html"),
        ("namtruc.ninhbinh.gov.vn", "https://namtruc.ninhbinh.gov.vn/tin-hoat-dong/huong-dan-cach-nhan-biet-va-phong-tru-benh-benh-dao-on-la-va-kho-van-hai-lua-xuan-2026-449378"),
        ("namtruc.ninhbinh.gov.vn", "https://namtruc.ninhbinh.gov.vn"),
        ("haihau.ninhbinh.gov.vn", "https://haihau.ninhbinh.gov.vn"),
        ("giaothuy.ninhbinh.gov.vn", "https://giaothuy.ninhbinh.gov.vn"),
        ("nghiahung.ninhbinh.gov.vn", "https://nghiahung.ninhbinh.gov.vn"),
    ]
    for dom, su in nb_seeds:
        if "huong-dan-cach-nhan-biet" in su:
            candidate_links[su] = (dom, "chi_cuc_tinh", "Hướng dẫn cách nhận biết và phòng trừ bệnh đạo ôn lá và khô vằn hại lúa xuân 2026")
            continue
        try:
            r = session.get(su, timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    href = a["href"].strip()
                    if len(txt) > 20 and any(k in txt.lower() for k in ["sinh vật gây hại", "đạo ôn", "bạc lá", "khô vằn", "sâu bệnh", "phòng trừ", "lúa xuân", "lúa mùa"]):
                        candidate_links[urljoin(f"https://{dom}", href)] = (dom, "chi_cuc_tinh", txt)
        except Exception:
            pass

    # 2D. Báo Hải Dương / Báo Hải Phòng mới sau sáp nhập (baohaiphong.vn - lưu trữ cả bài sâu bệnh lúa Hải Dương)
    bhd_queries = [
        "đạo ôn",
        "bạc lá",
        "khô vằn",
        "lem lép",
        "sâu bệnh",
        "lúa xuân",
        "lúa mùa",
    ]
    for q in bhd_queries:
        for pg in (1, 2):
            try:
                r = session.get(f"https://baohaiphong.vn/search?q={quote_plus(q)}&page={pg}", timeout=10)
                if r.status_code == 200:
                    soup = BeautifulSoup(r.text, "lxml")
                    for a in soup.find_all("a", href=True):
                        txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                        href = a["href"].strip()
                        if len(txt) > 25 and re.search(r"-\d+\.html$", href):
                            if any(k in txt.lower() for k in ["lúa", "đạo ôn", "bạc lá", "khô vằn", "lem lép", "sâu bệnh", "sinh vật gây hại"]):
                                full_u = urljoin("https://baohaiphong.vn", href)
                                candidate_links[full_u] = ("baohaiphong.vn", "bao_chi", txt)
            except Exception:
                pass

    # 2E. Truy vấn chuyên sâu cho 3 tỉnh ĐBSH trên Báo Nông nghiệp & Môi trường (nongnghiepmoitruong.vn)
    nn_north_queries = [
        "đạo ôn Thái Bình",
        "bạc lá Thái Bình",
        "khô vằn Thái Bình",
        "sâu bệnh lúa Thái Bình",
        "đạo ôn Nam Định",
        "bạc lá Nam Định",
        "khô vằn Nam Định",
        "sâu bệnh lúa Nam Định",
        "đạo ôn Hải Dương",
        "bạc lá Hải Dương",
        "khô vằn Hải Dương",
        "sâu bệnh lúa Hải Dương",
        "đạo ôn Đồng bằng sông Hồng",
        "bạc lá Đồng bằng sông Hồng",
        "khô vằn Đồng bằng sông Hồng",
        "lem lép hạt miền Bắc",
    ]
    for q in nn_north_queries:
        for pg in (1, 2):
            s_url = f"https://nongnghiepmoitruong.vn/?mod=archive&act=search&search={quote_plus(q)}&page={pg}"
            try:
                r = session.get(s_url, timeout=12)
                if r.status_code != 200:
                    continue
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    href = a["href"].strip()
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    if re.search(r"-d\d+\.html$", href) and len(txt) > 20 and "/video/" not in href:
                        if any(w in txt.lower() for w in ["lúa", "đạo ôn", "bạc lá", "khô vằn", "lem lép", "sâu bệnh", "sinh vật gây hại", "chiêm xuân", "lúa xuân", "lúa mùa"]):
                            candidate_links[href] = ("nongnghiepmoitruong.vn", "bao_chi", txt)
            except Exception:
                pass
            time.sleep(0.08)

    # 2F. Truy vấn chuyên sâu ĐBSH trên Khuyến nông Quốc gia (khuyennongvn.gov.vn)
    for q in ["đạo ôn Thái Bình", "đạo ôn Hải Dương", "bạc lá Nam Định", "khô vằn lúa mùa", "sâu bệnh lúa xuân miền Bắc"]:
        try:
            r = session.get(f"https://khuyennongvn.gov.vn/tim-kiem?q={quote_plus(q)}", timeout=10)
            if r.status_code == 200:
                soup = BeautifulSoup(r.text, "lxml")
                for a in soup.find_all("a", href=True):
                    href = a["href"].strip()
                    txt = unicodedata.normalize("NFC", a.get_text(" ", strip=True))
                    if href.endswith(".html") and len(txt) > 20 and any(w in txt.lower() for w in ["lúa", "đạo ôn", "bạc lá", "khô vằn", "sâu bệnh"]):
                        candidate_links[urljoin("https://khuyennongvn.gov.vn", href)] = ("khuyennongvn.gov.vn", "bao_chi", txt)
        except Exception:
            pass

    print(f"    -> Tìm thấy {len(candidate_links)} liên kết ứng viên phía Bắc (đã có trong cache: {len(existing_by_url)})")

    for url, (dom, src_type, link_title) in list(candidate_links.items())[:220]:
        if url in existing_by_url:
            continue
        try:
            ra = session.get(url, timeout=12)
            if ra.status_code != 200:
                continue
            sa = BeautifulSoup(ra.text, "lxml")
            title_tag = sa.find("h1")
            real_title = unicodedata.normalize("NFC", title_tag.get_text(" ", strip=True)) if title_tag else link_title
            if len(real_title) < 12:
                real_title = link_title

            pub_meta = (
                sa.find("meta", {"property": "article:published_time"})
                or sa.find("meta", {"name": "pubdate"})
                or sa.find("meta", {"itemprop": "datePublished"})
            )
            pub_date = pub_meta["content"][:10] if (pub_meta and pub_meta.get("content")) else ""

            content_node = (
                sa.select_one(".content-detail, .detail-content, .article-content, .main-content-body, .news-detail, .post-content, article")
                or sa
            )
            body = clean_html_text(str(content_node))
            if not pub_date or not re.match(r"^20\d{2}-\d{2}-\d{2}$", pub_date):
                pub_date = extract_date_from_text(real_title, body, url)

            existing_by_url[url] = {
                "ten_mien_nguon": dom,
                "nguon_nhan": src_type,
                "ngay_dang": pub_date,
                "tieu_de": real_title,
                "url": url,
                "trich_doan": re.sub(r"\s+", " ", body)[:600],
                "noi_dung_toan_van": body,
            }
            time.sleep(0.08)
        except Exception:
            pass

    all_north_docs = list(existing_by_url.values())
    if all_north_docs:
        cache_json.write_text(json.dumps(all_north_docs, ensure_ascii=False, indent=2), encoding="utf-8")
        cat_rows = [{k: v for k, v in d.items() if k != "noi_dung_toan_van"} for d in all_north_docs]
        write_csv(out_dir / "danh_muc_bo_sung_mien_bac_dbsh.csv", list(cat_rows[0].keys()), cat_rows)
    return all_north_docs


# ==============================================================================
# 3. HỢP NHẤT KHO VĂN BẢN CŨ + MỚI VÀ TRÍCH XUẤT SỰ KIỆN ĐA NHÃN 6 TỈNH
# ==============================================================================
def load_cached_secondary_sources() -> list[dict]:
    """Đọc lại toàn bộ văn bản PPD và Báo Nông nghiệp đã lưu trong kho gốc."""
    docs = []
    ppd_json = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "01_cuc_bvtv_ppd" / "toan_van_van_ban_cuc_bvtv.json"
    if ppd_json.exists():
        for r in json.loads(ppd_json.read_text(encoding="utf-8")):
            docs.append({
                "ten_mien_nguon": "ppd.gov.vn",
                "nguon_nhan": "cuc_ttbvtv",
                "ngay_dang": r.get("ngay_dang") or r.get("published_date") or "",
                "tieu_de": r.get("tieu_de") or r.get("title") or "",
                "url": r.get("duong_dan_nguon") or r.get("url") or "",
                "noi_dung_toan_van": r.get("noi_dung_toan_van") or r.get("full_text") or "",
            })

    nn_json = BASE_DATA / "05_nhan_dich_hai_lua" / "nguon_thu_thap_goc" / "04_bao_nong_nghiep" / "toan_van_97_bai_bao_benh_lua.json"
    if nn_json.exists():
        for r in json.loads(nn_json.read_text(encoding="utf-8")):
            docs.append({
                "ten_mien_nguon": "nongnghiepmoitruong.vn",
                "nguon_nhan": "bao_chi",
                "ngay_dang": r.get("ngay_dang") or r.get("published_date") or "",
                "tieu_de": r.get("tieu_de") or r.get("title") or "",
                "url": r.get("duong_dan_nguon") or r.get("url") or "",
                "noi_dung_toan_van": r.get("noi_dung_toan_van") or r.get("full_text") or "",
            })
    return docs


def infer_implicit_province_from_portal(dom: str, pub_date: str) -> tuple[str, str] | None:
    """
    Ánh xạ tên miền cổng thông tin chuyên biệt -> tỉnh gốc:
      - Cổng cấp huyện thuộc tỉnh nào -> ánh xạ thẳng về tỉnh gốc đó (bất kể trước hay sau 2025).
      - Báo Hải Dương (baohaiduong.vn) -> hai_duong (khi bài viết nói về sâu bệnh lúa trên địa bàn tỉnh).
      - Cổng Chi cục/Sở cấp tỉnh sau sáp nhập (từ 01/07/2025 trở đi):
          + chicuctrongtrotvabaovethucvat.haiphong.gov.vn -> hai_duong
          + sonnmt.hungyen.gov.vn -> thai_binh
          + sonnmt.ninhbinh.gov.vn -> nam_dinh
        (Trước 01/07/2025 KHÔNG tự động gán Hưng Yên/Ninh Bình/Hải Phòng cũ cho Thái Bình/Nam Định/Hải Dương
         trừ khi nội dung bài viết có nhắc trực tiếp tên tỉnh/huyện của Thái Bình/Nam Định/Hải Dương!)
    """
    DISTRICT_PORTALS = {
        "donghung.hungyen.gov.vn": ("thai_binh", "cổng_huyện_đông_hưng"),
        "kienxuong.hungyen.gov.vn": ("thai_binh", "cổng_huyện_kiến_xương"),
        "namtruc.ninhbinh.gov.vn": ("nam_dinh", "cổng_huyện_nam_trực"),
        "haihau.ninhbinh.gov.vn": ("nam_dinh", "cổng_huyện_hải_hậu"),
        "giaothuy.ninhbinh.gov.vn": ("nam_dinh", "cổng_huyện_giao_thủy"),
        "nghiahung.ninhbinh.gov.vn": ("nam_dinh", "cổng_huyện_nghĩa_hưng"),
    }
    if dom in DISTRICT_PORTALS:
        return DISTRICT_PORTALS[dom]

    if pub_date and pub_date >= NGAY_SAP_NHAP_HANH_CHINH:
        POST_2025_PROVINCIAL = {
            "chicuctrongtrotvabaovethucvat.haiphong.gov.vn": ("hai_duong", "chi_cục_hải_phòng_mới_sau_07_2025"),
            "sonnmt.hungyen.gov.vn": ("thai_binh", "sở_nnmt_hưng_yên_mới_sau_07_2025"),
            "sonnmt.ninhbinh.gov.vn": ("nam_dinh", "sở_nnmt_ninh_bình_mới_sau_07_2025"),
        }
        if dom in POST_2025_PROVINCIAL:
            return POST_2025_PROVINCIAL[dom]
    return None


def isolate_article_core_body(title: str, raw_body: str) -> str:
    """
    Tách phần nội dung chính của bài viết, cắt bỏ thanh menu đầu trang và danh sách
    'Tin khác' / 'Tin liên quan' cuối trang (tránh khớp nhầm tên bệnh từ tiêu đề bài khác ở sidebar).
    """
    b = unicodedata.normalize("NFC", raw_body or "")
    t_clean = unicodedata.normalize("NFC", title or "").strip()
    if len(t_clean) >= 20:
        anchor = t_clean[:35]
        pos = b.find(anchor)
        if pos != -1:
            b = b[pos:]
    for stop_marker in ("\nTin khác\n", "\nTin liên quan\n", "\nBài viết liên quan\n", "\nTin cùng chuyên mục\n", "\nBài liên quan\n"):
        s_pos = b.find(stop_marker)
        if s_pos != -1:
            b = b[:s_pos]
    return b


def is_valid_pest_or_disease_article(title: str, url: str) -> bool:
    """Loại bỏ trang danh mục, hội thảo hành chính, quảng cáo phân bón/giống không phải bản tin dịch hại."""
    t_low = title.strip().lower()
    u_low = url.strip().lower()
    if len(t_low) < 18:
        return False
    # Loại trang chuyên mục gốc
    if any(u_low.endswith(suf) for suf in ("/sinh-vat-gay-hai", "/tình-hình-sinh-vat-gay-hai", "/ti%cc%80nh-hi%cc%80nh-sinh-vat-gay-hai", "/baovethucvat", "/trong-trot-va-bvtv-75.html", "/thong-bao")):
        return False
    NON_OUTBREAK_TITLES = [
        "sở nông nghiệp và môi trường",
        "tình hình sinh vật gây hại",
        "hội thảo",
        "tọa đàm",
        "triển lãm",
        "kế hoạch chuyển đổi cơ cấu",
        "đánh giá hiệu quả mô hình",
        "sơ kết mô hình",
        "khẩn trương gieo cấy",
        "vô gạo toàn cầu",
        "giống lúa chất lượng cao",
        "canh tác hữu cơ bổ sung dinh dưỡng",
        "mời báo giá",
    ]
    if t_low in ("tình hình sinh vật gây hại",) or any(bad in t_low for bad in NON_OUTBREAK_TITLES if bad != "tình hình sinh vật gây hại"):
        return False
    return True


def extract_multi_source_events_multilabel(all_docs: list[dict], target_provinces: list) -> list[dict]:
    print("\n=== [3/4] Bóc tách Đa nhãn Bảng sự kiện & thông báo địa phương cho 6 tỉnh ===")
    dedup_docs = {}
    for d in all_docs:
        u = (d.get("url") or "").strip()
        if u and u not in dedup_docs:
            dedup_docs[u] = d

    prov_lookup = {pid: (pname, reg, kws) for pid, pname, reg, kws in target_provinces}
    events = []
    seen_event_keys = set()

    for doc in dedup_docs.values():
        title = unicodedata.normalize("NFC", doc.get("tieu_de") or "").strip()
        url = (doc.get("url") or "").strip()
        if not is_valid_pest_or_disease_article(title, url):
            continue

        raw_body = unicodedata.normalize("NFC", doc.get("noi_dung_toan_van") or "")
        core_body = isolate_article_core_body(title, raw_body)
        full_text = f"{title}\n{core_body}"
        full_low = full_text.lower()

        # Chỉ xét văn bản thực sự nói về cây lúa
        if not re.search(r"\blúa\b|chiêm xuân|đông xuân|hè thu|vụ mùa", full_low):
            continue

        pub_date = (doc.get("ngay_dang") or "").strip()
        if not pub_date or not re.match(r"^20\d{2}-\d{2}-\d{2}$", pub_date):
            pub_date = extract_date_from_text(title, raw_body, url)
        # Bỏ các bản ghi không xác định được ngày hoặc ngày lỗi > 2026-11-30 (ngoài chuỗi thời tiết ERA5)
        if not pub_date or pub_date > "2026-11-30":
            continue

        # Phát hiện bệnh lúa trong bài
        detected_diseases = []
        for d_code, _, pats in DISEASE_PATTERNS:
            if any(re.search(pat, full_low, re.I) for pat in pats):
                detected_diseases.append(d_code)

        flags = diseases_to_four_flags(detected_diseases)
        has_4_target = int(any(flags.values()))
        src_type = doc.get("nguon_nhan") or "bao_chi"
        dom = doc.get("ten_mien_nguon") or ""

        # Quy tắc Mục 5.3 & R2:
        # - Nguồn báo chí chỉ sinh bản ghi khi có >= 1 trong 4 bệnh mục tiêu.
        # - Nguồn định kỳ `chi_cuc_tinh` (thông báo SVGH / công văn phòng trừ SVGH trên lúa) được phép sinh
        #   bản ghi âm tính xác thực (4 cờ = 0, do_tin_cay_nhan = 'cao') nếu là thông báo SVGH trên lúa mà không có 4 bệnh.
        is_periodic_provincial_svgh = (
            src_type == "chi_cuc_tinh"
            and any(k in title.lower() for k in ["sinh vật gây hại", "phòng trừ sâu", "phòng chống", "sâu cuốn lá", "rầy"])
        )
        if has_4_target == 0 and not is_periodic_provincial_svgh:
            continue

        # Xác định giai đoạn lúa tham khảo (R6)
        stg = ""
        for code, pat in [
            ("Ma", r"\bgiai đoạn mạ\b|\blúa mạ\b|gieo mạ|hồi xanh"),
            ("De_nhanh", r"đẻ nhánh"),
            ("Lam_dong", r"làm đòng|đứng cái"),
            ("Tro", r"trỗ bông|đòng\s*[–\-]?\s*trỗ|lúa trổ|lúa trỗ|thấp tho trỗ"),
            ("Chin", r"ngậm sữa|chắc xanh|đỏ đuôi|lúa chín"),
        ]:
            if re.search(pat, full_low):
                stg = code
                break

        ha_m = re.search(r"([\d\.,]+)\s*ha\b", full_low)
        area_ha = parse_vn_number(ha_m.group(1)) if ha_m else ""

        matched_provs: dict[str, list[str]] = {}
        for pid, pname, reg, kw_list in target_provinces:
            m_kws = [kw for kw in kw_list if keyword_in_text(kw, full_low)]
            if m_kws:
                matched_provs[pid] = m_kws

        # Ánh xạ cổng thông tin cấp huyện hoặc Chi cục tỉnh sau 07/2025 nếu chưa khớp tên huyện cụ thể
        implicit = infer_implicit_province_from_portal(dom, pub_date)
        if implicit and implicit[0] not in matched_provs:
            matched_provs[implicit[0]] = [implicit[1]]

        # Riêng Báo Hải Dương / Hải Phòng mới (baohaiphong.vn sau 07/2025): chỉ gán hai_duong khi có địa danh Hải Dương hoặc sau 07/2025 toàn vùng
        if dom == "baohaiphong.vn" and "hai_duong" not in matched_provs and pub_date >= NGAY_SAP_NHAP_HANH_CHINH:
            if any(k in full_low for k in ["hải dương", "tây hải phòng", "toàn thành phố", "chi cục trồng trọt"]):
                matched_provs["hai_duong"] = ["baohaiphong_sau_sap_nhap"]

        for pid, m_kws in matched_provs.items():
            dedup_k = (doc["url"], pid)
            if dedup_k in seen_event_keys:
                continue
            seen_event_keys.add(dedup_k)
            pname, reg, _ = prov_lookup[pid]
            events.append({
                "ngay_dang": pub_date,
                "ma_tinh": pid,
                "ten_tinh": pname,
                "ma_vung": reg,
                "tu_khoa_dia_diem_khop": ";".join(m_kws[:4]),
                "co_dao_on": flags["co_dao_on"],
                "co_bac_la": flags["co_bac_la"],
                "co_kho_van": flags["co_kho_van"],
                "co_lem_lep": flags["co_lem_lep"],
                "co_bung_phat_benh": has_4_target,
                "nhan_benh_chinh": detected_diseases[0] if detected_diseases else "Khong_benh",
                "tat_ca_benh_nhac_den": ";".join(detected_diseases) if detected_diseases else "Khong_benh",
                "giai_doan_lua_phat_hien": stg,
                "dien_tich_nhac_den_ha": area_ha,
                "nguon_nhan": src_type,
                "do_tin_cay_nhan": "cao",
                "phien_ban_regex": PHIEN_BAN_REGEX,
                "ten_mien_nguon": dom,
                "tieu_de": title,
                "duong_dan_nguon": doc["url"],
            })

    events.sort(key=lambda x: (x["ngay_dang"], x["ma_tinh"]), reverse=True)
    out_p = BASE_DATA / "05_nhan_dich_hai_lua" / "bang_nhan_benh_da_boc_tach" / "su_kien_benh_lua_tu_bao_chi_6_tinh.csv"
    if events:
        write_csv(out_p, list(events[0].keys()), events)
    return events


def print_audit_summary(vfa_rows: list[dict], event_rows: list[dict]):
    print("\n=== [4/4] TỔNG KẾT THẨM ĐỊNH NHÃN ĐA NHÃN & BỔ SUNG ĐBSH ===")
    print("1. Từ 168 Bản tin tuần VFA (1.008 dòng):")
    for reg in ("DBSCL", "DBSH"):
        sub = [r for r in vfa_rows if r["ma_vung"] == reg]
        c_do = sum(r["co_dao_on"] for r in sub)
        c_bl = sum(r["co_bac_la"] for r in sub)
        c_kv = sum(r["co_kho_van"] for r in sub)
        c_ll = sum(r["co_lem_lep"] for r in sub)
        c_hi = sum(1 for r in sub if r["do_tin_cay_nhan"] == "cao")
        print(f"   - {reg}: tổng={len(sub)} | tin cậy cao={c_hi} | Đạo ôn={c_do}, Bạc lá={c_bl}, Khô vằn={c_kv}, Lem lép={c_ll}")

    print(f"2. Từ Bảng sự kiện & thông báo bổ sung đa nguồn ({len(event_rows)} bản ghi):")
    by_prov = Counter(r["ma_tinh"] for r in event_rows)
    by_src = Counter(r["nguon_nhan"] for r in event_rows)
    print("   - Phân bố theo tỉnh:", dict(by_prov))
    print("   - Phân bố theo nguồn:", dict(by_src))
    for pid in ("thai_binh", "nam_dinh", "hai_duong"):
        sub = [r for r in event_rows if r["ma_tinh"] == pid]
        print(
            f"   - Bổ sung {pid}: {len(sub)} bản ghi "
            f"(Đạo ôn={sum(r['co_dao_on'] for r in sub)}, Bạc lá={sum(r['co_bac_la'] for r in sub)}, "
            f"Khô vằn={sum(r['co_kho_van'] for r in sub)}, Lem lép={sum(r['co_lem_lep'] for r in sub)}, "
            f"Âm tính xác thực={sum(1 for r in sub if r['co_bung_phat_benh']==0)})"
        )


def main():
    target_provinces = load_province_keyword_map()
    vfa_rows = parse_vfa_archive_multilabel(target_provinces)
    cached_docs = load_cached_secondary_sources()
    north_docs = crawl_northern_dbsh_supplements()
    event_rows = extract_multi_source_events_multilabel(cached_docs + north_docs, target_provinces)
    print_audit_summary(vfa_rows, event_rows)


if __name__ == "__main__":
    main()
