# TÀI LIỆU KỸ THUẬT 07: QUÁ TRÌNH LÀM SẠCH ĐA NHÃN, ĐÓNG GÓI PIPELINE & HƯỚNG ĐI TIẾP THEO

Tài liệu này ghi lại chi tiết toàn bộ quá trình **chuẩn bị, phân tích khám phá (EDA), làm sạch dữ liệu đa nhãn và đóng gói `sklearn.Pipeline`** sau thẩm định bằng ngôn ngữ **tiếng Việt rõ ràng, dễ hiểu**, giúp tất cả thành viên trong nhóm nắm chắc: **từng thuật ngữ có nghĩa là gì, code nằm ở đâu, 23 ô trong Notebook P1 làm gì, ý nghĩa 9 tệp dữ liệu sạch đầu ra và kế hoạch thực nghiệm cho giai đoạn huấn luyện mô hình tiếp theo (`Notebook P2`)**.

---

## 1. Giải thích Các Thuật ngữ Kỹ thuật Sang Tiếng Việt Dễ hiểu

| Thuật ngữ trong code / báo cáo | Hiểu đơn giản bằng Tiếng Việt |
| :--- | :--- |
| **Phân lớp Đa nhãn (`Multi-label Classification`)** | **Dự báo nhiều bệnh cùng lúc:** Trong một tuần, một tỉnh có thể vừa bị *Bạc lá* vừa bị *Lem lép hạt* (`80,7%` tuần có bệnh là đồng nhiễm $\ge 2$ bệnh). Thay vì bắt máy chỉ được chọn 1 bệnh, ta tạo 4 cột đáp án `0/1` riêng cho 4 bệnh để mỗi bệnh có một xác suất nguy cơ độc lập. |
| **Hợp nhất bằng phép `OR` (`Logical OR Aggregation`)** | **Gộp tin không bỏ sót bệnh:** Khi cùng 1 tỉnh trong cùng 1 tuần vừa có bản tin VFA vừa có thông báo của Chi cục tỉnh/báo chí, bệnh nào được **ít nhất một nguồn** ghi nhận (`1`) thì gộp lại thành `1` (`max`), đồng thời ghi lại tên cả hai nguồn vào cột `nguon_nhan`. |
| **Độ lệch đưa tin (`Reporting Bias`) & `do_tin_cay_nhan`** | **Không nhắc tên chưa chắc là không có bệnh:** Bản tin VFA tập trung vào vựa lúa xuất khẩu ĐBSCL nên nhiều tuần ít nhắc tên tỉnh miền Bắc. Các tuần ĐBSH chỉ có bản tin VFA không nhắc tên tỉnh được đánh dấu `do_tin_cay_nhan = 'thap'` (`330` dòng), tách riêng khỏi `601` dòng xác thực `do_tin_cay_nhan = 'cao'` dùng để huấn luyện chính. |
| **Rò rỉ dữ liệu (`Data Leakage`)** | **Cho mô hình "nhìn trộm đáp án":** Ví dụ giữ cột `diện tích nhiễm (ha)`, giữ `thời tiết trong tuần đang xét`, lấy chữ tiếng Việt viết thường/viết hoa từ bản tin làm giai đoạn lúa, hoặc mã hóa `One-Hot` trên toàn bộ bảng trước khi chia Train/Test. Mọi lỗ hổng rò rỉ này đều đã được khóa chặt bằng code và `assert`. |
| **Đa cộng tuyến (`Multicollinearity`)** | **Các cột lặp lại cùng một thông tin:** Ví dụ nhiệt độ của Open-Meteo và vệ tinh NASA giống nhau `87%–99%`, hoặc `vi_do, kinh_do, ma_vung` suy ra 100% từ `ma_tinh`, hoặc `cap_nhiem_*` chỉ có 1 con số cố định cho cả vùng. Cần loại bỏ để mô hình gọn và không học lệch. |
| **Mã hóa chu kỳ `sin / cos` (`Cyclical Encoding`)** | **Nối liền cuối năm với đầu năm:** Nếu để số tuần `1..52` thông thường, máy tính tưởng tuần `52` (cuối tháng 12) cách rất xa tuần `1` (đầu tháng 1). Đổi sang tọa độ vòng tròn `sin, cos` giúp tuần `52` nằm sát ngay cạnh tuần `1`. |
| **`sklearn.Pipeline` & `ColumnTransformer`** | **Dây chuyền tiền xử lý khép kín:** Đóng gói bước đổi chữ sang số (`OneHotEncoder`), chuẩn hóa thang đo (`StandardScaler`) và lọc cột hằng số (`VarianceThreshold`) vào chung một đối tượng `.joblib`, **chỉ học quy tắc từ tập `X_train`** rồi áp dụng sang `X_test` và App thực tế mà không bao giờ bị lệch cột. |
| **Chia tập theo thời gian (`Temporal Split`)** | **Lấy quá khứ để dạy, lấy tương lai để thi:** Cắt theo mốc thời gian `(Năm 2024, Tuần 26)` trên tập tin cậy cao: ~80% dữ liệu trước mốc đó (`479` dòng) làm tập `Train`, ~20% từ mốc đó trở về sau (`122` dòng) làm tập `Test`. |
| **Thực nghiệm Cắt bỏ (`Ablation C0 / C1 / C2`)** | **Thử bỏ biến vị trí để kiểm tra mô hình học thật hay học vẹt:** So sánh mô hình chỉ có tên tỉnh/mùa vụ (`C0`), mô hình đầy đủ (`C1`) và mô hình bỏ tên tỉnh chỉ giữ thời tiết – sinh học (`C2`) bằng chỉ số **PR-AUC** để chứng minh thời tiết thực sự quyết định dự báo. |

