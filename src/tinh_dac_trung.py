# -*- coding: utf-8 -*-
"""
Module dùng chung: src/tinh_dac_trung.py
Mục đích (giải quyết rủi ro T1 & L9 trong DanhGia_ThamDinh.md):
  Đảm bảo công thức tính đặc trưng ở giai đoạn Huấn luyện (scripts/06, Notebook P1/P2)
  và giai đoạn Triển khai thực tế (Streamlit App / API) dùng chung 100% một nguồn logic:
    1. Tính số giờ ẩm cao 24h và số giờ ướt lá ban đêm (20h-08h, RH >= 90%) từ chuỗi độ ẩm theo giờ.
    2. Tổng hợp 21 đặc trưng khí tượng cửa sổ trượt 7 ngày (kích hoạt cấp tính) & 14 ngày (ủ bệnh) trước ngày dự báo.
    3. Mã hóa chu kỳ thời gian tuần (1-52) và tháng (1-12) bằng biến lượng giác sin/cos (L9).
    4. Tra cứu lịch mùa vụ chuẩn 5 giai đoạn {'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'} hoặc nội suy từ DAS.
    5. Chuẩn hóa tên giai đoạn tự do trong văn bản bản tin về 5 giai đoạn chuẩn (chỉ dùng để đo tỉ lệ khớp R6).
"""
from __future__ import annotations

import csv
import datetime as dt
import math
import re
import statistics
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

NAM_GIAI_DOAN_CHUAN = ("Ma", "De_nhanh", "Lam_dong", "Tro", "Chin")
BON_NHAN_BENH = ("co_dao_on", "co_bac_la", "co_kho_van", "co_lem_lep")


def _to_float(val) -> float | None:
    if val is None or str(val).strip() == "":
        return None
    try:
        v = float(val)
        return None if math.isnan(v) else v
    except (ValueError, TypeError):
        return None


