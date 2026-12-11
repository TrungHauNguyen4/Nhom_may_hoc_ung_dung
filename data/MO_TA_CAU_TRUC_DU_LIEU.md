# MÔ TẢ CẤU TRÚC & TỪ ĐIỂN DỮ LIỆU DỰ ÁN DỰ BÁO SỚM ĐA NHÃN BỆNH HẠI LÚA (ĐBSCL & ĐBSH)

Toàn bộ dữ liệu trong thư mục `data/` là **100% dữ liệu dạng bảng (Tabular Data)** kèm kho văn bản gốc đối chứng phục vụ bài toán **Dự báo sớm Đa nhãn (Multi-label Early Warning) nguy cơ phát sinh 4 bệnh hại lúa chủ lực theo vùng sinh thái & đặc tính thửa ruộng**, được tổ chức liền mạch thành **9 phân vùng (`01` $\rightarrow$ `09`)** với **tên thư mục, tên file, tên cột CSV và khóa JSON chuẩn hóa bằng tiếng Việt không dấu (`snake_case`)**.

---

## 1. Sơ đồ cây thư mục `data/`

```text
data/
├── MO_TA_CAU_TRUC_DU_LIEU.md                                    # Tài liệu mô tả cấu trúc & từ điển toàn bộ kho dữ liệu
│
├── 01_vi_tri_dia_ly/                                            # NHÓM 1: TỌA ĐỘ VÙNG LÚA & ÁNH XẠ HÀNH CHÍNH 2025
│   ├── thong_tin_6_tinh_trong_lua.csv                           # 6 dòng, 11 cột (tâm vùng lúa trên lưới ERA5-Land)
│   └── anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv              # 64 dòng, 6 cột (ánh xạ huyện -> 6 tỉnh gốc trước/sau 07/2025)
│
├── 02_thoi_tiet_moi_truong/                                     # NHÓM 2: THỜI TIẾT, ĐẤT & NGƯỠNG BỆNH HỌC (2019–2026)
│   ├── nguon_open_meteo/
│   │   └── theo_tinh/                                           # 6 file riêng cho 6 tỉnh (2.891 dòng/tỉnh = 17.346 dòng, 21 cột)
│   │       ├── kien_giang_thoi_tiet_ngay_2019_2026.csv
│   │       ├── an_giang_thoi_tiet_ngay_2019_2026.csv
│   │       ├── dong_thap_thoi_tiet_ngay_2019_2026.csv
│   │       ├── thai_binh_thoi_tiet_ngay_2019_2026.csv
│   │       ├── nam_dinh_thoi_tiet_ngay_2019_2026.csv
│   │       └── hai_duong_thoi_tiet_ngay_2019_2026.csv
│   ├── nguon_nasa_power/
│   │   └── theo_tinh/                                           # 6 file riêng cho 6 tỉnh (2.891 dòng/tỉnh = 17.346 dòng, 15 cột)
│   │       └── <ma_tinh>_ve_tinh_nasa_ngay_2019_2026.csv
│   ├── tham_chieu_sinh_hoc/
│   │   └── nguong_thoi_tiet_phat_sinh_benh_lua.csv              # 5 dòng, 11 cột
│   └── thong_ke_thu_thap_thoi_tiet.json
│
├── 03_lich_mua_vu/                                              # NHÓM 3: LỊCH MÙA VỤ & 5 GIAI ĐOẠN SINH TRƯỞNG CHUẨN
│   ├── quy_tac_lich_mua_vu_52_tuan.csv                          # 104 dòng (52 tuần × 2 vùng), 9 cột (có cột giai_doan_chuan)
│   ├── giai_doan_sinh_truong_cay_lua.csv                        # 10 dòng (5 giai đoạn chuẩn × 2 vùng), 5 cột
│   └── bao_cao_tien_do_san_xuat_vfa/
│       ├── danh_muc_bao_cao_tien_do_vfa.csv                     # 18 dòng, 6 cột
│       └── toan_van_bao_cao_tien_do_vfa.json
│
├── 04_du_lieu_cung_ky_nam_truoc/                                # NHÓM 4: CHUỖI TUẦN & THỜI TIẾT CÙNG KỲ NĂM TRƯỚC [W-1, W, W+1]
│   ├── tong_hop_tuan_theo_tinh/                                 # 6 file riêng (413 tuần/tỉnh = 2.478 dòng, 18 cột)
│   │   └── <ma_tinh>_thoi_tiet_tuan_2019_2026.csv
│   └── so_sanh_cung_ky_theo_tinh/                               # 6 file riêng (361 tuần/tỉnh từ 2020–2026 = 2.166 dòng, 19 cột)
│       └── <ma_tinh>_cung_ky_nam_truoc_2020_2026.csv
│
├── 05_nhan_dich_hai_lua/                                        # NHÓM 5: NHÃN DỊCH HẠI LÚA ĐA NHÃN ĐA NGUỒN TẠI VIỆT NAM
│   ├── nguon_thu_thap_goc/                                      # Lưu trữ tách biệt 5 nguồn gốc để đảm bảo tái lập 100%
│   │   ├── 01_cuc_bvtv_ppd/
│   │   │   ├── danh_muc_van_ban_cuc_bvtv.csv                    # 16 dòng, 6 cột
│   │   │   ├── toan_van_van_ban_cuc_bvtv.json
│   │   │   └── tai_lieu_dinh_kem/                               # 4 file PDF/DOC công điện & lưu ý phòng trừ đạo ôn, IPM
│   │   ├── 02_hiep_hoi_luong_thuc_vfa/
│   │   │   ├── danh_muc_168_ban_tin_svgh_tuan.csv               # 168 dòng, 9 cột
│   │   │   └── toan_van_168_ban_tin_svgh_tuan.json              # Toàn văn 168 bản tin tuần quốc gia (100% đạt kiểm định khối bệnh)
│   │   ├── 03_khuyen_nong_quoc_gia/
│   │   │   └── danh_muc_bai_viet_khuyen_nong.csv                # 8 dòng, 5 cột
│   │   ├── 04_bao_nong_nghiep/
│   │   │   ├── danh_muc_97_bai_bao_benh_lua.csv                 # 97 dòng, 5 cột
│   │   │   └── toan_van_97_bai_bao_benh_lua.json
│   │   └── 05_bo_sung_mien_bac_dbsh/                            # Nguồn bổ sung chuyên sâu cho 3 tỉnh ĐBSH (Q3)
│   │       ├── danh_muc_bo_sung_mien_bac_dbsh.csv               # 89 dòng, 6 cột (Chi cục Hải Phòng mới, Sở NN&MT Hưng Yên/Ninh Bình...)
│   │       └── toan_van_bo_sung_mien_bac_dbsh.json
│   └── bang_nhan_benh_da_boc_tach/                              # Bảng nhãn cấu trúc đa nhãn cho 6 tỉnh (chưa trộn thời tiết)
│       ├── nhan_benh_lua_theo_tuan_6_tinh.csv                   # 1.008 dòng × 24 cột (co_dao_on: 288, co_bac_la: 401, co_kho_van: 89, co_lem_lep: 425)
│       └── su_kien_benh_lua_tu_bao_chi_6_tinh.csv               # 52 dòng × 20 cột (36 bản ghi ĐBSH + 16 ĐBSCL; gồm 10 thông báo Chi cục tỉnh)
│
├── 06_du_lieu_quoc_te_doi_chieu/                                # NHÓM 6: BỘ DỮ LIỆU MỞ QUỐC TẾ ĐỐI CHIẾU (ZENODO)
│   ├── zenodo_21972083_dich_hai_tuan_philippines/
│   │   ├── du_lieu_thoi_tiet_va_dich_hai_366_tuan.csv           # 366 dòng, 18 cột
│   │   ├── tat_ca_nhan_nhi_phan_366_tuan.csv                    # 366 dòng, 6 cột
│   │   ├── bang_tom_tat_nguong_phan_loai.csv                    # 4 dòng, 7 cột
│   │   └── nhan_nhi_phan_*, tom_tat_lop_*, thong_tin_*.json
│   ├── zenodo_10399258_he_thong_giam_sat_dich_hai/
│   └── zenodo_7000146_thoi_tiet_va_dich_hai_bangladesh/
│
├── 07_giong_lua_va_canh_tac/                                    # NHÓM 7: GIỐNG LÚA, NGÀY GIEO SẠ (DAS) & CANH TÁC HẬU XỬ LÝ
│   ├── danh_muc_22_giong_lua_chu_luc_vn.csv                     # 22 dòng, 14 cột (thang nhiễm IRRI 1–9 & gen kháng)
│   ├── quy_tac_he_so_rui_ro_canh_tac.csv                        # 11 dòng, 8 cột (mật độ sạ, đạm N, nước, thuốc BVTV)
│   └── bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv         # 15 dòng, 6 cột (đồng bộ đúng 5 mã giai đoạn chuẩn Ma..Chin)
│
├── 08_bo_du_lieu_tong_hop_giua_ky/                              # NHÓM 8: BỘ DỮ LIỆU BẢNG THỐNG NHẤT DẠNG THÔ ĐA NHÃN
│   ├── bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv              # 1.060 dòng × 98 cột (1.008 dòng VFA + 52 dòng Chi cục tỉnh & báo chí)
│   ├── MO_TA_BO_DU_LIEU_THO_GIUA_KY.md                          # Đặc tả 7 khối cột & checklist 7 bước làm sạch bằng code
│   └── GIAI_THICH_CHI_TIET_CAC_COT_TIENG_VIET.md                # Từ điển giải thích chi tiết đủ 98 cột bằng tiếng Việt có dấu
│
└── 09_du_lieu_sach_huan_luyen/                                  # NHÓM 9: BỘ DỮ LIỆU SẠCH ĐA NHÃN & PIPELINE (XUẤT TỪ NOTEBOOK P1)
    ├── du_lieu_sach_day_du.csv                                  # 931 dòng × 54 cột (601 dòng tin cậy 'cao' + 330 dòng 'thap', 0% ô trống)
    ├── X_train.csv / X_test.csv                                 # 479 × 60 (Train) / 122 × 60 (Test) đã OneHotEncoder (chưa scale)
    ├── X_train_scaled.csv / X_test_scaled.csv                   # 479 × 60 / 122 × 60 đã StandardScaler + OneHotEncoder + VarianceThreshold
    ├── y_train.csv / y_test.csv                                 # 479 × 4 / 122 × 4 (4 nhãn nhị phân: co_dao_on, co_bac_la, co_kho_van, co_lem_lep)
    ├── bo_tien_xu_ly_pipeline.joblib                            # Đóng gói pipeline_scaled & pipeline_unscaled (chỉ fit trên X_train)
    └── cau_hinh_dac_trung_va_chia_tap.json                      # Danh sách cột cho 3 cấu hình Ablation (C0, C1, C2) & mốc cắt (2024, W26)
```

