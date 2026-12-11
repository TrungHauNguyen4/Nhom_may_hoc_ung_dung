# -*- coding: utf-8 -*-
"""
Script 01: Khởi tạo dữ liệu Nhóm 1 (Tọa độ vùng lúa & Ánh xạ hành chính),
Bảng ngưỡng bệnh học tham chiếu (Nhóm 2 Reference) và Nhóm 3 (Lịch mùa vụ & 5 Giai đoạn sinh trưởng chuẩn).
Cập nhật theo DanhGia_ThamDinh.md (Q2, R1a, R1b, R1c, Mục 5.1):
  - Chuẩn hóa trực tiếp cột `giai_doan_chuan` trên `quy_tac_lich_mua_vu_52_tuan.csv` về đúng 5 giai đoạn:
    {'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'} (riêng tuần không trồng lúa ĐBSH giữ 'Nghi_dong' để lọc).
  - Khoảng liên tiếp theo (ma_vung, mua_vu_chinh) có số tuần lẻ -> tuần chính giữa gán vào nửa đầu ((L + 1) // 2).
"""
import csv
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_DIR = PROJECT_ROOT / "data"

VALID_5_STAGES = {"Ma", "De_nhanh", "Lam_dong", "Tro", "Chin"}


def write_csv(path: Path, fieldnames: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] Wrote {len(rows):>3} rows -> {path}")