def _mean_or_none(vals: list[float | None], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(statistics.mean(clean), ndigits) if clean else None


def _sum_or_none(vals: list[float | None], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    if not clean:
        return None
    res = round(sum(clean), ndigits)
    return int(res) if ndigits == 0 else res


def _max_or_none(vals: list[float | None], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(max(clean), ndigits) if clean else None


# ==============================================================================
# 1. TÍNH SỐ GIỜ ƯỚT LÁ BAN ĐÊM TỪ CHUỖI ĐỘ ẨM THEO GIỜ (OPEN-METEO HOURLY)
# ==============================================================================
def tinh_gio_uot_la_tu_chuoi_gio(
    hourly_times: Iterable[str],
    hourly_rh: Iterable[float | None],
    nguong_do_am: float = 90.0,
) -> tuple[dict[str, int], dict[str, int]]:
    """
    Tính số giờ độ ẩm tương đối >= `nguong_do_am` (mặc định 90%):
      - rh90_24h[YYYY-MM-DD]: Tổng số giờ ẩm cao trong ngày (00h-23h).
      - rh90_night[YYYY-MM-DD]: Số giờ ướt lá ban đêm & sáng sớm (hour >= 20 hoặc hour <= 8).
    Công thức khớp 100% với scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py.
    """
    rh90_24h: dict[str, int] = defaultdict(int)
    rh90_night: dict[str, int] = defaultdict(int)
    for t_str, rh in zip(hourly_times, hourly_rh):
        if rh is None:
            continue
        date_part = str(t_str)[:10]
        hour_part = int(str(t_str)[11:13])
        if float(rh) >= nguong_do_am:
            rh90_24h[date_part] += 1
            if hour_part >= 20 or hour_part <= 8:
                rh90_night[date_part] += 1
    return dict(rh90_24h), dict(rh90_night)


# ==============================================================================
# 2. TỔNG HỢP 21 ĐẶC TRƯNG KHÍ TƯỢNG CỬA SỔ 7 NGÀY & 14 NGÀY TRƯỚC NGÀY DỰ BÁO
# ==============================================================================
def tinh_dac_trung_thoi_tiet_7_14_ngay(
    daily_by_date: dict[str, dict],
    ngay_bat_dau_tuan_iso: str,
    empty_value="",
) -> dict:
    """
    Tổng hợp 6 biến cửa sổ 7 ngày [t0-7 .. t0-1] và 15 biến cửa sổ 14 ngày [t0-14 .. t0-1]
    từ bảng thời tiết ngày Open-Meteo của một tỉnh.
    """
    om_7d_list = []
    om_14d_list = []
    if ngay_bat_dau_tuan_iso:
        t0 = dt.date.fromisoformat(str(ngay_bat_dau_tuan_iso)[:10])
        for back in range(1, 15):
            d_iso = (t0 - dt.timedelta(days=back)).isoformat()
            if d_iso in daily_by_date:
                rec = daily_by_date[d_iso]
                om_14d_list.append(rec)
                if back <= 7:
                    om_7d_list.append(rec)

    def fmt(val):
        return empty_value if val is None else val

    rain_days_14 = (
        sum(1 for x in om_14d_list if (_to_float(x.get("tong_luong_mua_mm")) or 0.0) >= 1.0)
        if om_14d_list
        else None
    )

    return {
        # Cửa sổ 7 ngày (6 cột)
        "om_7ngay_nhiet_do_tb_c": fmt(_mean_or_none([_to_float(x.get("nhiet_do_tb_c")) for x in om_7d_list])),
        "om_7ngay_bien_do_nhiet_tb_c": fmt(_mean_or_none([_to_float(x.get("bien_do_nhiet_ngay_dem_c")) for x in om_7d_list])),
        "om_7ngay_do_am_tb_phan_tram": fmt(_mean_or_none([_to_float(x.get("do_am_tb_phan_tram")) for x in om_7d_list])),
        "om_7ngay_tong_gio_uot_la_ban_dem": fmt(_sum_or_none([_to_float(x.get("so_gio_uot_la_ban_dem_20h_08h")) for x in om_7d_list], 0)),
        "om_7ngay_tong_luong_mua_mm": fmt(_sum_or_none([_to_float(x.get("tong_luong_mua_mm")) for x in om_7d_list])),
        "om_7ngay_toc_do_gio_dinh_kmh": fmt(_max_or_none([_to_float(x.get("toc_do_gio_toi_da_kmh")) for x in om_7d_list])),
        # Cửa sổ 14 ngày (15 cột)
        "om_14ngay_nhiet_do_tb_c": fmt(_mean_or_none([_to_float(x.get("nhiet_do_tb_c")) for x in om_14d_list])),
        "om_14ngay_nhiet_do_cao_nhat_tb_c": fmt(_mean_or_none([_to_float(x.get("nhiet_do_cao_nhat_c")) for x in om_14d_list])),
        "om_14ngay_nhiet_do_thap_nhat_tb_c": fmt(_mean_or_none([_to_float(x.get("nhiet_do_thap_nhat_c")) for x in om_14d_list])),
        "om_14ngay_bien_do_nhiet_tb_c": fmt(_mean_or_none([_to_float(x.get("bien_do_nhiet_ngay_dem_c")) for x in om_14d_list])),
        "om_14ngay_do_am_tb_phan_tram": fmt(_mean_or_none([_to_float(x.get("do_am_tb_phan_tram")) for x in om_14d_list])),
        "om_14ngay_diem_suong_tb_c": fmt(_mean_or_none([_to_float(x.get("diem_suong_tb_c")) for x in om_14d_list])),
        "om_14ngay_tong_gio_am_cao_24h": fmt(_sum_or_none([_to_float(x.get("so_gio_am_cao_24h")) for x in om_14d_list], 0)),
        "om_14ngay_tong_gio_uot_la_ban_dem": fmt(_sum_or_none([_to_float(x.get("so_gio_uot_la_ban_dem_20h_08h")) for x in om_14d_list], 0)),
        "om_14ngay_tong_luong_mua_mm": fmt(_sum_or_none([_to_float(x.get("tong_luong_mua_mm")) for x in om_14d_list])),
        "om_14ngay_so_ngay_co_mua": fmt(rain_days_14),
        "om_14ngay_toc_do_gio_dinh_kmh": fmt(_max_or_none([_to_float(x.get("toc_do_gio_toi_da_kmh")) for x in om_14d_list])),
        "om_14ngay_buc_xa_tb_mjm2": fmt(_mean_or_none([_to_float(x.get("buc_xa_mat_troi_mjm2")) for x in om_14d_list])),
        "om_14ngay_tong_gio_nang": fmt(_sum_or_none([_to_float(x.get("so_gio_nang")) for x in om_14d_list])),
        "om_14ngay_nhiet_do_dat_tb_c": fmt(_mean_or_none([_to_float(x.get("nhiet_do_dat_0_7cm_c")) for x in om_14d_list])),
        "om_14ngay_do_am_dat_tb_m3m3": fmt(_mean_or_none([_to_float(x.get("do_am_dat_0_7cm_m3m3")) for x in om_14d_list], 4)),
    }


# ==============================================================================
# 3. MÃ HÓA CHU KỲ THỜI GIAN SIN / COS (GIẢI QUYẾT L9)
# ==============================================================================
def ma_hoa_chu_ky_thoi_gian(tuan_trong_nam: int | float, thang_uoc_tinh: int | float) -> dict[str, float]:
    """
    Biến đổi tuần trong năm (chu kỳ 52) và tháng (chu kỳ 12) sang tọa độ vòng tròn đơn vị (sin, cos)
    để tuần 52 nối liền liên tục với tuần 1.
    """
    w = min(52.0, max(1.0, float(tuan_trong_nam)))
    m = min(12.0, max(1.0, float(thang_uoc_tinh)))
    rad_w = 2.0 * math.pi * w / 52.0
    rad_m = 2.0 * math.pi * m / 12.0
    return {
        "tuan_sin": round(math.sin(rad_w), 6),
        "tuan_cos": round(math.cos(rad_w), 6),
        "thang_sin": round(math.sin(rad_m), 6),
        "thang_cos": round(math.cos(rad_m), 6),
    }


# ==============================================================================
# 4. TRA CỨU LỊCH MÙA VỤ 5 GIAI ĐOẠN CHUẨN & NỘI SUY TỪ NGÀY GIEO SẠ (DAS)
# ==============================================================================
def tai_bang_lich_mua_vu(data_dir: Path = DATA_DIR) -> dict[tuple[str, int], dict]:
    path = data_dir / "03_lich_mua_vu" / "quy_tac_lich_mua_vu_52_tuan.csv"
    with path.open("r", encoding="utf-8-sig") as f:
        return {(r["ma_vung"], int(r["tuan_trong_nam"])): r for r in csv.DictReader(f)}


def noi_suy_giai_doan_tu_das(
    so_ngay_sau_sa_das: int,
    nhom_thoi_gian_sinh_truong: str = "NGAN_NGAY_DBSCL_90_98",
    data_dir: Path = DATA_DIR,
) -> str:
    """
    Trả về đúng 1 trong 5 giai đoạn chuẩn {'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}
    từ Số ngày sau gieo sạ/cấy (DAS) và nhóm giống lúa để App không bị lệch phân phối so với mô hình.
    """
    path = data_dir / "07_giong_lua_va_canh_tac" / "bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv"
    with path.open("r", encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["nhom_thoi_gian_sinh_truong"] == nhom_thoi_gian_sinh_truong]
    if not rows:
        raise ValueError(f"Không tìm thấy nhóm thời gian sinh trưởng: {nhom_thoi_gian_sinh_truong}")
    das = max(1, int(so_ngay_sau_sa_das))
    for r in rows:
        lo = int(r["tu_ngay_sau_sa_das"])
        hi = int(r["den_ngay_sau_sa_das"])
        if lo <= das <= hi:
            stg = r["ma_giai_doan"].strip()
            return "Tro" if stg == "Tro_bong" else stg
    # Nếu vượt cận trên của chu kỳ giống -> giai đoạn Chín
    return "Chin"


# ==============================================================================
# 5. CHUẨN HÓA VĂN BẢN GIAI ĐOẠN BẢN TIN (CHỈ DÙNG ĐỂ ĐO TỈ LỆ KHỚP R6)
# ==============================================================================
def chuan_hoa_giai_doan_van_ban_tham_khao(raw_text: str) -> list[str]:
    """
    Chuyển chuỗi giai đoạn tự do trích từ bản tin (ví dụ: 'mạ', 'đẻ nhánh - làm đòng',
    'đòng - trỗ', 'chắc xanh - chín') về tập các giai đoạn chuẩn tương ứng trong 5 giai đoạn
    {'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'} phục vụ kiểm định tỉ lệ khớp R6.
    KHÔNG dùng cột này làm đầu vào mô hình ML.
    """
    if not raw_text or not str(raw_text).strip():
        return []
    s = unicodedata.normalize("NFC", str(raw_text)).strip().lower()
    matched = []
    if re.search(r"\bmạ\b|\bma\b|gieo|mũi chông|hồi xanh", s):
        matched.append("Ma")
    if re.search(r"đẻ nhánh|de_nhanh", s):
        matched.append("De_nhanh")
    if re.search(r"làm đòng|phân hóa đòng|đứng cái|\bđòng\b|lam_dong", s):
        matched.append("Lam_dong")
    if re.search(r"trỗ|trổ|phơi màu|tro_chin|\btro\b", s):
        matched.append("Tro")
    if re.search(r"ngậm sữa|chắc xanh|đỏ đuôi|chín|thu hoạch|tro_chin|\bchin\b", s):
        matched.append("Chin")
    return matched