---

## 2. Từ điển các trường dữ liệu chính theo từng phân hệ

### 2.1. `01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv` & `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv`
* `ma_tinh`: Mã định danh 6 tỉnh gốc (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`).
* `ten_tinh`, `ma_vung` (`DBSCL` / `DBSH`), `huyen_trong_lua_dai_dien`, `vi_do`, `kinh_do`, `vi_do_luoi_era5`, `kinh_do_luoi_era5`, `tinh_hanh_chinh_sau_2025`, `dac_diem_sinh_thai`, `so_vu_lua_moi_nam`.
* Bảng ánh xạ 64 huyện gồm: `ten_huyen`, `tu_khoa_tim_kiem`, `ma_tinh`, `ten_tinh_goc`, `ma_vung`, `ten_tinh_sau_2025` (khi khớp tự động loại trừ các từ khóa huyện trùng tên liên tỉnh như *Châu Thành, Tam Nông, Phú Tân...*).

### 2.2. `02_thoi_tiet_moi_truong/nguon_open_meteo/theo_tinh/*_thoi_tiet_ngay_2019_2026.csv` (`21` cột)
* `ngay`, `ma_tinh`, `ten_tinh`, `ma_vung`, `vi_do`, `kinh_do`.
* `nhiet_do_tb_c`, `nhiet_do_cao_nhat_c`, `nhiet_do_thap_nhat_c`, `bien_do_nhiet_ngay_dem_c`.
* `do_am_tb_phan_tram`, `diem_suong_tb_c`, `so_gio_am_cao_24h` ($\text{RH} \ge 90\%$), `so_gio_uot_la_ban_dem_20h_08h` ($\text{RH} \ge 90\%$ khung `20h–08h`, công thức đồng bộ trong `src/tinh_dac_trung.py`).
* `tong_luong_mua_mm`, `luong_mua_thuc_mm`, `toc_do_gio_toi_da_kmh`, `buc_xa_mat_troi_mjm2`, `so_gio_nang`, `nhiet_do_dat_0_7cm_c`, `do_am_dat_0_7cm_m3m3`.

### 2.3. `02_thoi_tiet_moi_truong/nguon_nasa_power/theo_tinh/*_ve_tinh_nasa_ngay_2019_2026.csv` (`15` cột)
* `ngay`, `ma_tinh`, `ten_tinh`, `ma_vung`, `vi_do`, `kinh_do`.
* `nhiet_do_tb_c`, `nhiet_do_cao_nhat_c`, `nhiet_do_thap_nhat_c`, `diem_suong_c`, `do_am_tuong_doi_phan_tram`, `luong_mua_hieu_chinh_mm`, `toc_do_gio_toi_da_ms`, `buc_xa_mat_troi_mjm2`, `do_am_tang_dat_mat_ty_le`.

### 2.4. `03_lich_mua_vu/quy_tac_lich_mua_vu_52_tuan.csv` (`104 dòng × 9 cột`)
* `ma_vung`, `tuan_trong_nam`, `thang_uoc_tinh`, `mua_vu_chinh`, `mua_vu_goi_dau`, `giai_doan_sinh_truong_pho_bien`.
* **`giai_doan_chuan`**: Cột chuẩn hóa trực tiếp về đúng **5 giai đoạn sinh trưởng** `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` (tuần nghỉ đông ĐBSH giữ `'Nghi_dong'` để lọc ở P1) theo quy tắc chia khoảng liên tiếp **Q2 & R1**.
* `la_giai_doan_chuyen_vu`, `nhom_benh_nguy_co_chinh`.

### 2.5. `04_du_lieu_cung_ky_nam_truoc/so_sanh_cung_ky_theo_tinh/*_cung_ky_nam_truoc_2020_2026.csv` (`19` cột)
* `ma_tinh`, `ten_tinh`, `ma_vung`, `nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`.
* Cặp giá trị hiện tại, cùng kỳ năm trước (trung bình cửa sổ `[W-1, W, W+1]` năm `T-1`) và độ lệch cho: nhiệt độ (`*_c`), độ ẩm (`*_phan_tram`), lượng mưa (`*_mm`), giờ ướt lá đêm và độ ẩm đất.

### 2.6. `05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/`
* **`nhan_benh_lua_theo_tuan_6_tinh.csv` (`1.008 dòng × 24 cột`):**
  * Khóa tuần-tỉnh: `ma_ban_tin`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`, `nam`, `tuan_trong_nam`, `ma_tinh`, `ten_tinh`, `ma_vung`.
  * **4 cờ nhãn mục tiêu đa nhãn (`0/1`):** `co_dao_on` (`288` dương tính, gộp Đạo ôn lá & Đạo ôn cổ bông), `co_bac_la` (`401`), `co_kho_van` (`89`), `co_lem_lep` (`425`). Tổng cộng `528` dòng có $\ge 1$ bệnh và `480` dòng cả 4 cờ `= 0`.
  * Siêu dữ liệu truy vết & kiểm chứng: `nguon_nhan` (`vfa`), `do_tin_cay_nhan` (`cao`: `582` dòng gồm `504` ĐBSCL + `78` ĐBSH có bệnh; `thap`: `426` dòng ĐBSH không nhắc tên tỉnh), `phien_ban_regex` (`v2.0_multilabel_2026_12`), `giai_doan_lua_ghi_nhan` (tham khảo R6), cùng các cột văn bản đối chứng gốc.
* **`su_kien_benh_lua_tu_bao_chi_6_tinh.csv` (`52 dòng × 20 cột`):**
  * Trích xuất từ kho Báo Nông nghiệp, Cục TT&BVTV và `89` văn bản bổ sung miền Bắc (`05_bo_sung_mien_bac_dbsh/`), đóng góp `36` bản ghi tin cậy cao cho 3 tỉnh ĐBSH (gồm `10` thông báo từ Chi cục TT&BVTV tỉnh — trong đó có `5` bản ghi xác thực âm tính — và `26` bản ghi báo chí) cùng `16` bản ghi cho ĐBSCL.

### 2.7. `07_giong_lua_va_canh_tac/` (Phục vụ Tầng Hậu xử lý Quy tắc Nông học)
* **`danh_muc_22_giong_lua_chu_luc_vn.csv` (`22 dòng × 14 cột`):** Thang nhiễm IRRI 1–9 cho Đạo ôn, Bạc lá, Khô vằn, Lem lép hạt, Rầy nâu và ghi chú gen kháng của 22 giống lúa chủ lực ĐBSCL & ĐBSH.
* **`quy_tac_he_so_rui_ro_canh_tac.csv` (`11 dòng × 8 cột`):** Hệ số điều chỉnh theo mật độ gieo sạ, mức phân đạm N, chế độ nước mặt ruộng và lịch sử phun thuốc BVTV.
* **`bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv` (`15 dòng × 6 cột`):** Nội suy từ Số ngày sau sạ/cấy (`DAS`) về đúng **5 mã giai đoạn chuẩn** (`Ma`, `De_nhanh`, `Lam_dong`, `Tro`, `Chin`) qua hàm `noi_suy_giai_doan_tu_das` trong `src/tinh_dac_trung.py`.

### 2.8. `08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`
* Bảng tổng hợp thô duy nhất (`1.060 dòng × 98 cột`). Xem giải thích đầy đủ 100% các cột bằng tiếng Việt có dấu tại [`08_bo_du_lieu_tong_hop_giua_ky/GIAI_THICH_CHI_TIET_CAC_COT_TIENG_VIET.md`](08_bo_du_lieu_tong_hop_giua_ky/GIAI_THICH_CHI_TIET_CAC_COT_TIENG_VIET.md).

### 2.9. `09_du_lieu_sach_huan_luyen/` (`9` tệp đầu ra chuẩn hóa từ `Notebook P1`)
* **`du_lieu_sach_day_du.csv` (`931 dòng × 54 cột`):** Gồm `7` cột quản lý (`nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`, `ma_vung`, `nguon_nhan`, `do_tin_cay_nhan`), `43` đặc trưng gốc sạch và `4` cột nhãn bệnh nhị phân (`0%` ô trống).
* **`X_train.csv` / `X_test.csv` và `X_train_scaled.csv` / `X_test_scaled.csv` (`479 × 60` và `122 × 60`):** Ma trận đặc trưng trên tập nhãn tin cậy cao (`601` dòng, cắt tại `2024-W26`) xuất từ `sklearn.Pipeline` chỉ `fit` trên Train (`0` cột phương sai bằng 0).
* **`y_train.csv` / `y_test.csv` (`479 × 4` và `122 × 4`):** 4 cột nhãn nhị phân `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep` (cả 4 bệnh đều hiện diện trên cả Train và Test).
* **`bo_tien_xu_ly_pipeline.joblib` & `cau_hinh_dac_trung_va_chia_tap.json`:** Đối tượng `Pipeline` đóng gói sẵn và cấu hình cột cho 3 kịch bản thực nghiệm Ablation (`C0`, `C1`, `C2`) ở giai đoạn huấn luyện mô hình (`Notebook P2`).