def build_geospatial():
    provinces = [
        {
            "ma_tinh": "kien_giang",
            "ten_tinh": "Kiên Giang",
            "ma_vung": "DBSCL",
            "huyen_trong_lua_dai_dien": "Tân Hiệp - Giồng Riềng - Hòn Đất",
            "vi_do": 10.0500,
            "kinh_do": 105.2800,
            "vi_do_luoi_era5": 10.017574,
            "kinh_do_luoi_era5": 105.288960,
            "tinh_hanh_chinh_sau_2025": "Tỉnh An Giang (mới)",
            "dac_diem_sinh_thai": "Tây sông Hậu / Tứ giác Long Xuyên, đất phèn nhẹ - phù sa, ven vùng xâm nhập mặn",
            "so_vu_lua_moi_nam": 3,
        },
        {
            "ma_tinh": "an_giang",
            "ten_tinh": "An Giang",
            "ma_vung": "DBSCL",
            "huyen_trong_lua_dai_dien": "Thoại Sơn - Châu Thành - Châu Phú",
            "vi_do": 10.3800,
            "kinh_do": 105.2800,
            "vi_do_luoi_era5": 10.369068,
            "kinh_do_luoi_era5": 105.277050,
            "tinh_hanh_chinh_sau_2025": "Tỉnh An Giang (mới)",
            "dac_diem_sinh_thai": "Đầu nguồn sông Cửu Long, phù sa ngọt dồi dào, thâm canh 3 vụ lúa",
            "so_vu_lua_moi_nam": 3,
        },
        {
            "ma_tinh": "dong_thap",
            "ten_tinh": "Đồng Tháp",
            "ma_vung": "DBSCL",
            "huyen_trong_lua_dai_dien": "Tháp Mười - Tam Nông - Cao Lãnh",
            "vi_do": 10.5600,
            "kinh_do": 105.8000,
            "vi_do_luoi_era5": 10.579965,
            "kinh_do_luoi_era5": 105.793655,
            "tinh_hanh_chinh_sau_2025": "Tỉnh Đồng Tháp (mới)",
            "dac_diem_sinh_thai": "Rốn lúa Đồng Tháp Mười, đất phèn và phù sa, ẩm độ đất cao, 3 vụ lúa",
            "so_vu_lua_moi_nam": 3,
        },
        {
            "ma_tinh": "thai_binh",
            "ten_tinh": "Thái Bình",
            "ma_vung": "DBSH",
            "huyen_trong_lua_dai_dien": "Đông Hưng - Kiến Xương - Quỳnh Phụ",
            "vi_do": 20.5000,
            "kinh_do": 106.3800,
            "vi_do_luoi_era5": 20.492090,
            "kinh_do_luoi_era5": 106.404840,
            "tinh_hanh_chinh_sau_2025": "Tỉnh Hưng Yên (mới)",
            "dac_diem_sinh_thai": "Đồng bằng ven biển Bắc Bộ, mùa đông lạnh, mưa phùn nồm ẩm cao đầu xuân",
            "so_vu_lua_moi_nam": 2,
        },
        {
            "ma_tinh": "nam_dinh",
            "ten_tinh": "Nam Định",
            "ma_vung": "DBSH",
            "huyen_trong_lua_dai_dien": "Hải Hậu - Xuân Trường - Giao Thủy",
            "vi_do": 20.2000,
            "kinh_do": 106.2800,
            "vi_do_luoi_era5": 20.210896,
            "kinh_do_luoi_era5": 106.248740,
            "tinh_hanh_chinh_sau_2025": "Tỉnh Ninh Bình (mới)",
            "dac_diem_sinh_thai": "Ven biển Nam đồng bằng sông Hồng, chịu ảnh hưởng trực tiếp bão và gió mùa Đông Bắc",
            "so_vu_lua_moi_nam": 2,
        },
        {
            "ma_tinh": "hai_duong",
            "ten_tinh": "Hải Dương",
            "ma_vung": "DBSH",
            "huyen_trong_lua_dai_dien": "Tứ Kỳ - Ninh Giang - Thanh Miện",
            "vi_do": 20.7800,
            "kinh_do": 106.3200,
            "vi_do_luoi_era5": 20.773285,
            "kinh_do_luoi_era5": 106.289185,
            "tinh_hanh_chinh_sau_2025": "TP. Hải Phòng (mới)",
            "dac_diem_sinh_thai": "Nội đồng ĐBSH, biên độ nhiệt ngày/đêm rõ rệt, sương mù nhiều cuối đông - đầu xuân",
            "so_vu_lua_moi_nam": 2,
        },
    ]
    write_csv(
        BASE_DIR / "01_vi_tri_dia_ly" / "thong_tin_6_tinh_trong_lua.csv",
        list(provinces[0].keys()),
        provinces,
    )

    district_map_spec = [
        ("kien_giang", "Kiên Giang", "DBSCL", "Tỉnh An Giang (mới)", [
            "Tân Hiệp", "Giồng Riềng", "Hòn Đất", "Châu Thành (KG)", "Gò Quao",
            "An Biên", "An Minh", "Vĩnh Thuận", "U Minh Thượng", "Kiên Lương",
            "Giang Thành", "Rạch Giá", "Hà Tiên"
        ]),
        ("an_giang", "An Giang", "DBSCL", "Tỉnh An Giang (mới)", [
            "Thoại Sơn", "Châu Phú", "Châu Thành (AG)", "Phú Tân", "Chợ Mới",
            "An Phú", "Tri Tôn", "Tịnh Biên", "Tân Châu", "Long Xuyên", "Châu Đốc"
        ]),
        ("dong_thap", "Đồng Tháp", "DBSCL", "Tỉnh Đồng Tháp (mới)", [
            "Tháp Mười", "Tam Nông", "Tân Hồng", "Hồng Ngự", "Thanh Bình",
            "Cao Lãnh", "Lấp Vò", "Lai Vung", "Châu Thành (ĐT)", "Sa Đéc"
        ]),
        ("thai_binh", "Thái Bình", "DBSH", "Tỉnh Hưng Yên (mới)", [
            "Đông Hưng", "Kiến Xương", "Tiền Hải", "Thái Thụy", "Quỳnh Phụ",
            "Hưng Hà", "Vũ Thư", "TP. Thái Bình"
        ]),
        ("nam_dinh", "Nam Định", "DBSH", "Tỉnh Ninh Bình (mới)", [
            "Hải Hậu", "Xuân Trường", "Giao Thủy", "Nghĩa Hưng", "Trực Ninh",
            "Nam Trực", "Ý Yên", "Vụ Bản", "Mỹ Lộc", "TP. Nam Định"
        ]),
        ("hai_duong", "Hải Dương", "DBSH", "TP. Hải Phòng (mới)", [
            "Tứ Kỳ", "Ninh Giang", "Thanh Miện", "Gia Lộc", "Bình Giang",
            "Cẩm Giàng", "Nam Sách", "Thanh Hà", "Kim Thành", "Kinh Môn", "Chí Linh", "TP. Hải Dương"
        ]),
    ]
    district_rows = []
    for pid, pname, reg, post2025, dists in district_map_spec:
        for d in dists:
            clean_kw = d.split(" (")[0].replace("TP. ", "")
            district_rows.append({
                "ten_huyen": d,
                "tu_khoa_tim_kiem": clean_kw,
                "ma_tinh": pid,
                "ten_tinh_goc": pname,
                "ma_vung": reg,
                "ten_tinh_sau_2025": post2025,
            })
    write_csv(
        BASE_DIR / "01_vi_tri_dia_ly" / "anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv",
        list(district_rows[0].keys()),
        district_rows,
    )


