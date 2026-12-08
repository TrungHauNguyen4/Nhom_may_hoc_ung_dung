# MO TA CAU TRUC & TU DIEN DU LIEU DU AN DU DOAN BENH HAI LUA (DBSCL & DBSH)

Toàn bộ dữ liệu trong thư mục `data/` được **phân tách độc lập tuyệt đối** theo **9 phân vùng chuyên biệt** phục vụ kiến trúc AI 2 tầng (Tầng 1: Dự báo sớm dạng bảng cấp vùng & thửa ruộng; Tầng 2: Chẩn đoán ảnh thực địa & Hợp nhất Bayes), đồng thời **100% tên thư mục, tên file, tên cột CSV và khóa JSON** đều chuẩn hóa sang **tiếng Việt không dấu (`snake_case`)**.

---

## 1. Sơ đồ cây thư mục `data/`

```text
data/
├── MO_TA_CAU_TRUC_DU_LIEU.md                                    # Tài liệu mô tả cấu trúc & từ điển dữ liệu
│
├── 01_vi_tri_dia_ly/                                            # NHÓM 1: TỌA ĐỘ VÙNG LÚA & ÁNH XẠ HÀNH CHÍNH
│   ├── thong_tin_6_tinh_trong_lua.csv                           # 6 dòng, 11 cột
│   └── anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv              # 64 dòng, 6 cột
│
├── 02_thoi_tiet_moi_truong/                                     # NHÓM 2: THỜI TIẾT, ĐẤT & NGƯỠNG BỆNH HỌC (2019–2026)
│   ├── nguon_open_meteo/
│   │   └── theo_tinh/                                           # 6 file riêng cho 6 tỉnh (2.891 dòng/tỉnh, 21 cột)
│   │       ├── kien_giang_thoi_tiet_ngay_2019_2026.csv
│   │       ├── an_giang_thoi_tiet_ngay_2019_2026.csv
│   │       ├── dong_thap_thoi_tiet_ngay_2019_2026.csv
│   │       ├── thai_binh_thoi_tiet_ngay_2019_2026.csv
│   │       ├── nam_dinh_thoi_tiet_ngay_2019_2026.csv
│   │       └── hai_duong_thoi_tiet_ngay_2019_2026.csv
│   ├── nguon_nasa_power/
│   │   └── theo_tinh/                                           # 6 file riêng cho 6 tỉnh (2.891 dòng/tỉnh, 15 cột)
│   │       └── <ma_tinh>_ve_tinh_nasa_ngay_2019_2026.csv
│   ├── tham_chieu_sinh_hoc/
│   │   └── nguong_thoi_tiet_phat_sinh_benh_lua.csv              # 5 dòng, 11 cột
│   └── thong_ke_thu_thap_thoi_tiet.json
│
├── 03_lich_mua_vu/                                              # NHÓM 3: LỊCH MÙA VỤ & GIAI ĐOẠN SINH TRƯỞNG
│   ├── quy_tac_lich_mua_vu_52_tuan.csv                          # 104 dòng (52 tuần × 2 vùng), 8 cột
│   ├── giai_doan_sinh_truong_cay_lua.csv                        # 8 dòng, 5 cột
│   └── bao_cao_tien_do_san_xuat_vfa/
│       ├── danh_muc_bao_cao_tien_do_vfa.csv                     # 18 dòng, 6 cột
│       └── toan_van_bao_cao_tien_do_vfa.json
│
├── 04_du_lieu_cung_ky_nam_truoc/                                # NHÓM 4: CHUỖI TUẦN & DỮ LIỆU CÙNG KỲ NĂM TRƯỚC
│   ├── tong_hop_tuan_theo_tinh/                                 # 6 file riêng (413 tuần/tỉnh, 18 cột)
│   │   └── <ma_tinh>_thoi_tiet_tuan_2019_2026.csv
│   └── so_sanh_cung_ky_theo_tinh/                               # 6 file riêng (361 tuần/tỉnh từ 2020–2026, 19 cột)
│       └── <ma_tinh>_cung_ky_nam_truoc_2020_2026.csv
│
├── 05_nhan_dich_hai_lua/                                        # NHÓM 5: NHÃN DỊCH HẠI LÚA THỰC TẾ TẠI VIỆT NAM
│   ├── nguon_thu_thap_goc/                                      # Lưu trữ tách biệt theo từng cơ quan/nguồn tin
│   │   ├── 01_cuc_bvtv_ppd/
│   │   │   ├── danh_muc_van_ban_cuc_bvtv.csv                    # 16 dòng, 6 cột
│   │   │   ├── toan_van_van_ban_cuc_bvtv.json
│   │   │   └── tai_lieu_dinh_kem/                               # 4 file PDF/DOC công điện & lưu ý phòng trừ đạo ôn, IPM
│   │   ├── 02_hiep_hoi_luong_thuc_vfa/
│   │   │   ├── danh_muc_168_ban_tin_svgh_tuan.csv               # 168 dòng, 9 cột
│   │   │   └── toan_van_168_ban_tin_svgh_tuan.json              # Toàn văn 168 bản tin tuần quốc gia
│   │   ├── 03_khuyen_nong_quoc_gia/
│   │   │   └── danh_muc_bai_viet_khuyen_nong.csv                # 8 dòng, 5 cột
│   │   └── 04_bao_nong_nghiep/
│   │       ├── danh_muc_97_bai_bao_benh_lua.csv                 # 97 dòng, 5 cột
│   │       └── toan_van_97_bai_bao_benh_lua.json
│   └── bang_nhan_benh_da_boc_tach/                              # Bảng nhãn cấu trúc cho 6 tỉnh (chưa trộn thời tiết)
│       ├── nhan_benh_lua_theo_tuan_6_tinh.csv                   # 1.008 dòng (524 có bệnh + 484 Khong_benh), 17 cột
│       └── su_kien_benh_lua_tu_bao_chi_6_tinh.csv               # 38 dòng, 12 cột
│
├── 06_du_lieu_quoc_te_doi_chieu/                                # NHÓM 6: BỘ DỮ LIỆU MỞ QUỐC TẾ ĐỐI CHIẾU
│   ├── zenodo_21972083_dich_hai_tuan_philippines/
│   │   ├── du_lieu_thoi_tiet_va_dich_hai_366_tuan.csv           # 366 dòng, 18 cột
│   │   ├── tat_ca_nhan_nhi_phan_366_tuan.csv                    # 366 dòng, 6 cột
│   │   ├── bang_tom_tat_nguong_phan_loai.csv                    # 4 dòng, 7 cột
│   │   └── nhan_nhi_phan_*, tom_tat_lop_*, thong_tin_*.json
│   ├── zenodo_10399258_he_thong_giam_sat_dich_hai/
│   └── zenodo_7000146_thoi_tiet_va_dich_hai_bangladesh/
│
├── 07_giong_lua_va_canh_tac/                                    # NHÓM 7: GIỐNG LÚA & CANH TÁC CẤP THỬA RUỘNG (MỞ RỘNG TẦNG 1)
│   ├── danh_muc_22_giong_lua_chu_luc_vn.csv                     # 22 dòng, 14 cột (thang nhiễm IRRI 1–9 & gen kháng)
│   ├── quy_tac_he_so_rui_ro_canh_tac.csv                        # 11 dòng, 8 cột (mật độ sạ, đạm N, nước, thuốc BVTV)
│   └── bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv         # 15 dòng, 6 cột (tính giai đoạn chính xác theo DAS)
│
├── 08_anh_benh_lua_tang_2/                                      # NHÓM 8: ẢNH BỆNH LÚA THỰC ĐỊA VIỆT NAM (TẦNG 2 - CV)
│   ├── danh_muc_anh_benh_lua_tang_2.csv                         # 560 dòng, 10 cột (kèm chia tập 70/15/15)
│   ├── thong_tin_bo_anh_tang_2.json                             # Thống kê 560 ảnh cục bộ (110,33 MB) / 37.978 ảnh kho gốc
│   └── anh_thuc_dia_theo_lop/                                   # 7 thư mục lớp cân bằng (80 ảnh JPG/lớp)
│       ├── dao_on/
│       ├── bac_la/
│       ├── kho_van/
│       ├── dom_nau/
│       ├── vang_lun_virus/
│       ├── thieu_dinh_duong_npk/
│       └── la_khoe/
│
└── 09_ket_hop_da_tang/                                          # NHÓM 9: CẦU NỐI & CÔNG THỨC HỢP NHẤT XÁC SUẤT 2 TẦNG
    ├── bang_anh_xa_nhan_tang_1_va_tang_2.csv                    # 7 dòng, 7 cột
    ├── cau_hinh_cong_thuc_ket_hop_2_tang.json                   # Trọng số & công thức Log-Linear Bayesian Late Fusion
    └── bang_kiem_thu_ket_hop_xac_suat_2_tang.csv                # 3 kịch bản kiểm thử khử nhầm lẫn thực tế

10_bo_du_lieu_tong_hop_giua_ky/                                  # NHÓM 10: BỘ DỮ LIỆU TỔNG HỢP THÔ (CHƯA LÀM SẠCH) NỘP GIỮA KỲ
    ├── bang_1_tong_hop_khi_tuong_nong_hoc_dich_hai_tho.csv      # 1.046 dòng × 80 cột (gộp nguyên trạng Tầng 1 từ các nguồn)
    ├── bang_2_tong_hop_metadata_va_thong_so_anh_tang_2_tho.csv  # 560 dòng × 31 cột (metadata + thông số màu/kích thước ảnh thô)
    └── MO_TA_BO_DU_LIEU_THO_GIUA_KY.md                          # Đặc tả cột & checklist 8 bước làm sạch bằng code
```