---

## 2. Cấu trúc Thư mục & Các Tệp Mã nguồn / Dữ liệu Chuẩn hóa

```text
Nhom_may_hoc_ung_dung/
├── requirements.txt                                            # Danh sách thư viện Python đồng bộ cho cả nhóm
├── BAO_CAO_GIUA_KY.md / BAO_CAO_GIUA_KY.docx                   # Báo cáo giữa kỳ chính thức (phiên bản Đa nhãn sau thẩm định)
├── DanhGia_ThamDinh.md                                         # Biên bản thẩm định kỹ thuật & toàn bộ quyết định Q1–Q6, R1–R6
├── src/
│   ├── __init__.py
│   └── tinh_dac_trung.py                                       # Module dùng chung tính giờ ướt lá, cửa sổ 7/14 ngày, sin/cos, DAS -> 5 pha
├── scripts/
│   ├── 01_tao_vi_tri_dia_ly_va_lich_mua_vu.py                  # Tọa độ 6 tỉnh, 64 huyện 2025 & lịch 52 tuần có cột giai_doan_chuan (5 pha)
│   ├── 02_keo_thoi_tiet_va_tinh_cung_ky.py                     # Kéo 17.346 dòng Open-Meteo, 17.346 dòng NASA & 2.166 dòng cùng kỳ W±1
│   ├── 03_tai_du_lieu_quoc_te_zenodo.py                        # Tải 3 bộ dữ liệu quốc tế đối chiếu từ Zenodo API
│   ├── 04_thu_thap_ban_tin_dich_hai_viet_nam.py                # Bóc tách Đa nhãn 168 bản tin VFA (1.008 dòng) + 89 văn bản ĐBSH (52 sự kiện)
│   ├── 05_tao_du_lieu_giong_lua_va_canh_tac.py                 # 22 giống lúa IRRI 1–9, 15 mốc DAS 5 pha chuẩn & 11 hệ số canh tác
│   └── 06_tong_hop_bo_du_lieu_tho_giua_ky.py                   # Ghép nối file thô 1.060 × 98 cột (tính 4 cờ bệnh cùng kỳ cung_ky_co_*)
├── notebooks/
│   └── P1_Chuanbi_dulieu_benh_lua.ipynb                        # Notebook 23 ô: EDA Đa nhãn, 7 bước làm sạch, kiểm chứng R6 & sklearn.Pipeline
└── data/
    ├── 01_vi_tri_dia_ly/ ... 07_giong_lua_va_canh_tac/         # 7 phân vùng dữ liệu nguồn gốc độc lập
    ├── 08_bo_du_lieu_tong_hop_giua_ky/                         # File tổng hợp thô đầu vào (1.060 dòng × 98 cột) + Từ điển 98 cột
    └── 09_du_lieu_sach_huan_luyen/                             # THƯ MỤC DỮ LIỆU SẠCH ĐẦU RA (9 TỆP CHUẨN HÓA)
        ├── du_lieu_sach_day_du.csv                             # 931 dòng × 54 cột (601 dòng tin cậy 'cao' + 330 dòng 'thap', 0 ô trống)
        ├── X_train.csv / X_test.csv                            # 479 × 60 (Train) / 122 × 60 (Test) đã OneHotEncoder (chưa scale)
        ├── X_train_scaled.csv / X_test_scaled.csv              # 479 × 60 / 122 × 60 đã qua StandardScaler + OneHotEncoder + VarianceThreshold
        ├── y_train.csv / y_test.csv                            # 479 × 4 / 122 × 4 (4 nhãn nhị phân: co_dao_on, co_bac_la, co_kho_van, co_lem_lep)
        ├── bo_tien_xu_ly_pipeline.joblib                       # Đối tượng Pipeline đóng gói sẵn (chỉ fit trên X_train)
        └── cau_hinh_dac_trung_va_chia_tap.json                 # Cấu hình cột cho 3 kịch bản Ablation (C0, C1, C2) & mốc cắt (2024, W26)
```

