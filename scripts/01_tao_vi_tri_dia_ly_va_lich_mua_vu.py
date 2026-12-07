# -*- coding: utf-8 -*-
"""
Script 01: Khởi tạo dữ liệu Nhóm 1 (Tọa độ vùng lúa & Ánh xạ hành chính),
Bảng ngưỡng bệnh học tham chiếu (Nhóm 2 Reference) và Nhóm 3 (Lịch mùa vụ & Giai đoạn sinh trưởng).
Tất cả được lưu tách biệt hoàn toàn theo từng thư mục chuyên biệt.
"""
import csv
from pathlib import Path

BASE_DIR = Path(r"d:\Nhóm_máy_học_ứng_dụng\data")


def write_csv(path: Path, fieldnames: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] Wrote {len(rows)} rows -> {path}")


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

    # Bảng ánh xạ huyện trồng lúa -> Tỉnh định danh gốc (phục vụ lọc bản tin trước & sau sáp nhập 2025)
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
                "district_name": d,
                "search_keyword": clean_kw,
                "ma_tinh": pid,
                "original_province_name": pname,
                "ma_vung": reg,
                "post_2025_province_name": post2025,
            })
    write_csv(
        BASE_DIR / "01_vi_tri_dia_ly" / "anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv",
        list(district_rows[0].keys()),
        district_rows,
    )


def build_biological_thresholds():
    thresholds = [
        {
            "disease_code": "Dao_on_la",
            "disease_name_vi": "Đạo ôn lá",
            "pathogen": "Pyricularia oryzae (nấm)",
            "vulnerable_stages": "Mạ, Đẻ nhánh, Đứng cái",
            "opt_temp_min_c": 20.0,
            "opt_temp_max_c": 28.0,
            "min_rh_pct": 90.0,
            "min_night_wetness_hours": 8,
            "diurnal_temp_range_trigger_c": 8.0,
            "wind_rain_trigger": "Sương mù dày sáng sớm, trời âm u ít nắng, mưa phùn",
            "high_risk_seasons": "Dong_Xuan (ĐBSCL), Chiem_Xuan (ĐBSH)",
        },
        {
            "disease_code": "Dao_on_co_bong",
            "disease_name_vi": "Đạo ôn cổ bông",
            "pathogen": "Pyricularia oryzae (nấm)",
            "vulnerable_stages": "Làm đòng, Thấp tho trỗ, Trỗ bông",
            "opt_temp_min_c": 20.0,
            "opt_temp_max_c": 28.0,
            "min_rh_pct": 90.0,
            "min_night_wetness_hours": 9,
            "diurnal_temp_range_trigger_c": 8.0,
            "wind_rain_trigger": "Mưa phùn hoặc mưa nhỏ kéo dài đúng kỳ lúa trỗ, thiếu bức xạ mặt trời",
            "high_risk_seasons": "Dong_Xuan, Thu_Dong (ĐBSCL), Chiem_Xuan (ĐBSH)",
        },
        {
            "disease_code": "Bac_la",
            "disease_name_vi": "Bạc lá / Cháy bìa lá",
            "pathogen": "Xanthomonas oryzae pv. oryzae (vi khuẩn)",
            "vulnerable_stages": "Cuối đẻ nhánh, Làm đòng, Trỗ - Chín sữa",
            "opt_temp_min_c": 26.0,
            "opt_temp_max_c": 32.0,
            "min_rh_pct": 85.0,
            "min_night_wetness_hours": 6,
            "diurnal_temp_range_trigger_c": 5.0,
            "wind_rain_trigger": "Mưa giông lớn kèm gió mạnh/bão (>25 km/h) làm xước rách chóp và mép lá",
            "high_risk_seasons": "He_Thu, Thu_Dong (ĐBSCL), Vu_Mua (ĐBSH)",
        },
        {
            "disease_code": "Kho_van",
            "disease_name_vi": "Khô vằn",
            "pathogen": "Rhizoctonia solani (nấm)",
            "vulnerable_stages": "Đứng cái, Làm đòng, Trỗ - Chín",
            "opt_temp_min_c": 28.0,
            "opt_temp_max_c": 34.0,
            "min_rh_pct": 85.0,
            "min_night_wetness_hours": 6,
            "diurnal_temp_range_trigger_c": 5.0,
            "wind_rain_trigger": "Nắng nóng xen kẽ mưa rào, ẩm độ tiểu khí hậu gốc lúa cao trên ruộng sạ dày/thừa đạm",
            "high_risk_seasons": "He_Thu (ĐBSCL), Vu_Mua (ĐBSH)",
        },
        {
            "disease_code": "Lem_lep_hat",
            "disease_name_vi": "Lem lép hạt",
            "pathogen": "Tổ hợp nấm (Bipolaris, Fusarium, Curvularia...) & vi khuẩn (Burkholderia glumae)",
            "vulnerable_stages": "Trỗ bông, Ngậm sữa, Chắc xanh",
            "opt_temp_min_c": 25.0,
            "opt_temp_max_c": 32.0,
            "min_rh_pct": 88.0,
            "min_night_wetness_hours": 7,
            "diurnal_temp_range_trigger_c": 6.0,
            "wind_rain_trigger": "Mưa dầm liên tục nhiều ngày, gió mạnh và ít nắng đúng giai đoạn lúa phơi màu - trỗ",
            "high_risk_seasons": "He_Thu, Thu_Dong (ĐBSCL), Vu_Mua (ĐBSH)",
        },
    ]
    write_csv(
        BASE_DIR / "02_thoi_tiet_moi_truong" / "tham_chieu_sinh_hoc" / "nguong_thoi_tiet_phat_sinh_benh_lua.csv",
        list(thresholds[0].keys()),
        thresholds,
    )


