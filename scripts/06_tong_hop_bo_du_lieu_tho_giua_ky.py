# -*- coding: utf-8 -*-
"""
Script 06 (Phiên bản Thẩm định Đa nhãn - Q1, Q2, Q4, R1, R2, R5, T1):
Tổng hợp Bộ dữ liệu Bảng Thống nhất Dạng Thô (Chưa làm sạch) cho Hệ thống Dự báo Sớm Bệnh hại Lúa
Lưu tại: data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv

Điểm nâng cấp theo DanhGia_ThamDinh.md:
  1. Tích hợp 4 cột nhãn nhị phân đa nhãn: `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep` (Q1).
  2. Tích hợp cột `giai_doan_chuan` (5 giai đoạn chuẩn từ `quy_tac_lich_mua_vu_52_tuan.csv`) và giữ
     `giai_doan_lua_ghi_nhan_tho` để kiểm định tỉ lệ khớp R6 ở Notebook P1 (Q2, R1, R6).
  3. Tích hợp `nguon_nhan`, `do_tin_cay_nhan` ('cao'/'thap') và `phien_ban_regex` từ bản tin VFA + nguồn bổ sung ĐBSH (Q3, R2, T3).
  4. Thay `nhan_benh_cung_ky_nam_truoc_tho` (gây rò rỉ `Vang_lun`/`Chua_ro`) bằng 4 cờ cùng kỳ năm trước
     tính trên cửa sổ 3 tuần `[W-1, W, W+1]` của năm `T-1`:
       `cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep`
     kèm cờ `cung_ky_khong_co_du_lieu` (1 nếu cửa sổ năm trước chưa có bản ghi nhãn, để trống "" ở file thô
     cho Notebook P1 điền khuyết = 0 theo đúng quy tắc R5).
  5. Dùng chung hàm `tinh_dac_trung_thoi_tiet_7_14_ngay` từ `src/tinh_dac_trung.py` để triệt tiêu Train-Serve Skew (T1).
"""
from __future__ import annotations

import csv
import datetime as dt
import statistics
import sys
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.tinh_dac_trung import tinh_dac_trung_thoi_tiet_7_14_ngay

DATA_DIR = PROJECT_ROOT / "data"
OUT_DIR = DATA_DIR / "08_bo_du_lieu_tong_hop_giua_ky"