def build_biological_thresholds():
    thresholds = [
        {
            "ma_benh": "Dao_on_la",
            "ten_benh": "Đạo ôn lá",
            "tac_nhan_gay_benh": "Pyricularia oryzae (nấm)",
            "giai_doan_lua_man_cam": "Mạ, Đẻ nhánh, Đứng cái",
            "nhiet_do_toi_uu_tu_c": 20.0,
            "nhiet_do_toi_uu_den_c": 28.0,
            "do_am_toi_thieu_phan_tram": 90.0,
            "so_gio_uot_la_dem_toi_thieu": 8,
            "nguong_bien_do_nhiet_ngay_dem_c": 8.0,
            "dieu_kien_mua_gio_kich_hoat": "Sương mù dày sáng sớm, trời âm u ít nắng, mưa phùn",
            "mua_vu_nguy_co_cao": "Dong_Xuan (ĐBSCL), Chiem_Xuan (ĐBSH)",
        },
        {
            "ma_benh": "Dao_on_co_bong",
            "ten_benh": "Đạo ôn cổ bông",
            "tac_nhan_gay_benh": "Pyricularia oryzae (nấm)",
            "giai_doan_lua_man_cam": "Làm đòng, Thấp tho trỗ, Trỗ bông",
            "nhiet_do_toi_uu_tu_c": 20.0,
            "nhiet_do_toi_uu_den_c": 28.0,
            "do_am_toi_thieu_phan_tram": 90.0,
            "so_gio_uot_la_dem_toi_thieu": 9,
            "nguong_bien_do_nhiet_ngay_dem_c": 8.0,
            "dieu_kien_mua_gio_kich_hoat": "Mưa phùn hoặc mưa nhỏ kéo dài đúng kỳ lúa trỗ, thiếu bức xạ mặt trời",
            "mua_vu_nguy_co_cao": "Dong_Xuan, Thu_Dong (ĐBSCL), Chiem_Xuan (ĐBSH)",
        },
        {
            "ma_benh": "Bac_la",
            "ten_benh": "Bạc lá / Cháy bìa lá",
            "tac_nhan_gay_benh": "Xanthomonas oryzae pv. oryzae (vi khuẩn)",
            "giai_doan_lua_man_cam": "Cuối đẻ nhánh, Làm đòng, Trỗ - Chín sữa",
            "nhiet_do_toi_uu_tu_c": 26.0,
            "nhiet_do_toi_uu_den_c": 32.0,
            "do_am_toi_thieu_phan_tram": 85.0,
            "so_gio_uot_la_dem_toi_thieu": 6,
            "nguong_bien_do_nhiet_ngay_dem_c": 5.0,
            "dieu_kien_mua_gio_kich_hoat": "Mưa giông lớn kèm gió mạnh/bão (>25 km/h) làm xước rách chóp và mép lá",
            "mua_vu_nguy_co_cao": "He_Thu, Thu_Dong (ĐBSCL), Vu_Mua (ĐBSH)",
        },
        {
            "ma_benh": "Kho_van",
            "ten_benh": "Khô vằn",
            "tac_nhan_gay_benh": "Rhizoctonia solani (nấm)",
            "giai_doan_lua_man_cam": "Đứng cái, Làm đòng, Trỗ - Chín",
            "nhiet_do_toi_uu_tu_c": 28.0,
            "nhiet_do_toi_uu_den_c": 34.0,
            "do_am_toi_thieu_phan_tram": 85.0,
            "so_gio_uot_la_dem_toi_thieu": 6,
            "nguong_bien_do_nhiet_ngay_dem_c": 5.0,
            "dieu_kien_mua_gio_kich_hoat": "Nắng nóng xen kẽ mưa rào, ẩm độ tiểu khí hậu gốc lúa cao trên ruộng sạ dày/thừa đạm",
            "mua_vu_nguy_co_cao": "He_Thu (ĐBSCL), Vu_Mua (ĐBSH)",
        },
        {
            "ma_benh": "Lem_lep_hat",
            "ten_benh": "Lem lép hạt",
            "tac_nhan_gay_benh": "Tổ hợp nấm (Bipolaris, Fusarium, Curvularia...) & vi khuẩn (Burkholderia glumae)",
            "giai_doan_lua_man_cam": "Trỗ bông, Ngậm sữa, Chắc xanh",
            "nhiet_do_toi_uu_tu_c": 25.0,
            "nhiet_do_toi_uu_den_c": 32.0,
            "do_am_toi_thieu_phan_tram": 88.0,
            "so_gio_uot_la_dem_toi_thieu": 7,
            "nguong_bien_do_nhiet_ngay_dem_c": 6.0,
            "dieu_kien_mua_gio_kich_hoat": "Mưa dầm liên tục nhiều ngày, gió mạnh và ít nắng đúng giai đoạn lúa phơi màu - trỗ",
            "mua_vu_nguy_co_cao": "He_Thu, Thu_Dong (ĐBSCL), Vu_Mua (ĐBSH)",
        },
    ]
    write_csv(
        BASE_DIR / "02_thoi_tiet_moi_truong" / "tham_chieu_sinh_hoc" / "nguong_thoi_tiet_phat_sinh_benh_lua.csv",
        list(thresholds[0].keys()),
        thresholds,
    )