def build_crop_calendar():
    stages_ref = [
        {"ma_vung": "DBSCL", "stage_code": "Ma", "stage_name_vi": "Mạ", "days_after_sowing_range": "1-15 NSS", "main_disease_risk": "Bọ trĩ, Ốc bươu vàng, Đạo ôn lá sớm"},
        {"ma_vung": "DBSCL", "stage_code": "De_nhanh", "stage_name_vi": "Đẻ nhánh", "days_after_sowing_range": "16-38 NSS", "main_disease_risk": "Đạo ôn lá, Sâu cuốn lá nhỏ"},
        {"ma_vung": "DBSCL", "stage_code": "Lam_dong", "stage_name_vi": "Đứng cái - Làm đòng", "days_after_sowing_range": "39-58 NSS", "main_disease_risk": "Đạo ôn lá, Cháy bìa lá (Bạc lá), Khô vằn"},
        {"ma_vung": "DBSCL", "stage_code": "Tro_chin", "stage_name_vi": "Trỗ bông - Chín", "days_after_sowing_range": "59-95 NSS", "main_disease_risk": "Đạo ôn cổ bông, Lem lép hạt, Cháy bìa lá, Khô vằn"},
        {"ma_vung": "DBSH", "stage_code": "Ma", "stage_name_vi": "Mạ - Hồi xanh", "days_after_sowing_range": "1-25 NSC", "main_disease_risk": "Nghẹt rễ sinh lý (vụ Xuân), Ốc bươu vàng"},
        {"ma_vung": "DBSH", "stage_code": "De_nhanh", "stage_name_vi": "Đẻ nhánh", "days_after_sowing_range": "26-55 NSC (Xuân) / 20-40 NSC (Mùa)", "main_disease_risk": "Đạo ôn lá (vụ Xuân), Sâu cuốn lá"},
        {"ma_vung": "DBSH", "stage_code": "Lam_dong", "stage_name_vi": "Đứng cái - Làm đòng", "days_after_sowing_range": "56-85 NSC (Xuân) / 41-65 NSC (Mùa)", "main_disease_risk": "Đạo ôn lá, Khô vằn, Bạc lá vi khuẩn (sau mưa bão)"},
        {"ma_vung": "DBSH", "stage_code": "Tro_chin", "stage_name_vi": "Trỗ bông - Chín", "days_after_sowing_range": "86-125 NSC (Xuân) / 66-105 NSC (Mùa)", "main_disease_risk": "Đạo ôn cổ bông (vụ Xuân), Bạc lá, Khô vằn, Lem lép hạt"},
    ]
    write_csv(
        BASE_DIR / "03_lich_mua_vu" / "growth_stages_tham_chieu_sinh_hoc.csv",
        list(stages_ref[0].keys()),
        stages_ref,
    )

    rules = []
    # Quy đổi 52 tuần cho ĐBSCL và ĐBSH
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
            "week_of_year": w,
            "approx_month": approx_month,
            "primary_season": s_primary,
            "overlapping_season": s_overlap,
            "typical_growth_stage": stg,
            "is_transition_overlap": trans,
            "key_disease_risks": risks,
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
            "week_of_year": w,
            "approx_month": approx_month,
            "primary_season": n_primary,
            "overlapping_season": n_overlap,
            "typical_growth_stage": n_stg,
            "is_transition_overlap": n_trans,
            "key_disease_risks": n_risks,
        })

    write_csv(
        BASE_DIR / "03_lich_mua_vu" / "quy_tac_lich_mua_vu_52_tuan.csv",
        list(rules[0].keys()),
        rules,
    )


if __name__ == "__main__":
    build_geospatial()
    build_biological_thresholds()
    build_crop_calendar()