---

## 2. Từ điển các trường dữ liệu chính (Tiếng Việt không dấu)

### 2.1. `01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv`
* `ma_tinh`: Mã định danh tỉnh (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`).
* `ten_tinh`: Tên tỉnh tiếng Việt.
* `ma_vung`: Mã vùng sinh thái (`DBSCL` hoặc `DBSH`).
* `huyen_trong_lua_dai_dien`: Cụm huyện trọng điểm lúa dùng làm tâm tọa độ.
* `vi_do`, `kinh_do`: Tọa độ trung tâm vùng chuyên canh lúa.
* `vi_do_luoi_era5`, `kinh_do_luoi_era5`: Tâm ô lưới khí tượng ERA5-Land thực tế.
* `tinh_hanh_chinh_sau_2025`: Đơn vị hành chính cấp tỉnh tương ứng sau đợt sáp nhập 2025.
* `dac_diem_sinh_thai`, `so_vu_lua_moi_nam`: Mô tả sinh thái nền và số vụ lúa/năm.

### 2.2. `02_thoi_tiet_moi_truong/nguon_open_meteo/theo_tinh/*_thoi_tiet_ngay_2019_2026.csv`
* `ngay`, `ma_tinh`, `ten_tinh`, `ma_vung`, `vi_do`, `kinh_do`
* `nhiet_do_tb_c`, `nhiet_do_cao_nhat_c`, `nhiet_do_thap_nhat_c`: Nhiệt độ không khí ở độ cao 2m (°C).
* `bien_do_nhiet_ngay_dem_c`: Chênh lệch nhiệt độ cao nhất – thấp nhất trong ngày (°C).
* `do_am_tb_phan_tram`: Độ ẩm tương đối trung bình ngày (%).
* `diem_suong_tb_c`: Nhiệt độ điểm sương trung bình (°C).
* `so_gio_am_cao_24h`: Tổng số giờ trong 24h có độ ẩm $\ge 90\%$.
* `so_gio_uot_la_ban_dem_20h_08h`: Số giờ từ 20h đêm đến 08h sáng có độ ẩm $\ge 90\%$ (đại diện thời gian ướt lá kích hoạt nấm bệnh).
* `tong_luong_mua_mm`, `luong_mua_thuc_mm`: Tổng lượng giáng thủy và lượng mưa (mm).
* `toc_do_gio_toi_da_kmh`: Tốc độ gió lớn nhất ngày ở độ cao 10m (km/h).
* `buc_xa_mat_troi_mjm2`, `so_gio_nang`: Tổng bức xạ ngắn ($MJ/m^2$) và số giờ nắng thực tế.
* `nhiet_do_dat_0_7cm_c`, `do_am_dat_0_7cm_m3m3`: Nhiệt độ đất (°C) và độ ẩm đất tầng mặt 0–7cm ($m^3/m^3$).

### 2.3. `02_thoi_tiet_moi_truong/nguon_nasa_power/theo_tinh/*_ve_tinh_nasa_ngay_2019_2026.csv`
* `ngay`, `ma_tinh`, `ten_tinh`, `ma_vung`, `vi_do`, `kinh_do`
* `nhiet_do_tb_c`, `nhiet_do_cao_nhat_c`, `nhiet_do_thap_nhat_c`, `diem_suong_c`, `do_am_tuong_doi_phan_tram`, `luong_mua_hieu_chinh_mm`, `toc_do_gio_toi_da_ms`, `buc_xa_mat_troi_mjm2`, `do_am_tang_dat_mat_ty_le`.

### 2.4. `03_lich_mua_vu/quy_tac_lich_mua_vu_52_tuan.csv`
* `ma_vung`, `tuan_trong_nam`, `thang_uoc_tinh`, `mua_vu_chinh`, `mua_vu_goi_dau`, `giai_doan_sinh_truong_pho_bien`, `la_giai_doan_chuyen_vu`, `nhom_benh_nguy_co_chinh`.

### 2.5. `04_du_lieu_cung_ky_nam_truoc/so_sanh_cung_ky_theo_tinh/*_cung_ky_nam_truoc_2020_2026.csv`
* `ma_tinh`, `ten_tinh`, `ma_vung`, `nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`
* `nhiet_do_hien_tai_c`, `nhiet_do_cung_ky_nam_truoc_c`, `chenh_lech_nhiet_do_cung_ky_c`
* `do_am_hien_tai_phan_tram`, `do_am_cung_ky_nam_truoc_phan_tram`, `chenh_lech_do_am_cung_ky_phan_tram`
* `luong_mua_hien_tai_mm`, `luong_mua_cung_ky_nam_truoc_mm`, `chenh_lech_luong_mua_cung_ky_mm`
* `gio_uot_la_dem_hien_tai`, `gio_uot_la_dem_cung_ky_nam_truoc`, `do_am_dat_hien_tai`, `do_am_dat_cung_ky_nam_truoc`.

### 2.6. `05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/nhan_benh_lua_theo_tuan_6_tinh.csv`
* `ma_ban_tin`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`, `nam`, `tuan_trong_nam`, `ma_tinh`, `ten_tinh`, `ma_vung`
* `giai_doan_lua_ghi_nhan`: Giai đoạn sinh trưởng lúa ghi nhận trong tuần tại miền đó.
* `co_bung_phat_benh`: Nhãn nhị phân (`1` = có bệnh bùng phát tại tỉnh, `0` = không ghi nhận ổ dịch bệnh).
* `nhan_benh_chinh`: Nhãn phân lớp chính (`Bac_la`, `Dao_on_co_bong`, `Dao_on_la`, `Lem_lep_hat`, `Kho_van`, `Vang_lun`, `Khong_benh`).
* `tat_ca_benh_ghi_nhan`: Toàn bộ các bệnh cùng xuất hiện tại tỉnh trong tuần (ngăn cách bởi dấu `;`).
* `du_bao_benh_tuan_toi_theo_vung`: Các bệnh được dự báo nguy cơ tăng trong tuần kế tiếp tại vùng Bắc Bộ / Nam Bộ.
* `sau_hai_di_kem`: Sâu hại xuất hiện đồng thời (`Ray_nau`, `Sau_cuon_la`...).
* `dien_tich_nhiem_ca_nuoc_ha`, `duong_dan_nguon`, `trich_doan_bang_chung`.

### 2.7. `07_giong_lua_va_canh_tac/` (Mở rộng Tầng 1 cấp thửa ruộng)
* **`danh_muc_22_giong_lua_chu_luc_vn.csv`:** `ma_giong_lua`, `ten_giong_lua`, `vung_trong_chinh`, `nhom_phan_loai`, `tg_sinh_truong_dbscl_ngay`, `tg_sinh_truong_dbsh_xuan_ngay`, `tg_sinh_truong_dbsh_mua_ngay`, `cap_nhiem_dao_on_irri_1_9`, `cap_nhiem_bac_la_irri_1_9`, `cap_nhiem_kho_van_irri_1_9`, `cap_nhiem_lem_lep_hat_irri_1_9`, `cap_nhiem_ray_nau_irri_1_9`, `gen_khang_ghi_nhan`, `ghi_chu_dich_te_dong_ruong`.
* **`quy_tac_he_so_rui_ro_canh_tac.csv`:** `nhom_yeu_to`, `ma_muc_do`, `mo_ta_nguong`, `he_so_dao_on`, `he_so_bac_la`, `he_so_kho_van`, `he_so_lem_lep_hat`, `co_che_sinh_hoc`.
* **`bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv`:** `nhom_thoi_gian_sinh_truong`, `tu_ngay_sau_sa_das`, `den_ngay_sau_sa_das`, `ma_giai_doan`, `ten_giai_doan`, `benh_nhay_cam_nhat`.

### 2.8. `08_anh_benh_lua_tang_2/danh_muc_anh_benh_lua_tang_2.csv` (Tầng 2 – Computer Vision)
* `ma_anh`, `duong_dan_tuong_doi`, `thu_muc_lop_anh` (`dao_on`, `bac_la`, `kho_van`, `dom_nau`, `vang_lun_virus`, `thieu_dinh_duong_npk`, `la_khoe`), `ma_lop_he_thong_chung`, `nhan_goc_dataset`, `chieu_rong_px`, `chieu_cao_px`, `dung_luong_byte`, `tap_chia_goi_y` (`huan_luyen`, `kiem_dinh`, `kiem_thu`), `nguon_goc_anh`.

### 2.9. `09_ket_hop_da_tang/bang_anh_xa_nhan_tang_1_va_tang_2.csv` (Cầu nối 2 tầng)
* `ma_lop_he_thong_chung`, `ma_nhan_tang_1_bang`, `ma_thu_muc_anh_tang_2`, `ten_benh_tieng_viet`, `bo_phan_chup_anh_chuan`, `lop_anh_de_nham_lan`, `cach_tang_1_khu_nham_lan`.