---

## 3. Giải thích Chi tiết Từng Ô Code trong `notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb` (`23` Ô)

Toàn bộ quy trình làm sạch nằm trong [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](../notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb) gồm **23 ô** (`5` ô tiêu đề Markdown và `18` ô Code thực thi). Dưới đây là giải thích rõ ràng từng khối lệnh:

### Phần A: Khởi tạo Môi trường, Nạp Dữ liệu & Chẩn đoán Sơ bộ (Ô 1 – Ô 7)

* **Ô 3 (Code — Nạp thư viện, định vị thư mục dự án & kết nối `src/tinh_dac_trung.py`):**
  ```python
  cwd = Path.cwd().resolve()
  PROJECT_ROOT = next((p for p in [cwd, *cwd.parents] if (p / 'data').exists()), None)
  if str(PROJECT_ROOT) not in sys.path:
      sys.path.insert(0, str(PROJECT_ROOT))

  from src.tinh_dac_trung import (
      BON_NHAN_BENH, NAM_GIAI_DOAN_CHUAN,
      chuan_hoa_giai_doan_van_ban_tham_khao, ma_hoa_chu_ky_thoi_gian,
  )
  ```
  *Tác dụng:* Tự động dò ngược cây thư mục để tìm nơi chứa `data/`, giúp bất kỳ thành viên nào clone dự án về ổ đĩa bất kỳ đều chạy được ngay mà không cần sửa đường dẫn; đồng thời nạp các hằng số và hàm tính đặc trưng dùng chung từ `src/tinh_dac_trung.py`.

* **Ô 4, 5, 6 (Code — Đọc file thô `1.060 × 98` & kiểm tra cấu trúc):**
  Đọc `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`, hiển thị 5 dòng đầu (`head(5)`), kiểm tra kiểu dữ liệu 98 cột (`info()`) và thống kê trung bình, độ lệch chuẩn, tứ phân vị (`describe()`).

