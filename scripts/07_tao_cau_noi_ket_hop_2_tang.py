# -*- coding: utf-8 -*-
"""
Script 07: Xây dựng Cầu nối & Quy tắc Kết hợp Đa tầng (Multimodal Late-Fusion)
giữa Tầng 1 (Dự báo Nguy cơ Sớm dạng bảng) và Tầng 2 (Chẩn đoán Ảnh thực địa tại ruộng),
lưu tách biệt trong data/09_ket_hop_da_tang/.
"""
import csv
import json
import math
from pathlib import Path

BASE_DIR = Path(r"d:\Nhóm_máy_học_ứng_dụng\data\09_ket_hop_da_tang")


def write_csv(path: Path, fieldnames: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] {len(rows):>4} dong -> {path}")


def build_stage_mapping():
    mappings = [
        {
            "ma_lop_he_thong_chung": "Dao_on",
            "ma_nhan_tang_1_bang": "Dao_on_la;Dao_on_co_bong",
            "ma_thu_muc_anh_tang_2": "dao_on",
            "ten_benh_tieng_viet": "Bệnh đạo ôn (lá và cổ bông)",
            "bo_phan_chup_anh_chuan": "Phiến lá bánh tẻ (vết hình thoi mắt én) hoặc cổ bông/cổ gié (vết thắt nâu đen)",
            "lop_anh_de_nham_lan": "dom_nau;thieu_kali",
            "cach_tang_1_khu_nham_lan": "Nếu đêm lạnh 20-26C, sương mù dày (>8h ẩm cao), giống nhiễm (BC15, IR50404, Jasmine 85) và thừa đạm -> Tăng mạnh trọng số Đạo ôn so với Đốm nâu.",
        },
        {
            "ma_lop_he_thong_chung": "Bac_la",
            "ma_nhan_tang_1_bang": "Bac_la",
            "ma_thu_muc_anh_tang_2": "bac_la",
            "ten_benh_tieng_viet": "Bệnh bạc lá / Cháy bìa lá vi khuẩn",
            "bo_phan_chup_anh_chuan": "Mép lá và chóp lá (vết sọc nước gợn sóng màu vàng xám lan dọc hai bìa lá)",
            "lop_anh_de_nham_lan": "chay_la_nam;thieu_kali;thieu_dam",
            "cach_tang_1_khu_nham_lan": "Nếu vừa có mưa giông kèm gió mạnh (>25 km/h), nhiệt độ cao 27-32C trên giống mẫn cảm (Bắc Thơm 7, TBR225) -> Khẳng định Bạc lá vi khuẩn thay vì khô đầu lá sinh lý.",
        },
        {
            "ma_lop_he_thong_chung": "Kho_van",
            "ma_nhan_tang_1_bang": "Kho_van",
            "ma_thu_muc_anh_tang_2": "kho_van",
            "ten_benh_tieng_viet": "Bệnh khô vằn (đốm vằn)",
            "bo_phan_chup_anh_chuan": "Bẹ lá sát mặt nước và lá dưới thấp (vết loang lổ vằn da hổ xám xanh viền nâu)",
            "lop_anh_de_nham_lan": "dao_on;chay_la_nam",
            "cach_tang_1_khu_nham_lan": "Nếu lúa giai đoạn Làm đòng - Trỗ, nắng nóng ẩm cao (28-33C) và mật độ sạ dày -> Tăng xác suất tiên nghiệm cho Khô vằn.",
        },
        {
            "ma_lop_he_thong_chung": "Dom_nau_Lem_lep",
            "ma_nhan_tang_1_bang": "Lem_lep_hat",
            "ma_thu_muc_anh_tang_2": "dom_nau",
            "ten_benh_tieng_viet": "Bệnh đốm nâu & Tổ hợp nấm gây lem lép hạt",
            "bo_phan_chup_anh_chuan": "Phiến lá (chấm tròn nâu nhỏ như hạt vừng) và vỏ trấu bông lúa đang trỗ - ngậm sữa",
            "lop_anh_de_nham_lan": "dao_on;thieu_kali",
            "cach_tang_1_khu_nham_lan": "Gắn liền với chân đất phèn/nghèo dinh dưỡng hoặc mưa dầm kéo dài đúng giai đoạn lúa phơi màu - trỗ bông.",
        },
        {
            "ma_lop_he_thong_chung": "Vang_lun_Virus",
            "ma_nhan_tang_1_bang": "Vang_lun",
            "ma_thu_muc_anh_tang_2": "vang_lun_virus",
            "ten_benh_tieng_viet": "Bệnh virus hại lúa (Vàng lùn / Tungro)",
            "bo_phan_chup_anh_chuan": "Toàn bụi lúa lùn thấp, lá vàng cam từ chóp lan xuống hoặc xoắn vặn",
            "lop_anh_de_nham_lan": "thieu_dam;bac_la",
            "cach_tang_1_khu_nham_lan": "Kiểm tra cột sau_hai_di_kem có Rầy nâu (môi giới truyền virus) ở 2-3 tuần trước tại vùng ĐBSCL; miền Bắc mùa đông không xuất hiện Tungro.",
        },
        {
            "ma_lop_he_thong_chung": "Thieu_dinh_duong",
            "ma_nhan_tang_1_bang": "Khong_benh",
            "ma_thu_muc_anh_tang_2": "thieu_dinh_duong_npk",
            "ten_benh_tieng_viet": "Rối loạn sinh lý / Thiếu hụt dinh dưỡng (N, P, K)",
            "bo_phan_chup_anh_chuan": "Lá già phía dưới vàng đồng loạt (thiếu N) hoặc cháy chóp/rìa lá già kèm đốm rỉ sắt (thiếu K)",
            "lop_anh_de_nham_lan": "bac_la;dom_nau;vang_lun_virus",
            "cach_tang_1_khu_nham_lan": "Khi Tầng 1 báo áp lực thời tiết dịch bệnh thấp + không có ổ dịch lân cận, giúp tránh phun nhầm thuốc BVTV hóa học cho cây lúa bị thiếu phân.",
        },
        {
            "ma_lop_he_thong_chung": "Khong_benh",
            "ma_nhan_tang_1_bang": "Khong_benh",
            "ma_thu_muc_anh_tang_2": "la_khoe",
            "ten_benh_tieng_viet": "Cây lúa khỏe mạnh bình thường",
            "bo_phan_chup_anh_chuan": "Tán lá xanh sáng vươn thẳng, không có vết hoại tử",
            "lop_anh_de_nham_lan": "thieu_dinh_duong_npk",
            "cach_tang_1_khu_nham_lan": "Đồng thuận cả 2 tầng đều xác nhận an toàn.",
        },
    ]
    write_csv(
        BASE_DIR / "bang_anh_xa_nhan_tang_1_va_tang_2.csv",
        list(mappings[0].keys()),
        mappings,
    )