def standardize_calendar_stages(rules: list[dict]) -> list[dict]:
    """
    Áp dụng quy tắc Q2, R1a, R1b, R1c và Mục 5.1 trên bảng 52 tuần theo từng (ma_vung, mua_vu_chinh):
      1. Nếu la_giai_doan_chuyen_vu == 1 -> lấy giai đoạn của vụ chính (vế trước dấu '/').
      2. Ánh xạ 1-1 (R1c):
           - 'Ma / Hoi_xanh' -> 'Ma'
           - 'Lam_dat_Gieo_ma' -> 'Ma'
           - 'Thu_hoach' -> 'Chin'
           - 'Cay_vu_dong / Lam_ai' (Nghi_dong) -> 'Nghi_dong'
      3. Khoảng liên tiếp theo (ma_vung, mua_vu_chinh) cho các nhãn kép ('Tro_chin', 'De_nhanh / Lam_dong', 'Ma / De_nhanh'):
           - Chia nửa đầu = giai đoạn trước, nửa sau = giai đoạn sau.
           - Nếu số tuần L là số lẻ, tuần chính giữa gán vào nửa đầu: mid = (L + 1) // 2.
    """
    SPLIT_MAP = {
        "Tro_chin": ("Tro", "Chin"),
        "De_nhanh / Lam_dong": ("De_nhanh", "Lam_dong"),
        "Ma / De_nhanh": ("Ma", "De_nhanh"),
    }
    DIRECT_MAP = {
        "Ma": "Ma",
        "De_nhanh": "De_nhanh",
        "Lam_dong": "Lam_dong",
        "Ma / Hoi_xanh": "Ma",
        "Lam_dat_Gieo_ma": "Ma",
        "Thu_hoach": "Chin",
        "Cay_vu_dong / Lam_ai": "Nghi_dong",
    }

    for reg in ("DBSCL", "DBSH"):
        reg_rows = sorted(
            [r for r in rules if r["ma_vung"] == reg],
            key=lambda x: int(x["tuan_trong_nam"]),
        )
        # Bước A: Xác định base_stage sau khi tách vụ chính ở tuần chuyển vụ
        base_stages = []
        for r in reg_rows:
            raw_stg = r["giai_doan_sinh_truong_pho_bien"].strip()
            if r["mua_vu_chinh"] == "Nghi_dong":
                base = "Cay_vu_dong / Lam_ai"
            elif int(r["la_giai_doan_chuyen_vu"]) == 1 and "/" in raw_stg:
                base = raw_stg.split("/")[0].strip()
            else:
                base = raw_stg
            base_stages.append(base)

        # Bước B: Gom các khoảng liên tiếp cùng (mua_vu_chinh, base_stage)
        n = len(reg_rows)
        i = 0
        while i < n:
            j = i + 1
            while (
                j < n
                and reg_rows[j]["mua_vu_chinh"] == reg_rows[i]["mua_vu_chinh"]
                and base_stages[j] == base_stages[i]
            ):
                j += 1
            block_len = j - i
            b_stg = base_stages[i]
            if b_stg in DIRECT_MAP:
                for k in range(i, j):
                    reg_rows[k]["giai_doan_chuan"] = DIRECT_MAP[b_stg]
            elif b_stg in SPLIT_MAP:
                first_stg, second_stg = SPLIT_MAP[b_stg]
                mid = (block_len + 1) // 2  # Khoảng lẻ -> tuần giữa thuộc nửa đầu
                for offset, k in enumerate(range(i, j)):
                    reg_rows[k]["giai_doan_chuan"] = first_stg if offset < mid else second_stg
            else:
                raise ValueError(f"Giai đoạn lịch mùa vụ chưa có quy tắc ánh xạ: {b_stg}")
            i = j

    # Kiểm tra ràng buộc bắt buộc (Q2)
    active_stages = {r["giai_doan_chuan"] for r in rules if r["mua_vu_chinh"] != "Nghi_dong"}
    assert active_stages == VALID_5_STAGES, f"Lỗi chuẩn hóa 5 giai đoạn: {active_stages}"
    return rules