* **Ô 7 (Code — Chẩn đoán 5 vấn đề tự nhiên của dữ liệu thô):**
  * Kiểm tra các cột có ô trống (`NaN`): phát hiện `15` dòng sự kiện trước năm 2019 thiếu thời tiết (do ERA5 kéo từ `01/2019`), `263` dòng đầu chuỗi trống 4 cột `cung_ky_co_*` (đã gắn cờ `cung_ky_khong_co_du_lieu = 1`), `866` ô trống ở `mua_vu_goi_dau` (tuần không gối vụ).
  * Kiểm tra trùng khóa `(ma_tinh, nam, tuan_trong_nam)`: `0` dòng trùng hoàn toàn nhưng có **`26` dòng trùng khóa tuần-tỉnh** giữa bản tin VFA và nguồn Chi cục tỉnh / báo chí.
  * Thống kê phân bố năm (`19` dòng lịch sử rời rạc `2010–2020` và `1.041` dòng liên tục `2021–2026`), mùa vụ (`88` dòng `Nghi_dong`), bảng chéo `ma_vung × nguon_nhan × do_tin_cay_nhan`, và chứng minh **`455 / 575` dòng có bệnh (`79,1%`) ghi nhận đồng thời từ 2 đến 4 bệnh**.

---

### Phần B: Trực quan hóa EDA Đa nhãn & Kiểm chứng Đa cộng tuyến (Ô 8 – Ô 13)

* **Ô 9 (Biểu đồ B1 — `Heatmap Pearson` Open-Meteo vs. NASA POWER):** Tính ma trận tương quan giữa các biến 14 ngày của Open-Meteo và vệ tinh NASA POWER, thu được hệ số tương quan **`r = 0.87 – 0.99`** trên nhiệt độ, độ ẩm, bức xạ $\rightarrow$ làm bằng chứng trực quan để loại bỏ các cột `nasa_*` bị trùng lặp thông tin.
* **Ô 10 (Biểu đồ B2 — Tần suất 4 bệnh theo vùng & Mức độ đồng nhiễm):** Vẽ biểu đồ cột đôi so sánh số ca dương tính của `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep` tại ĐBSCL và ĐBSH trên tập nhãn tin cậy cao, cùng biểu đồ cột đếm số bệnh xuất hiện cùng lúc (`0, 1, 2, 3, 4` bệnh).
* **Ô 11 (Biểu đồ B3 — `Box Plot 2×2` theo cơ chế sinh học 14 ngày):** Đối chiếu nhóm Không bệnh (`0`) và Có bệnh (`1`) cho từng cặp đặc trưng tiêu biểu: *Đạo ôn – tổng giờ ướt lá ban đêm*, *Bạc lá – tổng lượng mưa 14 ngày*, *Khô vằn – nhiệt độ trung bình 14 ngày*, *Lem lép hạt – độ ẩm trung bình 14 ngày*.
* **Ô 12 (Biểu đồ B4 — `Histogram + KDE 2×3`):** Vẽ phân phối tần suất kèm đường mật độ cho 6 biến khí tượng 14 ngày quan trọng nhất (thấy rõ lượng mưa và gió cực đại có phân phối lệch phải tự nhiên do các đợt mưa bão).
* **Ô 13 (Biểu đồ B5 — `Pairplot` 5 biến khí tượng):** Vẽ đồ thị phân tán từng cặp biến tô màu theo 3 mức (*Không bệnh*, *Đơn bệnh*, *Đồng nhiễm $\ge 2$*), đặt tên nhãn trục gọn 2 dòng để biểu đồ sạch đẹp không đè chữ.

---

### Phần C: Pipeline 7 Bước Làm sạch Bằng Code Kèm Kiểm chứng `assert` (Ô 14 – Ô 20)