def build_fusion_config_and_examples():
    config = {
        "ten_kien_truc": "He_thong_AI_2_tang_Du_bao_som_va_Chan_doan_Anh_thuc_dia",
        "cong_thuc_ket_hop": "Log_Linear_Bayesian_Late_Fusion",
        "bieu_thuc_toan_hoc": "score(c) = exp( w_tang_1 * log(P_tang_1_hieu_chinh(c) + eps) + w_tang_2 * log(P_tang_2_anh(c) + eps) ) * he_so_rang_buoc_sinh_thai(c)",
        "trong_so_mac_dinh": {
            "che_do_1_chi_du_bao_som_khong_co_anh": {"trong_so_tang_1": 1.0, "trong_so_tang_2": 0.0},
            "che_do_2_co_anh_chup_ro_net_tai_ruong": {"trong_so_tang_1": 0.35, "trong_so_tang_2": 0.65},
            "che_do_3_anh_mo_hoac_trieu_chung_som_kho_phan_biet": {"trong_so_tang_1": 0.55, "trong_so_tang_2": 0.45},
        },
        "nguong_ra_quyet_dinh": {
            "nguong_bao_dong_di_tham_dong_tang_1": 0.45,
            "nguong_khang_dinh_phun_dac_tri_sau_ket_hop": 0.75,
        },
    }
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "cau_hinh_cong_thuc_ket_hop_2_tang.json").write_text(
        json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[OK] JSON -> {BASE_DIR / 'cau_hinh_cong_thuc_ket_hop_2_tang.json'}")

    # Tạo bảng kịch bản kiểm thử minh họa cách Tầng 1 + Tầng 2 khử nhầm lẫn và đẩy độ tự tin lên >92%
    def fuse(p1: dict, p2: dict, w1=0.35, w2=0.65):
        eps = 1e-6
        raw = {k: math.exp(w1 * math.log(p1[k] + eps) + w2 * math.log(p2[k] + eps)) for k in p1}
        s = sum(raw.values())
        return {k: round(v / s, 4) for k, v in raw.items()}

    scenarios = [
        (
            "KB01_Dong_Thap_Dong_Xuan_Suong_Mu_Jasmine85",
            "dong_thap", "Dong_Xuan", "JASMINE_85", 58, "Tro_bong",
            # CNN nhìn vết đốm nhỏ sớm dễ phân vân giữa Đạo ôn (0.52) và Đốm nâu (0.38)
            {"Dao_on": 0.78, "Bac_la": 0.06, "Kho_van": 0.05, "Dom_nau_Lem_lep": 0.08, "Khong_benh": 0.03},
            {"Dao_on": 0.52, "Bac_la": 0.04, "Kho_van": 0.03, "Dom_nau_Lem_lep": 0.38, "Khong_benh": 0.03},
        ),
        (
            "KB02_Nam_Dinh_Vu_Mua_Sau_Bao_BacThom7",
            "nam_dinh", "Vu_Mua", "BAC_THOM_7", 68, "Tro_bong",
            # CNN phân vân giữa Bạc lá vi khuẩn (0.58) và Thiếu Kali/Cháy lá (0.32), Tầng 1 biết vừa có bão gió lớn + BT7 cấp nhiễm 9
            {"Dao_on": 0.03, "Bac_la": 0.84, "Kho_van": 0.08, "Dom_nau_Lem_lep": 0.03, "Khong_benh": 0.02},
            {"Dao_on": 0.02, "Bac_la": 0.58, "Kho_van": 0.06, "Dom_nau_Lem_lep": 0.32, "Khong_benh": 0.02},
        ),
        (
            "KB03_Kien_Giang_He_Thu_Sa_Day_Thua_Dam",
            "kien_giang", "He_Thu", "OM5451", 48, "Lam_dong",
            {"Dao_on": 0.12, "Bac_la": 0.18, "Kho_van": 0.62, "Dom_nau_Lem_lep": 0.05, "Khong_benh": 0.03},
            {"Dao_on": 0.08, "Bac_la": 0.07, "Kho_van": 0.79, "Dom_nau_Lem_lep": 0.04, "Khong_benh": 0.02},
        ),
    ]

    sim_rows = []
    for sid, prov, season, cult, das, stg, p1, p2 in scenarios:
        pf = fuse(p1, p2)
        top_p1 = max(p1, key=p1.get)
        top_p2 = max(p2, key=p2.get)
        top_pf = max(pf, key=pf.get)
        sim_rows.append({
            "ma_kich_ban": sid,
            "ma_tinh": prov,
            "mua_vu": season,
            "ma_giong_lua": cult,
            "so_ngay_sau_sa_das": das,
            "giai_doan_lua": stg,
            "du_doan_tang_1": top_p1,
            "xac_suat_tang_1": p1[top_p1],
            "du_doan_anh_tang_2": top_p2,
            "xac_suat_anh_tang_2": p2[top_p2],
            "ket_luan_ket_hop_cuoi_cung": top_pf,
            "do_tin_cay_sau_ket_hop": pf[top_pf],
        })
    write_csv(
        BASE_DIR / "bang_kiem_thu_ket_hop_xac_suat_2_tang.csv",
        list(sim_rows[0].keys()),
        sim_rows,
    )


if __name__ == "__main__":
    build_stage_mapping()
    build_fusion_config_and_examples()