def read_csv_dict(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv_dict(path: Path, fieldnames: list[str], rows: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] {len(rows):>5} dong x {len(fieldnames):>2} cot -> {path}")


def to_float(val: str):
    if val is None or str(val).strip() == "":
        return None
    try:
        return float(val)
    except ValueError:
        return None


def mean_or_empty(vals: list, ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(statistics.mean(clean), ndigits) if clean else ""


def sum_or_empty(vals: list, ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(sum(clean), ndigits) if clean else ""


def max_or_empty(vals: list, ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(max(clean), ndigits) if clean else ""


def get_prev_year_3week_keys(pid: str, yr: int, wk: int) -> list[tuple[str, int, int]]:
    """
    Trả về 3 khóa (ma_tinh, nam, tuan) tương ứng cửa sổ [W-1, W, W+1] của năm T-1
    (mọi tuần đều cách hiện tại 51-53 tuần về quá khứ, tuyệt đối không nhìn trước tương lai).
    """
    keys = []
    for dw in (-1, 0, 1):
        pw = wk + dw
        py = yr - 1
        if pw < 1:
            pw = 52
            py = yr - 2
        elif pw > 52:
            pw = 1
            py = yr
        keys.append((pid, py, pw))
    return keys


def build_unified_early_warning_raw():
    print("=== Đang tổng hợp Bộ dữ liệu Bảng Thống nhất Dạng Thô (Đa nhãn + Bổ sung ĐBSH) ===")

    provs = {r["ma_tinh"]: r for r in read_csv_dict(DATA_DIR / "01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv")}

    cal_map = {
        (r["ma_vung"], int(r["tuan_trong_nam"])): r
        for r in read_csv_dict(DATA_DIR / "03_lich_mua_vu/quy_tac_lich_mua_vu_52_tuan.csv")
    }

    cult_rows = read_csv_dict(DATA_DIR / "07_giong_lua_va_canh_tac/danh_muc_22_giong_lua_chu_luc_vn.csv")
    reg_cult_stats = {}
    for reg in ("DBSCL", "DBSH"):
        sub = [c for c in cult_rows if c["vung_trong_chinh"] in (reg, "Ca_hai_vung")]
        reg_cult_stats[reg] = {
            "so_giong_lua_chu_luc_vung": len(sub),
            "nhom_giong_dai_dien_vung": ";".join(c["ma_giong_lua"] for c in sub[:5]),
            "cap_nhiem_dao_on_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_dao_on_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_dao_on_max_giong_vung": max(int(c["cap_nhiem_dao_on_irri_1_9"]) for c in sub),
            "cap_nhiem_bac_la_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_bac_la_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_bac_la_max_giong_vung": max(int(c["cap_nhiem_bac_la_irri_1_9"]) for c in sub),
            "cap_nhiem_kho_van_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_kho_van_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_lem_lep_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_lem_lep_hat_irri_1_9"]) for c in sub), 2),
        }

    om_daily = defaultdict(dict)
    nasa_daily = defaultdict(dict)
    nasa_weekly_buckets = defaultdict(list)
    om_weekly = {}
    yoy_lag = {}

    for pid in provs:
        for r in read_csv_dict(DATA_DIR / f"02_thoi_tiet_moi_truong/nguon_open_meteo/theo_tinh/{pid}_thoi_tiet_ngay_2019_2026.csv"):
            om_daily[pid][r["ngay"]] = r
        for r in read_csv_dict(DATA_DIR / f"02_thoi_tiet_moi_truong/nguon_nasa_power/theo_tinh/{pid}_ve_tinh_nasa_ngay_2019_2026.csv"):
            nasa_daily[pid][r["ngay"]] = r
            d_obj = dt.date.fromisoformat(r["ngay"])
            iy, iw, _ = d_obj.isocalendar()
            if iw == 53:
                iw = 52
            nasa_weekly_buckets[(pid, iy, iw)].append(r)
        for r in read_csv_dict(DATA_DIR / f"04_du_lieu_cung_ky_nam_truoc/tong_hop_tuan_theo_tinh/{pid}_thoi_tiet_tuan_2019_2026.csv"):
            om_weekly[(pid, int(r["nam"]), int(r["tuan_trong_nam"]))] = r
        for r in read_csv_dict(DATA_DIR / f"04_du_lieu_cung_ky_nam_truoc/so_sanh_cung_ky_theo_tinh/{pid}_cung_ky_nam_truoc_2020_2026.csv"):
            yoy_lag[(pid, int(r["nam"]), int(r["tuan_trong_nam"]))] = r

    vfa_rows = read_csv_dict(DATA_DIR / "05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/nhan_benh_lua_theo_tuan_6_tinh.csv")
    news_rows = read_csv_dict(DATA_DIR / "05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/su_kien_benh_lua_tu_bao_chi_6_tinh.csv")

    skeleton = []
    for idx, r in enumerate(vfa_rows, start=1):
        skeleton.append({
            "ma_dong_tong_hop": f"TH_{idx:04d}",
            "loai_nguon_ban_ghi": "ban_tin_dinh_ky_tuan_vfa",
            "ma_tham_chieu_goc": r["ma_ban_tin"],
            "ngay_bat_dau_tuan": r["ngay_bat_dau_tuan"],
            "ngay_ket_thuc_tuan": r["ngay_ket_thuc_tuan"],
            "nam": r["nam"],
            "tuan_trong_nam": r["tuan_trong_nam"],
            "ma_tinh": r["ma_tinh"],
            "tu_khoa_dia_diem_bao_chi": "",
            "giai_doan_lua_ghi_nhan_tho": r["giai_doan_lua_ghi_nhan"],
            "co_dao_on": int(r["co_dao_on"]),
            "co_bac_la": int(r["co_bac_la"]),
            "co_kho_van": int(r["co_kho_van"]),
            "co_lem_lep": int(r["co_lem_lep"]),
            "co_bung_phat_benh_tho": r["co_bung_phat_benh"],
            "nhan_benh_chinh_tho": r["nhan_benh_chinh"],
            "tat_ca_benh_ghi_nhan_tho": r["tat_ca_benh_ghi_nhan"],
            "du_bao_benh_tuan_toi_vung_tho": r["du_bao_benh_tuan_toi_theo_vung"],
            "sau_hai_di_kem_tho": r["sau_hai_di_kem"],
            "dien_tich_nhiem_ghi_nhan_ha_tho": r["dien_tich_nhiem_ca_nuoc_ha"],
            "nguon_nhan": r["nguon_nhan"],
            "do_tin_cay_nhan": r["do_tin_cay_nhan"],
            "phien_ban_regex": r["phien_ban_regex"],
            "ten_mien_nguon": "vietfood.org.vn",
            "tieu_de_hoac_trich_doan_nguon": r["trich_doan_bang_chung"],
            "duong_dan_nguon": r["duong_dan_nguon"],
        })

    for offset, nr in enumerate(news_rows, start=len(vfa_rows) + 1):
        pdate = (nr.get("ngay_dang") or "").strip()
        w_start, w_end, yr_val, wk_val = "", "", "", ""
        if pdate:
            try:
                d_obj = dt.date.fromisoformat(pdate)
                iy, iw, idow = d_obj.isocalendar()
                if iw == 53:
                    iw = 52
                monday = d_obj - dt.timedelta(days=idow - 1)
                sunday = monday + dt.timedelta(days=6)
                w_start = monday.isoformat()
                w_end = sunday.isoformat()
                yr_val = str(iy)
                wk_val = str(iw)
            except ValueError:
                pass

        skeleton.append({
            "ma_dong_tong_hop": f"TH_{offset:04d}",
            "loai_nguon_ban_ghi": "su_kien_chi_cuc_cuc_bvtv_bao_chi",
            "ma_tham_chieu_goc": "",
            "ngay_bat_dau_tuan": w_start,
            "ngay_ket_thuc_tuan": w_end,
            "nam": yr_val,
            "tuan_trong_nam": wk_val,
            "ma_tinh": nr["ma_tinh"],
            "tu_khoa_dia_diem_bao_chi": nr["tu_khoa_dia_diem_khop"],
            "giai_doan_lua_ghi_nhan_tho": nr["giai_doan_lua_phat_hien"],
            "co_dao_on": int(nr["co_dao_on"]),
            "co_bac_la": int(nr["co_bac_la"]),
            "co_kho_van": int(nr["co_kho_van"]),
            "co_lem_lep": int(nr["co_lem_lep"]),
            "co_bung_phat_benh_tho": nr["co_bung_phat_benh"],
            "nhan_benh_chinh_tho": nr["nhan_benh_chinh"],
            "tat_ca_benh_ghi_nhan_tho": nr["tat_ca_benh_nhac_den"],
            "du_bao_benh_tuan_toi_vung_tho": "",
            "sau_hai_di_kem_tho": "",
            "dien_tich_nhiem_ghi_nhan_ha_tho": nr["dien_tich_nhac_den_ha"],
            "nguon_nhan": nr["nguon_nhan"],
            "do_tin_cay_nhan": nr["do_tin_cay_nhan"],
            "phien_ban_regex": nr["phien_ban_regex"],
            "ten_mien_nguon": nr["ten_mien_nguon"],
            "tieu_de_hoac_trich_doan_nguon": nr["tieu_de"],
            "duong_dan_nguon": nr["duong_dan_nguon"],
        })

    # Xây dựng bảng tra cứu lịch sử bệnh đa nhãn (hợp OR tất cả các nguồn theo (ma_tinh, nam, tuan)) để tính YoY Lag [W-1, W, W+1]
    hist_multilabel: dict[tuple[str, int, int], dict[str, int]] = {}
    for s_row in skeleton:
        if s_row["nam"] != "" and s_row["tuan_trong_nam"] != "":
            k = (s_row["ma_tinh"], int(s_row["nam"]), int(s_row["tuan_trong_nam"]))
            if k not in hist_multilabel:
                hist_multilabel[k] = {"co_dao_on": 0, "co_bac_la": 0, "co_kho_van": 0, "co_lem_lep": 0}
            for col in ("co_dao_on", "co_bac_la", "co_kho_van", "co_lem_lep"):
                hist_multilabel[k][col] = int(hist_multilabel[k][col] or s_row[col])

    unified_rows = []
    for base_r in skeleton:
        pid = base_r["ma_tinh"]
        p_info = provs[pid]
        reg = p_info["ma_vung"]

        yr_int = int(base_r["nam"]) if base_r["nam"] != "" else None
        wk_int = int(base_r["tuan_trong_nam"]) if base_r["tuan_trong_nam"] != "" else None

        cal = cal_map.get((reg, wk_int), {}) if wk_int is not None else {}
        om_wk = om_weekly.get((pid, yr_int, wk_int), {}) if (yr_int and wk_int) else {}
        yoy = yoy_lag.get((pid, yr_int, wk_int), {}) if (yr_int and wk_int) else {}
        nasa_wk_list = nasa_weekly_buckets.get((pid, yr_int, wk_int), []) if (yr_int and wk_int) else []

        # Tính 4 cờ bệnh cùng kỳ năm trước trên cửa sổ [W-1, W, W+1] (Q4 & R5)
        yoy_do, yoy_bl, yoy_kv, yoy_ll = "", "", "", ""
        yoy_missing = 1
        if yr_int is not None and wk_int is not None:
            cand_keys = get_prev_year_3week_keys(pid, yr_int, wk_int)
            found_prev = [hist_multilabel[ck] for ck in cand_keys if ck in hist_multilabel]
            if found_prev:
                yoy_missing = 0
                yoy_do = int(any(x["co_dao_on"] for x in found_prev))
                yoy_bl = int(any(x["co_bac_la"] for x in found_prev))
                yoy_kv = int(any(x["co_kho_van"] for x in found_prev))
                yoy_ll = int(any(x["co_lem_lep"] for x in found_prev))

        # Tính đặc trưng thời tiết 7 ngày & 14 ngày từ module dùng chung src/tinh_dac_trung.py (T1)
        om_feats = tinh_dac_trung_thoi_tiet_7_14_ngay(om_daily[pid], base_r["ngay_bat_dau_tuan"], empty_value="")

        nasa_14d_list = []
        if base_r["ngay_bat_dau_tuan"]:
            t0 = dt.date.fromisoformat(base_r["ngay_bat_dau_tuan"])
            for back in range(1, 15):
                d_iso = (t0 - dt.timedelta(days=back)).isoformat()
                if d_iso in nasa_daily[pid]:
                    nasa_14d_list.append(nasa_daily[pid][d_iso])

        c_stats = reg_cult_stats[reg]

        row_out = {
            # 1. Định danh & Thời gian (7 cột)
            "ma_dong_tong_hop": base_r["ma_dong_tong_hop"],
            "loai_nguon_ban_ghi": base_r["loai_nguon_ban_ghi"],
            "ma_tham_chieu_goc": base_r["ma_tham_chieu_goc"],
            "nam": base_r["nam"],
            "tuan_trong_nam": base_r["tuan_trong_nam"],
            "ngay_bat_dau_tuan": base_r["ngay_bat_dau_tuan"],
            "ngay_ket_thuc_tuan": base_r["ngay_ket_thuc_tuan"],

            # 2. Vị trí Địa lý & Hành chính (9 cột)
            "ma_tinh": pid,
            "ten_tinh": p_info["ten_tinh"],
            "ma_vung": reg,
            "huyen_trong_lua_dai_dien": p_info["huyen_trong_lua_dai_dien"],
            "vi_do": p_info["vi_do"],
            "kinh_do": p_info["kinh_do"],
            "tinh_hanh_chinh_sau_2025": p_info["tinh_hanh_chinh_sau_2025"],
            "so_vu_lua_moi_nam": p_info["so_vu_lua_moi_nam"],
            "tu_khoa_dia_diem_bao_chi": base_r["tu_khoa_dia_diem_bao_chi"],

            # 3. Lịch Mùa vụ & 5 Giai đoạn Sinh trưởng chuẩn (7 cột)
            "thang_uoc_tinh": cal.get("thang_uoc_tinh", ""),
            "mua_vu_chinh": cal.get("mua_vu_chinh", ""),
            "mua_vu_goi_dau": cal.get("mua_vu_goi_dau", ""),
            "la_giai_doan_chuyen_vu": cal.get("la_giai_doan_chuyen_vu", ""),
            "giai_doan_mua_vu_tham_chieu": cal.get("giai_doan_sinh_truong_pho_bien", ""),
            "giai_doan_chuan": cal.get("giai_doan_chuan", ""),
            "giai_doan_lua_ghi_nhan_tho": base_r["giai_doan_lua_ghi_nhan_tho"],

            # 4A & 4B. Open-Meteo Cửa sổ 7 ngày (6 cột) & 14 ngày (15 cột) TRƯỚC tuần báo cáo
            **om_feats,

            # 4C. Open-Meteo Trong Tuần báo cáo hiện tại (8 cột - giữ thô để chứng minh loại bỏ rò rỉ tương lai ở P1)
            "om_tuan_nhiet_do_tb_c": om_wk.get("nhiet_do_tb_c", ""),
            "om_tuan_bien_do_nhiet_tb_c": om_wk.get("bien_do_nhiet_tb_c", ""),
            "om_tuan_do_am_tb_phan_tram": om_wk.get("do_am_tb_phan_tram", ""),
            "om_tuan_tong_gio_uot_la_ban_dem": om_wk.get("tong_gio_uot_la_ban_dem", ""),
            "om_tuan_tong_luong_mua_mm": om_wk.get("tong_luong_mua_mm", ""),
            "om_tuan_toc_do_gio_dinh_kmh": om_wk.get("toc_do_gio_dinh_tuan_kmh", ""),
            "om_tuan_tong_so_gio_nang": om_wk.get("tong_so_gio_nang", ""),
            "om_tuan_do_am_dat_tb_m3m3": om_wk.get("do_am_dat_tb_m3m3", ""),

            # 4D. NASA POWER Vệ tinh đối chứng độc lập (9 cột)
            "nasa_14ngay_nhiet_do_tb_c": mean_or_empty([to_float(x["nhiet_do_tb_c"]) for x in nasa_14d_list]),
            "nasa_14ngay_do_am_tb_phan_tram": mean_or_empty([to_float(x["do_am_tuong_doi_phan_tram"]) for x in nasa_14d_list]),
            "nasa_14ngay_tong_mua_hieu_chinh_mm": sum_or_empty([to_float(x["luong_mua_hieu_chinh_mm"]) for x in nasa_14d_list]),
            "nasa_14ngay_toc_do_gio_dinh_ms": max_or_empty([to_float(x["toc_do_gio_toi_da_ms"]) for x in nasa_14d_list]),
            "nasa_14ngay_buc_xa_tb_mjm2": mean_or_empty([to_float(x["buc_xa_mat_troi_mjm2"]) for x in nasa_14d_list]),
            "nasa_14ngay_do_am_tang_dat_mat_tb": mean_or_empty([to_float(x["do_am_tang_dat_mat_ty_le"]) for x in nasa_14d_list], 3),
            "nasa_tuan_nhiet_do_tb_c": mean_or_empty([to_float(x["nhiet_do_tb_c"]) for x in nasa_wk_list]),
            "nasa_tuan_do_am_tb_phan_tram": mean_or_empty([to_float(x["do_am_tuong_doi_phan_tram"]) for x in nasa_wk_list]),
            "nasa_tuan_tong_mua_hieu_chinh_mm": sum_or_empty([to_float(x["luong_mua_hieu_chinh_mm"]) for x in nasa_wk_list]),

            # 5. Dữ liệu Cùng kỳ Năm trước - YoY Lag cửa sổ [W-1, W, W+1] (13 cột - Q4 & R5)
            "nhiet_do_cung_ky_nam_truoc_c": yoy.get("nhiet_do_cung_ky_nam_truoc_c", ""),
            "chenh_lech_nhiet_do_cung_ky_c": yoy.get("chenh_lech_nhiet_do_cung_ky_c", ""),
            "do_am_cung_ky_nam_truoc_phan_tram": yoy.get("do_am_cung_ky_nam_truoc_phan_tram", ""),
            "chenh_lech_do_am_cung_ky_phan_tram": yoy.get("chenh_lech_do_am_cung_ky_phan_tram", ""),
            "luong_mua_cung_ky_nam_truoc_mm": yoy.get("luong_mua_cung_ky_nam_truoc_mm", ""),
            "chenh_lech_luong_mua_cung_ky_mm": yoy.get("chenh_lech_luong_mua_cung_ky_mm", ""),
            "gio_uot_la_dem_cung_ky_nam_truoc": yoy.get("gio_uot_la_dem_cung_ky_nam_truoc", ""),
            "do_am_dat_cung_ky_nam_truoc": yoy.get("do_am_dat_cung_ky_nam_truoc", ""),
            "cung_ky_co_dao_on": yoy_do,
            "cung_ky_co_bac_la": yoy_bl,
            "cung_ky_co_kho_van": yoy_kv,
            "cung_ky_co_lem_lep": yoy_ll,
            "cung_ky_khong_co_du_lieu": yoy_missing,

            # 6. Đặc trưng Mẫn cảm Bộ Giống lúa Chủ lực Vùng (8 cột - giữ thô để chứng minh loại bỏ hằng số vùng L5 ở P1)
            "so_giong_lua_chu_luc_vung": c_stats["so_giong_lua_chu_luc_vung"],
            "nhom_giong_dai_dien_vung": c_stats["nhom_giong_dai_dien_vung"],
            "cap_nhiem_dao_on_tb_giong_vung": c_stats["cap_nhiem_dao_on_tb_giong_vung"],
            "cap_nhiem_dao_on_max_giong_vung": c_stats["cap_nhiem_dao_on_max_giong_vung"],
            "cap_nhiem_bac_la_tb_giong_vung": c_stats["cap_nhiem_bac_la_tb_giong_vung"],
            "cap_nhiem_bac_la_max_giong_vung": c_stats["cap_nhiem_bac_la_max_giong_vung"],
            "cap_nhiem_kho_van_tb_giong_vung": c_stats["cap_nhiem_kho_van_tb_giong_vung"],
            "cap_nhiem_lem_lep_tb_giong_vung": c_stats["cap_nhiem_lem_lep_tb_giong_vung"],

            # 7. Nhãn Bệnh hại Đa nhãn & Siêu dữ liệu Truy vết Nguồn (16 cột - Q1, Q3, R2, T3)
            "co_dao_on": base_r["co_dao_on"],
            "co_bac_la": base_r["co_bac_la"],
            "co_kho_van": base_r["co_kho_van"],
            "co_lem_lep": base_r["co_lem_lep"],
            "nguon_nhan": base_r["nguon_nhan"],
            "do_tin_cay_nhan": base_r["do_tin_cay_nhan"],
            "phien_ban_regex": base_r["phien_ban_regex"],
            "co_bung_phat_benh_tho": base_r["co_bung_phat_benh_tho"],
            "nhan_benh_chinh_tho": base_r["nhan_benh_chinh_tho"],
            "tat_ca_benh_ghi_nhan_tho": base_r["tat_ca_benh_ghi_nhan_tho"],
            "du_bao_benh_tuan_toi_vung_tho": base_r["du_bao_benh_tuan_toi_vung_tho"],
            "sau_hai_di_kem_tho": base_r["sau_hai_di_kem_tho"],
            "dien_tich_nhiem_ghi_nhan_ha_tho": base_r["dien_tich_nhiem_ghi_nhan_ha_tho"],
            "ten_mien_nguon": base_r["ten_mien_nguon"],
            "tieu_de_hoac_trich_doan_nguon": base_r["tieu_de_hoac_trich_doan_nguon"],
            "duong_dan_nguon": base_r["duong_dan_nguon"],
        }
        unified_rows.append(row_out)

    out_f = OUT_DIR / "bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv"
    write_csv_dict(out_f, list(unified_rows[0].keys()), unified_rows)


if __name__ == "__main__":
    build_unified_early_warning_raw()