* **Ô 15 (Bước 1 & Bước 2 — Lọc khung thời gian & Bỏ tuần nghỉ đông):**
  * Bước 1: `df_step1 = df_raw[df_raw['nam'] >= 2021].copy()` $\rightarrow$ từ `1.060` còn **`1.041` dòng** (loại `19` bản ghi báo chí lịch sử rời rạc trước 2021).
  * Bước 2: `df_step2 = df_step1[df_step1['mua_vu_chinh'] != 'Nghi_dong'].copy()` $\rightarrow$ từ `1.041` còn **`954` dòng** (loại `87` dòng mùa đông miền Bắc không trồng lúa).

* **Ô 16 (Bước 3 — Hợp nhất dòng trùng khóa `(ma_tinh, nam, tuan_trong_nam)` bằng phép `OR`):**
  ```python
  # Sắp xếp bản ghi VFA lên trước để giữ mốc đầu tuần chuẩn, lấy max (phép OR) trên 4 cờ bệnh
  agg_rules[col] = 'max'  # cho co_dao_on, co_bac_la, co_kho_van, co_lem_lep
  # Nối danh sách nguồn (ví dụ 'bao_chi;vfa', 'chi_cuc_tinh;vfa') và nâng do_tin_cay_nhan = 'cao' nếu có nguồn cao
  df_clean = df_step2.groupby(['ma_tinh', 'nam', 'tuan_trong_nam'], as_index=False, sort=True).agg(agg_rules)
  ```
  *Kết quả:* Từ `954` dòng hợp nhất thành **`931` dòng duy nhất** (`500` dòng ĐBSCL tin cậy `'cao'`, `101` dòng ĐBSH tin cậy `'cao'`, `330` dòng ĐBSH tin cậy `'thap'`).

* **Ô 17 (Bước 4 — Chuẩn hóa đúng 5 giai đoạn lúa & Kiểm định tỉ lệ khớp thực nghiệm R6):**
  * Gán `df_clean['giai_doan_lua'] = df_clean['giai_doan_chuan']` và kiểm chứng bằng `assert` chỉ có đúng **5 giá trị chuẩn**: `De_nhanh` (227), `Lam_dong` (206), `Tro` (201), `Chin` (171), `Ma` (126).
  * Đo tỉ lệ khớp giữa lịch mùa vụ 52 tuần và giai đoạn có diện tích lớn nhất trong bản tin VFA (`916` dòng có số liệu): tại **ĐBSH** khớp chính xác **`55,8%`** và khớp trong $\pm 1$ pha liền kề đạt **`93,3%`**; tại **ĐBSCL** khớp chính xác **`36,2%`** và trong $\pm 1$ pha liền kề đạt **`71,6%`** (phù hợp thực tế mục Nam Bộ của VFA gộp chung 13 tỉnh xuống giống lệch nhau 3–4 tuần).

* **Ô 18 (Bước 5 — Điền khuyết có kiểm soát theo quy tắc R5):**
  * Điền `'Khong_goi_vu'` cho các tuần không gối vụ ở cột `mua_vu_goi_dau`.
  * Điền `0` cho 4 cột `cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep` ở **`208` dòng đầu chuỗi** chưa có lịch sử năm trước và giữ nguyên cờ **`cung_ky_khong_co_du_lieu = 1`** (`723` dòng đã có lịch sử mang cờ `= 0`).

* **Ô 19 (Bước 6 — Mã hóa lượng giác `sin / cos` cho tuần và tháng):**
  Gọi hàm `ma_hoa_chu_ky_thoi_gian(w, m)` từ `src/tinh_dac_trung.py` tạo 4 cột `tuan_sin`, `tuan_cos`, `thang_sin`, `thang_cos`.

