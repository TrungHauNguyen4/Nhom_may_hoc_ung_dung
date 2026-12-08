# -*- coding: utf-8 -*-
"""
Script 08: Tổng hợp Bộ dữ liệu Thống nhất Dạng Thô (Chưa làm sạch) phục vụ Báo cáo Giữa kỳ
lưu tại thư mục riêng data/10_bo_du_lieu_tong_hop_giua_ky/ (giữ nguyên 9 thư mục nguồn 01..09):

  1. bang_1_tong_hop_khi_tuong_nong_hoc_dich_hai_tho.csv (1.046 dòng):
     - Gộp 1.008 dòng bản tin tuần VFA + 38 dòng sự kiện báo chí/PPD.
     - Nối (LEFT JOIN) toàn bộ các nguồn đang có: Vị trí địa lý (01) + Open-Meteo ngày trượt 14 ngày
       & tuần (02, 04) + NASA POWER ngày trượt 14 ngày & tuần (02) + Lịch mùa vụ 52 tuần (03)
       + Chỉ số cùng kỳ năm trước YoY & nhãn bệnh năm trước (04, 05) + Chỉ số mẫn cảm giống lúa vùng (07).
     - GIỮ NGUYÊN DẠNG THÔ (KHÔNG LÀM SẠCH): Không xóa dòng trùng, không lọc bỏ tuần Nghi_dong,
       không điền giá trị khuyết (NaN/rỗng), không xóa cột đa cộng tuyến giữa Open-Meteo & NASA,
       không gộp nhãn bệnh và không mã hóa (encode/scale) để nhóm thực hiện bằng code ở bước Làm sạch.

  2. bang_2_tong_hop_metadata_va_thong_so_anh_tang_2_tho.csv (560 dòng):
     - Ghép danh mục 560 ảnh thực địa (08) + bảng ánh xạ bệnh 2 tầng (09) + đọc trực tiếp file ảnh gốc
       trích xuất thông số kích thước, dung lượng, kênh màu RGB/HSV thô (thang 0-255 chưa chuẩn hóa),
       độ tương phản xám và tỷ lệ điểm ảnh vùng lá xanh / vùng vết bệnh vàng nâu thô.
"""
import csv
import datetime as dt
import statistics
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image

DATA_DIR = Path(r"d:\Nhóm_máy_học_ứng_dụng\data")
OUT_DIR = DATA_DIR / "10_bo_du_lieu_tong_hop_giua_ky"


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