def build_crop_calendar():
    stages_ref = [
        {"ma_vung": "DBSCL", "ma_giai_doan": "Ma", "ten_giai_doan": "Mạ", "so_ngay_sau_gieo_cay": "1-15 NSS", "benh_hai_chinh": "Bọ trĩ, Ốc bươu vàng, Đạo ôn lá sớm"},
        {"ma_vung": "DBSCL", "ma_giai_doan": "De_nhanh", "ten_giai_doan": "Đẻ nhánh", "so_ngay_sau_gieo_cay": "16-38 NSS", "benh_hai_chinh": "Đạo ôn lá, Sâu cuốn lá nhỏ"},
        {"ma_vung": "DBSCL", "ma_giai_doan": "Lam_dong", "ten_giai_doan": "Đứng cái - Làm đòng", "so_ngay_sau_gieo_cay": "39-58 NSS", "benh_hai_chinh": "Đạo ôn lá, Cháy bìa lá (Bạc lá), Khô vằn"},
        {"ma_vung": "DBSCL", "ma_giai_doan": "Tro", "ten_giai_doan": "Thấp tho trỗ - Trỗ đều", "so_ngay_sau_gieo_cay": "59-72 NSS", "benh_hai_chinh": "Đạo ôn cổ bông, Lem lép hạt, Cháy bìa lá"},
        {"ma_vung": "DBSCL", "ma_giai_doan": "Chin", "ten_giai_doan": "Ngậm sữa - Chắc xanh - Chín", "so_ngay_sau_gieo_cay": "73-95 NSS", "benh_hai_chinh": "Lem lép hạt, Khô vằn, Đạo ôn cổ bông"},
        {"ma_vung": "DBSH", "ma_giai_doan": "Ma", "ten_giai_doan": "Mạ - Hồi xanh", "so_ngay_sau_gieo_cay": "1-25 NSC", "benh_hai_chinh": "Nghẹt rễ sinh lý (vụ Xuân), Đạo ôn lá sớm"},
        {"ma_vung": "DBSH", "ma_giai_doan": "De_nhanh", "ten_giai_doan": "Đẻ nhánh", "so_ngay_sau_gieo_cay": "26-55 NSC (Xuân) / 20-40 NSC (Mùa)", "benh_hai_chinh": "Đạo ôn lá (vụ Xuân), Sâu cuốn lá"},
        {"ma_vung": "DBSH", "ma_giai_doan": "Lam_dong", "ten_giai_doan": "Đứng cái - Làm đòng", "so_ngay_sau_gieo_cay": "56-85 NSC (Xuân) / 41-65 NSC (Mùa)", "benh_hai_chinh": "Đạo ôn lá, Khô vằn, Bạc lá vi khuẩn (sau mưa bão)"},
        {"ma_vung": "DBSH", "ma_giai_doan": "Tro", "ten_giai_doan": "Thấp tho trỗ - Trỗ bông", "so_ngay_sau_gieo_cay": "86-105 NSC (Xuân) / 66-82 NSC (Mùa)", "benh_hai_chinh": "Đạo ôn cổ bông (vụ Xuân), Bạc lá, Lem lép hạt"},
        {"ma_vung": "DBSH", "ma_giai_doan": "Chin", "ten_giai_doan": "Ngậm sữa - Chín", "so_ngay_sau_gieo_cay": "106-130 NSC (Xuân) / 83-105 NSC (Mùa)", "benh_hai_chinh": "Khô vằn, Bạc lá, Lem lép hạt"},
    ]
    write_csv(
        BASE_DIR / "03_lich_mua_vu" / "giai_doan_sinh_truong_cay_lua.csv",
        list(stages_ref[0].keys()),
        stages_ref,
    )

    rules = []
    for w in range(1, 53):
        approx_month = min(12, (w - 1) * 12 // 52 + 1)
        # ĐBSCL
        if w <= 4:
            s_primary, s_overlap, stg, trans, risks = "Dong_Xuan", "", "Lam_dong", 0, "Dao_on_la,Dao_on_co_bong"
        elif w <= 10:
            s_primary, s_overlap, stg, trans, risks = "Dong_Xuan", "", "Tro_chin", 0, "Dao_on_co_bong,Lem_lep_hat"
        elif w <= 14:
            s_primary, s_overlap, stg, trans, risks = "Dong_Xuan", "He_Thu", "Tro_chin / Ma", 1, "Dao_on_co_bong,Bo_tri"
        elif w <= 20:
            s_primary, s_overlap, stg, trans, risks = "He_Thu", "", "De_nhanh", 0, "Dao_on_la,Chay_bia_la"
        elif w <= 26:
            s_primary, s_overlap, stg, trans, risks = "He_Thu", "", "Lam_dong", 0, "Chay_bia_la,Kho_van"
        elif w <= 31:
            s_primary, s_overlap, stg, trans, risks = "He_Thu", "Thu_Dong", "Tro_chin / Ma", 1, "Chay_bia_la,Lem_lep_hat,Kho_van"
        elif w <= 37:
            s_primary, s_overlap, stg, trans, risks = "Thu_Dong", "", "De_nhanh / Lam_dong", 0, "Dao_on_la,Chay_bia_la"
        elif w <= 44:
            s_primary, s_overlap, stg, trans, risks = "Thu_Dong", "Dong_Xuan", "Tro_chin / Ma", 1, "Lem_lep_hat,Dao_on_co_bong,Chay_bia_la"
        else:
            s_primary, s_overlap, stg, trans, risks = "Dong_Xuan", "", "Ma / De_nhanh", 0, "Dao_on_la"

        rules.append({
            "ma_vung": "DBSCL",
            "tuan_trong_nam": w,
            "thang_uoc_tinh": approx_month,
            "mua_vu_chinh": s_primary,
            "mua_vu_goi_dau": s_overlap,
            "giai_doan_sinh_truong_pho_bien": stg,
            "giai_doan_chuan": "",
            "la_giai_doan_chuyen_vu": trans,
            "nhom_benh_nguy_co_chinh": risks,
        })

        # ĐBSH
        if w <= 4:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "", "Lam_dat_Gieo_ma", 0, "It_benh"
        elif w <= 9:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "", "Ma / Hoi_xanh", 0, "Dao_on_la_som"
        elif w <= 15:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "", "De_nhanh", 0, "Dao_on_la"
        elif w <= 18:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "", "Lam_dong", 0, "Dao_on_la,Kho_van"
        elif w <= 23:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "", "Tro_chin", 0, "Dao_on_co_bong,Kho_van,Bac_la"
        elif w <= 26:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Chiem_Xuan", "Vu_Mua", "Thu_hoach / Gieo_ma", 1, "It_benh"
        elif w <= 32:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Vu_Mua", "", "De_nhanh", 0, "Kho_van,Bac_la"
        elif w <= 36:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Vu_Mua", "", "Lam_dong", 0, "Bac_la,Kho_van"
        elif w <= 42:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Vu_Mua", "", "Tro_chin", 0, "Bac_la,Kho_van,Lem_lep_hat"
        else:
            n_primary, n_overlap, n_stg, n_trans, n_risks = "Nghi_dong", "", "Cay_vu_dong / Lam_ai", 0, "Khong_trong_lua"

        rules.append({
            "ma_vung": "DBSH",
            "tuan_trong_nam": w,
            "thang_uoc_tinh": approx_month,
            "mua_vu_chinh": n_primary,
            "mua_vu_goi_dau": n_overlap,
            "giai_doan_sinh_truong_pho_bien": n_stg,
            "giai_doan_chuan": "",
            "la_giai_doan_chuyen_vu": n_trans,
            "nhom_benh_nguy_co_chinh": n_risks,
        })

    standardize_calendar_stages(rules)
    write_csv(
        BASE_DIR / "03_lich_mua_vu" / "quy_tac_lich_mua_vu_52_tuan.csv",
        list(rules[0].keys()),
        rules,
    )


if __name__ == "__main__":
    build_geospatial()
    build_biological_thresholds()
    build_crop_calendar()