* **Ô 20 (Bước 7 — Chốt `43` đặc trưng gốc sạch & Kiểm tra `assert` chống rò rỉ):**
  Giữ lại đúng **`43` cột đặc trưng đầu vào** (`4` cột phân loại `CAT_COLS` + `6` cờ nhị phân `BIN_COLS` + `4` cột chu kỳ `CYC_COLS` + `29` biến khí tượng `NUM_WEATHER_COLS`), loại bỏ hoàn toàn các cột văn bản hậu nghiệm, `om_tuan_*`, `nasa_*`, `cap_nhiem_*` và `vi_do, kinh_do, ma_vung, so_vu_lua_moi_nam`; kiểm tra `assert null_in_clean == 0`.

---

### Phần D: Chia Tập Thời gian (`Temporal Split`), Đóng gói `sklearn.Pipeline` & Xuất 9 Tệp Sạch (Ô 21 – Ô 23)

* **Ô 22 (Xuất bảng tổng thể `931 × 54` & Chia Temporal Split trên tập tin cậy cao `601` dòng):**
  * Lưu `du_lieu_sach_day_du.csv` (`931 dòng × 54 cột`, gồm cả `'cao'` và `'thap'`).
  * Lọc `601` dòng `do_tin_cay_nhan == 'cao'`, cắt theo ranh giới tuần tại **`(Năm 2024, Tuần 26)`** để không xé lẻ các tỉnh trong cùng một tuần:
    * **Tập Train:** **`479` dòng (`79,7%`)** — từ `(2021, W13)` đến `(2024, W25)`. Số ca dương tính: `co_dao_on = 219`, `co_bac_la = 342`, `co_kho_van = 96`, `co_lem_lep = 352`.
    * **Tập Test:** **`122` dòng (`20,3%`)** — từ `(2024, W26)` đến `(2026, W41)`. Số ca dương tính: `co_dao_on = 83`, `co_lem_lep = 72`, `co_bac_la = 67`, **`co_kho_van = 7`** *(cả 4 bệnh đều có mẫu kiểm thử thực tế, vượt qua chốt `assert (y_test.sum() > 0).all()`)*.

* **Ô 23 (Đóng gói `sklearn.Pipeline` chỉ `fit` trên `X_train_raw` & Xuất toàn bộ tệp chuẩn hóa):**
  ```python
  ct_scaled = ColumnTransformer(
      transformers=[
          ('num', StandardScaler(), NUM_WEATHER_COLS),
          ('cyc_bin', 'passthrough', CYC_COLS + BIN_COLS),
          ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CAT_COLS),
      ],
      verbose_feature_names_out=False,
  )
  pipeline_scaled = Pipeline([
      ('bien_doi_cot', ct_scaled),
      ('loc_phuong_sai_0', VarianceThreshold(threshold=0.0)),
  ])
  # Chỉ fit trên X_train_raw để triệt tiêu 100% rò rỉ dữ liệu tập Test!
  X_tr_scaled_arr = pipeline_scaled.fit_transform(X_train_raw)
  X_te_scaled_arr = pipeline_scaled.transform(X_test_raw)
  ```
  *Kết quả:* Sinh ra đúng **`60` cột đặc trưng số** (`0` cột phương sai bằng `0`, `0` ô `NaN`), lưu đồng bộ 9 tệp vào `data/09_du_lieu_sach_huan_luyen/`.

---

## 4. Hướng đi Tiếp theo ở Giai đoạn Huấn luyện Mô hình & Triển khai (`Phần 2 của Đồ án`)

Với bộ dữ liệu sạch đa nhãn và `Pipeline` đã vượt qua toàn bộ chốt thẩm định trong `data/09_du_lieu_sach_huan_luyen/`, nhóm đã sẵn sàng triển khai **4 bước tiếp theo** (chưa thực hiện ở phạm vi giữa kỳ):