def mean_or_empty(vals: list[float], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(statistics.mean(clean), ndigits) if clean else ""


def sum_or_empty(vals: list[float], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(sum(clean), ndigits) if clean else ""


def max_or_empty(vals: list[float], ndigits: int = 2):
    clean = [v for v in vals if v is not None]
    return round(max(clean), ndigits) if clean else ""


def to_float(val: str):
    if val is None or str(val).strip() == "":
        return None
    try:
        return float(val)
    except ValueError:
        return None


# ==============================================================================
# PHẦN 1: TỔNG HỢP BẢNG 1 (1.046 DÒNG THÔ TẦNG 1)
# ==============================================================================
def build_table_1_raw():
    print("=== [1/2] Dang tong hop Bang 1 (1.046 dong tho Tang 1) ===")

    # 1. Đọc thông tin địa lý 6 tỉnh (01)
    provs = {r["ma_tinh"]: r for r in read_csv_dict(DATA_DIR / "01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv")}

    # 2. Đọc lịch mùa vụ 52 tuần (03) -> khóa (ma_vung, int(tuan_trong_nam))
    cal_map = {}
    for r in read_csv_dict(DATA_DIR / "03_lich_mua_vu/quy_tac_lich_mua_vu_52_tuan.csv"):
        cal_map[(r["ma_vung"], int(r["tuan_trong_nam"]))] = r

    # 3. Đọc thông tin 22 giống lúa (07) -> tính thống kê mức mẫn cảm giống chủ lực theo vùng (DBSCL / DBSH)
    cult_rows = read_csv_dict(DATA_DIR / "07_giong_lua_va_canh_tac/danh_muc_22_giong_lua_chu_luc_vn.csv")
    reg_cult_stats = {}
    for reg in ("DBSCL", "DBSH"):
        sub = [c for c in cult_rows if c["vung_trong_chinh"] in (reg, "Ca_hai_vung")]
        reg_cult_stats[reg] = {
            "so_giong_chu_luc_vung": len(sub),
            "nhom_giong_dai_dien_vung": ";".join(c["ma_giong_lua"] for c in sub[:5]),
            "cap_nhiem_dao_on_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_dao_on_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_dao_on_max_giong_vung": max(int(c["cap_nhiem_dao_on_irri_1_9"]) for c in sub),
            "cap_nhiem_bac_la_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_bac_la_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_bac_la_max_giong_vung": max(int(c["cap_nhiem_bac_la_irri_1_9"]) for c in sub),
            "cap_nhiem_kho_van_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_kho_van_irri_1_9"]) for c in sub), 2),
            "cap_nhiem_lem_lep_tb_giong_vung": round(statistics.mean(float(c["cap_nhiem_lem_lep_hat_irri_1_9"]) for c in sub), 2),
        }

    # 4. Đọc chuỗi ngày Open-Meteo & NASA POWER (02) + chuỗi tuần & YoY Lag (04)
    om_daily = defaultdict(dict)    # om_daily[ma_tinh][YYYY-MM-DD] = row
    nasa_daily = defaultdict(dict)  # nasa_daily[ma_tinh][YYYY-MM-DD] = row
    nasa_weekly_buckets = defaultdict(list)  # [(ma_tinh, iso_y, iso_w)] -> list of rows
    om_weekly = {}                  # (ma_tinh, y, w) -> row
    yoy_lag = {}                    # (ma_tinh, y, w) -> row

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

    # 5. Đọc nhãn tuần VFA (1.008 dòng) & sự kiện báo chí (38 dòng)
    vfa_rows = read_csv_dict(DATA_DIR / "05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/nhan_benh_lua_theo_tuan_6_tinh.csv")
    news_rows = read_csv_dict(DATA_DIR / "05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/su_kien_benh_lua_tu_bao_chi_6_tinh.csv")

    # Lập bảng tra cứu nhãn bệnh năm trước từ VFA: (ma_tinh, nam, tuan) -> nhan_benh_chinh
    hist_disease_lookup = {}
    for r in vfa_rows:
        key = (r["ma_tinh"], int(r["nam"]), int(r["tuan_trong_nam"]))
        # Nếu có nhiều bản tin trùng tuần trong năm, ưu tiên giữ bản ghi có bệnh
        if key not in hist_disease_lookup or hist_disease_lookup[key] == "Khong_benh":
            hist_disease_lookup[key] = r["nhan_benh_chinh"]

    # Chuẩn bị danh sách 1.046 bản ghi khung (1.008 VFA + 38 Báo chí/PPD)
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
            "co_bung_phat_benh_tho": r["co_bung_phat_benh"],
            "nhan_benh_chinh_tho": r["nhan_benh_chinh"],
            "tat_ca_benh_ghi_nhan_tho": r["tat_ca_benh_ghi_nhan"],
            "du_bao_benh_tuan_toi_vung_tho": r["du_bao_benh_tuan_toi_theo_vung"],
            "sau_hai_di_kem_tho": r["sau_hai_di_kem"],
            "dien_tich_nhiem_ghi_nhan_ha_tho": r["dien_tich_nhiem_ca_nuoc_ha"],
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
            "loai_nguon_ban_ghi": "su_kien_bao_chi_va_cuc_bvtv",
            "ma_tham_chieu_goc": "",
            "ngay_bat_dau_tuan": w_start,
            "ngay_ket_thuc_tuan": w_end,
            "nam": yr_val,
            "tuan_trong_nam": wk_val,
            "ma_tinh": nr["ma_tinh"],
            "tu_khoa_dia_diem_bao_chi": nr["tu_khoa_dia_diem_khop"],
            "giai_doan_lua_ghi_nhan_tho": nr["giai_doan_lua_phat_hien"],
            "co_bung_phat_benh_tho": "1",
            "nhan_benh_chinh_tho": nr["nhan_benh_chinh"],
            "tat_ca_benh_ghi_nhan_tho": nr["tat_ca_benh_nhac_den"],
            "du_bao_benh_tuan_toi_vung_tho": "",
            "sau_hai_di_kem_tho": "",
            "dien_tich_nhiem_ghi_nhan_ha_tho": nr["dien_tich_nhac_den_ha"],
            "ten_mien_nguon": nr["ten_mien_nguon"],
            "tieu_de_hoac_trich_doan_nguon": nr["tieu_de"],
            "duong_dan_nguon": nr["duong_dan_nguon"],
        })

    # 6. Ghép nối (LEFT JOIN) toàn bộ các nguồn cho từng dòng trong 1.046 dòng
    unified_rows = []
    for base_r in skeleton:
        pid = base_r["ma_tinh"]
        p_info = provs[pid]
        reg = p_info["ma_vung"]

        yr_int = int(base_r["nam"]) if base_r["nam"] != "" else None
        wk_int = int(base_r["tuan_trong_nam"]) if base_r["tuan_trong_nam"] != "" else None

        # Lịch mùa vụ (03)
        cal = cal_map.get((reg, wk_int), {}) if wk_int is not None else {}

        # Open-Meteo tuần (04) & YoY Lag (04)
        om_wk = om_weekly.get((pid, yr_int, wk_int), {}) if (yr_int and wk_int) else {}
        yoy = yoy_lag.get((pid, yr_int, wk_int), {}) if (yr_int and wk_int) else {}

        # Nhãn bệnh cùng kỳ năm trước (nếu có bản tin ở năm T-1, tuần W)
        prev_yr_lbl = hist_disease_lookup.get((pid, yr_int - 1, wk_int), "") if (yr_int and wk_int) else ""

        # NASA POWER tuần hiện tại
        nasa_wk_list = nasa_weekly_buckets.get((pid, yr_int, wk_int), []) if (yr_int and wk_int) else []

        # Cửa sổ 14 ngày trước ngay_bat_dau_tuan ([t0 - 14d .. t0 - 1d]) từ cả Open-Meteo & NASA POWER
        om_14d_list = []
        nasa_14d_list = []
        if base_r["ngay_bat_dau_tuan"]:
            t0 = dt.date.fromisoformat(base_r["ngay_bat_dau_tuan"])
            for back in range(1, 15):
                d_iso = (t0 - dt.timedelta(days=back)).isoformat()
                if d_iso in om_daily[pid]:
                    om_14d_list.append(om_daily[pid][d_iso])
                if d_iso in nasa_daily[pid]:
                    nasa_14d_list.append(nasa_daily[pid][d_iso])

        c_stats = reg_cult_stats[reg]

        row_out = {
            # --- Khóa định danh & Thời gian ---
            "ma_dong_tong_hop": base_r["ma_dong_tong_hop"],
            "loai_nguon_ban_ghi": base_r["loai_nguon_ban_ghi"],
            "ma_tham_chieu_goc": base_r["ma_tham_chieu_goc"],
            "nam": base_r["nam"],
            "tuan_trong_nam": base_r["tuan_trong_nam"],
            "ngay_bat_dau_tuan": base_r["ngay_bat_dau_tuan"],
            "ngay_ket_thuc_tuan": base_r["ngay_ket_thuc_tuan"],

            # --- Nhóm 1: Vị trí địa lý & Hành chính ---
            "ma_tinh": pid,
            "ten_tinh": p_info["ten_tinh"],
            "ma_vung": reg,
            "huyen_trong_lua_dai_dien": p_info["huyen_trong_lua_dai_dien"],
            "vi_do": p_info["vi_do"],
            "kinh_do": p_info["kinh_do"],
            "tinh_hanh_chinh_sau_2025": p_info["tinh_hanh_chinh_sau_2025"],
            "so_vu_lua_moi_nam": p_info["so_vu_lua_moi_nam"],
            "tu_khoa_dia_diem_bao_chi": base_r["tu_khoa_dia_diem_bao_chi"],

            # --- Nhóm 3: Lịch mùa vụ & Giai đoạn sinh trưởng ---
            "thang_uoc_tinh": cal.get("thang_uoc_tinh", ""),
            "mua_vu_chinh": cal.get("mua_vu_chinh", ""),
            "mua_vu_goi_dau": cal.get("mua_vu_goi_dau", ""),
            "la_giai_doan_chuyen_vu": cal.get("la_giai_doan_chuyen_vu", ""),
            "giai_doan_mua_vu_tham_chieu": cal.get("giai_doan_sinh_truong_pho_bien", ""),
            "giai_doan_lua_ghi_nhan_tho": base_r["giai_doan_lua_ghi_nhan_tho"],

            # --- Nhóm 2A: Open-Meteo Cửa sổ 14 ngày TRƯỚC tuần báo cáo ---
            "om_14ngay_nhiet_do_tb_c": mean_or_empty([to_float(x["nhiet_do_tb_c"]) for x in om_14d_list]),
            "om_14ngay_nhiet_do_cao_nhat_tb_c": mean_or_empty([to_float(x["nhiet_do_cao_nhat_c"]) for x in om_14d_list]),
            "om_14ngay_nhiet_do_thap_nhat_tb_c": mean_or_empty([to_float(x["nhiet_do_thap_nhat_c"]) for x in om_14d_list]),
            "om_14ngay_bien_do_nhiet_tb_c": mean_or_empty([to_float(x["bien_do_nhiet_ngay_dem_c"]) for x in om_14d_list]),
            "om_14ngay_do_am_tb_phan_tram": mean_or_empty([to_float(x["do_am_tb_phan_tram"]) for x in om_14d_list]),
            "om_14ngay_diem_suong_tb_c": mean_or_empty([to_float(x["diem_suong_tb_c"]) for x in om_14d_list]),
            "om_14ngay_tong_gio_am_cao_24h": sum_or_empty([to_float(x["so_gio_am_cao_24h"]) for x in om_14d_list], 0),
            "om_14ngay_tong_gio_uot_la_ban_dem": sum_or_empty([to_float(x["so_gio_uot_la_ban_dem_20h_08h"]) for x in om_14d_list], 0),
            "om_14ngay_tong_luong_mua_mm": sum_or_empty([to_float(x["tong_luong_mua_mm"]) for x in om_14d_list]),
            "om_14ngay_so_ngay_co_mua": sum(1 for x in om_14d_list if (to_float(x["tong_luong_mua_mm"]) or 0) >= 1.0) if om_14d_list else "",
            "om_14ngay_toc_do_gio_dinh_kmh": max_or_empty([to_float(x["toc_do_gio_toi_da_kmh"]) for x in om_14d_list]),
            "om_14ngay_buc_xa_tb_mjm2": mean_or_empty([to_float(x["buc_xa_mat_troi_mjm2"]) for x in om_14d_list]),
            "om_14ngay_tong_gio_nang": sum_or_empty([to_float(x["so_gio_nang"]) for x in om_14d_list]),
            "om_14ngay_nhiet_do_dat_tb_c": mean_or_empty([to_float(x["nhiet_do_dat_0_7cm_c"]) for x in om_14d_list]),
            "om_14ngay_do_am_dat_tb_m3m3": mean_or_empty([to_float(x["do_am_dat_0_7cm_m3m3"]) for x in om_14d_list], 4),

            # --- Nhóm 2B: Open-Meteo Trong Tuần báo cáo hiện tại ---
            "om_tuan_nhiet_do_tb_c": om_wk.get("nhiet_do_tb_c", ""),
            "om_tuan_bien_do_nhiet_tb_c": om_wk.get("bien_do_nhiet_tb_c", ""),
            "om_tuan_do_am_tb_phan_tram": om_wk.get("do_am_tb_phan_tram", ""),
            "om_tuan_tong_gio_uot_la_ban_dem": om_wk.get("tong_gio_uot_la_ban_dem", ""),
            "om_tuan_tong_luong_mua_mm": om_wk.get("tong_luong_mua_mm", ""),
            "om_tuan_toc_do_gio_dinh_kmh": om_wk.get("toc_do_gio_dinh_tuan_kmh", ""),
            "om_tuan_tong_so_gio_nang": om_wk.get("tong_so_gio_nang", ""),
            "om_tuan_do_am_dat_tb_m3m3": om_wk.get("do_am_dat_tb_m3m3", ""),

            # --- Nhóm 2C: NASA POWER Vệ tinh (Cửa sổ 14 ngày trước & Tuần hiện tại - giữ nguyên để đối chiếu/lọc đa cộng tuyến) ---
            "nasa_14ngay_nhiet_do_tb_c": mean_or_empty([to_float(x["nhiet_do_tb_c"]) for x in nasa_14d_list]),
            "nasa_14ngay_do_am_tb_phan_tram": mean_or_empty([to_float(x["do_am_tuong_doi_phan_tram"]) for x in nasa_14d_list]),
            "nasa_14ngay_tong_mua_hieu_chinh_mm": sum_or_empty([to_float(x["luong_mua_hieu_chinh_mm"]) for x in nasa_14d_list]),
            "nasa_14ngay_toc_do_gio_dinh_ms": max_or_empty([to_float(x["toc_do_gio_toi_da_ms"]) for x in nasa_14d_list]),
            "nasa_14ngay_buc_xa_tb_mjm2": mean_or_empty([to_float(x["buc_xa_mat_troi_mjm2"]) for x in nasa_14d_list]),
            "nasa_14ngay_do_am_tang_dat_mat_tb": mean_or_empty([to_float(x["do_am_tang_dat_mat_ty_le"]) for x in nasa_14d_list], 3),
            "nasa_tuan_nhiet_do_tb_c": mean_or_empty([to_float(x["nhiet_do_tb_c"]) for x in nasa_wk_list]),
            "nasa_tuan_do_am_tb_phan_tram": mean_or_empty([to_float(x["do_am_tuong_doi_phan_tram"]) for x in nasa_wk_list]),
            "nasa_tuan_tong_mua_hieu_chinh_mm": sum_or_empty([to_float(x["luong_mua_hieu_chinh_mm"]) for x in nasa_wk_list]),

            # --- Nhóm 4: Dữ liệu Cùng kỳ Năm trước (YoY Lag) ---
            "nhiet_do_cung_ky_nam_truoc_c": yoy.get("nhiet_do_cung_ky_nam_truoc_c", ""),
            "chenh_lech_nhiet_do_cung_ky_c": yoy.get("chenh_lech_nhiet_do_cung_ky_c", ""),
            "do_am_cung_ky_nam_truoc_phan_tram": yoy.get("do_am_cung_ky_nam_truoc_phan_tram", ""),
            "chenh_lech_do_am_cung_ky_phan_tram": yoy.get("chenh_lech_do_am_cung_ky_phan_tram", ""),
            "luong_mua_cung_ky_nam_truoc_mm": yoy.get("luong_mua_cung_ky_nam_truoc_mm", ""),
            "chenh_lech_luong_mua_cung_ky_mm": yoy.get("chenh_lech_luong_mua_cung_ky_mm", ""),
            "gio_uot_la_dem_cung_ky_nam_truoc": yoy.get("gio_uot_la_dem_cung_ky_nam_truoc", ""),
            "do_am_dat_cung_ky_nam_truoc": yoy.get("do_am_dat_cung_ky_nam_truoc", ""),
            "nhan_benh_cung_ky_nam_truoc_tho": prev_yr_lbl,

            # --- Nhóm 7: Đặc trưng Giống lúa chủ lực của vùng ---
            "so_giong_lua_chu_luc_vung": c_stats["so_giong_chu_luc_vung"],
            "nhom_giong_dai_dien_vung": c_stats["nhom_giong_dai_dien_vung"],
            "cap_nhiem_dao_on_tb_giong_vung": c_stats["cap_nhiem_dao_on_tb_giong_vung"],
            "cap_nhiem_dao_on_max_giong_vung": c_stats["cap_nhiem_dao_on_max_giong_vung"],
            "cap_nhiem_bac_la_tb_giong_vung": c_stats["cap_nhiem_bac_la_tb_giong_vung"],
            "cap_nhiem_bac_la_max_giong_vung": c_stats["cap_nhiem_bac_la_max_giong_vung"],
            "cap_nhiem_kho_van_tb_giong_vung": c_stats["cap_nhiem_kho_van_tb_giong_vung"],
            "cap_nhiem_lem_lep_tb_giong_vung": c_stats["cap_nhiem_lem_lep_tb_giong_vung"],

            # --- Nhóm 5: Các cột Nhãn & Thông tin Báo cáo Gốc (Chưa lọc cột rò rỉ / chưa gộp lớp) ---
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

    out_f1 = OUT_DIR / "bang_1_tong_hop_khi_tuong_nong_hoc_dich_hai_tho.csv"
    write_csv_dict(out_f1, list(unified_rows[0].keys()), unified_rows)


# ==============================================================================
# PHẦN 2: TỔNG HỢP BẢNG 2 (560 DÒNG METADATA + THÔNG SỐ MÀU/KÍCH THƯỚC ẢNH THÔ)
# ==============================================================================
def build_table_2_raw():
    print("=== [2/2] Dang trich xuat thong so tho 560 anh Tang 2 ===")
    img_base = DATA_DIR / "08_anh_benh_lua_tang_2"
    img_catalog = read_csv_dict(img_base / "danh_muc_anh_benh_lua_tang_2.csv")
    stage_map = {
        r["ma_thu_muc_anh_tang_2"]: r
        for r in read_csv_dict(DATA_DIR / "09_ket_hop_da_tang/bang_anh_xa_nhan_tang_1_va_tang_2.csv")
    }

    rows_out = []
    for item in img_catalog:
        img_path = img_base / item["duong_dan_tuong_doi"]
        folder = item["thu_muc_lop_anh"]
        s_map = stage_map.get(folder, {})

        with Image.open(img_path) as im:
            orig_mode = im.mode
            w_px, h_px = im.size
            rgb_im = im.convert("RGB")
            arr_rgb = np.asarray(rgb_im, dtype=np.float32)  # Thang thô 0..255 (chưa chia 255, chưa chuẩn hóa)
            arr_hsv = np.asarray(rgb_im.convert("HSV"), dtype=np.float32)
            arr_gray = np.asarray(rgb_im.convert("L"), dtype=np.float32)

        r_ch = arr_rgb[:, :, 0]
        g_ch = arr_rgb[:, :, 1]
        b_ch = arr_rgb[:, :, 2]
        total_px = w_px * h_px

        # Tỷ lệ điểm ảnh lá xanh thô vs điểm ảnh vàng/nâu nghi vết bệnh (trên không gian RGB thô chưa lọc nền)
        green_mask = (g_ch > r_ch * 1.05) & (g_ch > b_ch * 1.15) & (g_ch > 45)
        lesion_brown_yellow_mask = (r_ch > g_ch * 0.95) & (r_ch > b_ch * 1.25) & (r_ch > 60) & (~green_mask)
        overexposed_px = int(np.sum(arr_gray >= 250))
        dark_shadow_px = int(np.sum(arr_gray <= 15))

        rows_out.append({
            "ma_anh": item["ma_anh"],
            "duong_dan_anh_tuong_doi": f"08_anh_benh_lua_tang_2/{item['duong_dan_tuong_doi']}",
            "thu_muc_lop_anh_tho": folder,
            "nhan_goc_dataset_tho": item["nhan_goc_dataset"],
            "ma_lop_he_thong_chung": item["ma_lop_he_thong_chung"],
            "ma_nhan_tang_1_lien_ket": s_map.get("ma_nhan_tang_1_bang", ""),
            "ten_benh_tieng_viet": s_map.get("ten_benh_tieng_viet", ""),
            "lop_anh_de_nham_lan": s_map.get("lop_anh_de_nham_lan", ""),
            "tap_chia_goi_y_ban_dau": item["tap_chia_goi_y"],
            "nguon_goc_anh": item["nguon_goc_anh"],

            # Thông số vật lý thô của tệp ảnh (kích thước khác nhau chưa resize!)
            "che_do_mau_goc": orig_mode,
            "chieu_rong_goc_px": w_px,
            "chieu_cao_goc_px": h_px,
            "tong_so_diem_anh_px": total_px,
            "ty_le_khung_hinh_rong_cao": round(w_px / h_px, 4) if h_px else "",
            "dung_luong_tep_byte": item["dung_luong_byte"],

            # Thông số kênh màu RGB & HSV thô thang 0-255 (chưa StandardScaler / MinMaxScaler)
            "kenh_do_r_tb_0_255": round(float(np.mean(r_ch)), 2),
            "kenh_xanh_la_g_tb_0_255": round(float(np.mean(g_ch)), 2),
            "kenh_xanh_duong_b_tb_0_255": round(float(np.mean(b_ch)), 2),
            "kenh_do_r_do_lech_chuan": round(float(np.std(r_ch)), 2),
            "kenh_xanh_la_g_do_lech_chuan": round(float(np.std(g_ch)), 2),
            "kenh_xanh_duong_b_do_lech_chuan": round(float(np.std(b_ch)), 2),
            "sac_do_h_tb_0_255": round(float(np.mean(arr_hsv[:, :, 0])), 2),
            "do_bao_hoa_s_tb_0_255": round(float(np.mean(arr_hsv[:, :, 1])), 2),
            "cuong_do_sang_v_tb_0_255": round(float(np.mean(arr_hsv[:, :, 2])), 2),

            # Đặc trưng độ sáng, độ tương phản & tỷ lệ màu vết bệnh thô (chưa khử nhiễu nền)
            "do_sang_xam_tb_0_255": round(float(np.mean(arr_gray)), 2),
            "do_tuong_phan_xam_rms": round(float(np.std(arr_gray)), 2),
            "ty_le_diem_anh_xanh_la_tho": round(float(np.mean(green_mask)), 4),
            "ty_le_diem_anh_vang_nau_nghi_benh_tho": round(float(np.mean(lesion_brown_yellow_mask)), 4),
            "so_diem_anh_choi_sang_tren_250": overexposed_px,
            "so_diem_anh_toi_den_duoi_15": dark_shadow_px,
        })

    out_f2 = OUT_DIR / "bang_2_tong_hop_metadata_va_thong_so_anh_tang_2_tho.csv"
    write_csv_dict(out_f2, list(rows_out[0].keys()), rows_out)


if __name__ == "__main__":
    build_table_1_raw()
    build_table_2_raw()