### Bước 1: Huấn luyện & So sánh các Mô hình Học máy Đa nhãn (`notebooks/P2_Huan_luyen_mo_hinh.ipynb`)
* **Kiến trúc Đa nhãn:** Huấn luyện 4 bộ phân lớp nhị phân độc lập (hoặc `MultiOutputClassifier` / `ClassifierChain`) trả về 4 xác suất `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep`.
* **Các họ thuật toán so sánh:**
  * Nhóm mô hình cây & Gradient Boosting (dùng `pipeline_unscaled` / `X_train.csv`): **`Random Forest`**, **`XGBoost`**, **`LightGBM`**, **`CatBoost`**.
  * Nhóm mô hình tuyến tính & nhạy cảm thang đo (dùng `pipeline_scaled` / `X_train_scaled.csv`): **`Logistic Regression`**, **`SVM (RBF)`**, **`MLP`**.
* **Xử lý mất cân bằng lớp:** Bật `class_weight='balanced'` (hoặc `scale_pos_weight` theo từng bệnh, đặc biệt cho `co_kho_van`) và chọn ngưỡng xác suất tối ưu F1 riêng cho từng bệnh trên tập Validation.

### Bước 2: Kiểm định Chéo Chuỗi Thời gian, Thực nghiệm Ablation `C0/C1/C2` & Đánh giá Theo Vùng
* **Kết quả đánh giá chính (`L4`):** Dùng **kiểm định chéo theo chuỗi thời gian (`TimeSeriesSplit` theo tuần hoặc `Leave-One-Year-Out`)** trên `601` dòng `do_tin_cay_nhan == 'cao'`, đo **`PR-AUC`**, **`F1-Score`**, **`Recall`** từng bệnh, **`Macro PR-AUC`**, **`Macro-F1`** và **`Hamming Loss`**; báo cáo tập Test cố định (`122` dòng) làm kết quả kiểm chứng bổ trợ.
* **Thực nghiệm Ablation biến vị trí (`Q3b, R4`):** Đọc danh sách cột từ `cau_hinh_dac_trung_va_chia_tap.json` để chạy so sánh 3 cấu hình **`C0`** (chỉ vị trí + mùa vụ, không thời tiết), **`C1`** (đầy đủ) và **`C2`** (bỏ `ma_tinh`, thuần thời tiết – sinh học). Chọn cấu hình theo **Macro PR-AUC** (nếu `C1` và `C2` lệch `< 0,02` thì chọn **`C2`**).
* **Đánh giá tách vùng & Đối chứng độ tin cậy nhãn (`R2, R3a`):** Báo cáo bảng chỉ số tách riêng cho `DBSCL` và `DBSH`, kèm 1 thử nghiệm phụ huấn luyện trên toàn bộ `931` dòng (`cao + thap`) để so sánh định lượng.

### Bước 3: Kết nối Tầng Hậu xử lý Quy tắc Nông học (`data/07_giong_lua_va_canh_tac/`)
* Sử dụng hàm `noi_suy_giai_doan_tu_das()` trong `src/tinh_dac_trung.py` để quy đổi ngày gieo sạ của nông dân về đúng 1 trong 5 mã giai đoạn chuẩn trước khi đưa vào mô hình ML.
* Áp dụng công thức hiệu chỉnh tỷ số cược (`Odds Scaling` ở Tài liệu kỹ thuật `05`) theo cấp nhiễm IRRI 1–9 của 22 giống lúa và 11 hệ số kỹ thuật canh tác.

### Bước 4: Xây dựng Giao diện Cảnh báo Sớm Trực quan (`Streamlit Web App`)
* Nạp `bo_tien_xu_ly_pipeline.joblib` + mô hình đa nhãn tốt nhất đã lưu, dùng chung `src/tinh_dac_trung.py` để tự động kéo thời tiết 14 ngày gần nhất từ Open-Meteo API.
* Hiển thị minh bạch **4 xác suất nguy cơ dịch bệnh nền cấp tỉnh trong tuần** cùng **mức nguy cơ sau hiệu chỉnh quy tắc giống lúa/canh tác** và khuyến cáo phòng trừ sớm cho người trồng lúa.
