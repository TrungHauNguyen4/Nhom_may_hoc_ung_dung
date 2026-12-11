# TÀI LIỆU KỸ THUẬT 06: THIẾT KẾ QUY TRÌNH PHÂN TÍCH KHÁM PHÁ (EDA), LÀM SẠCH ĐA NHÃN & ĐÓNG GÓI PIPELINE (`NOTEBOOK P1`)

Tài liệu này trình bày thiết kế kỹ thuật hoàn chỉnh cho Notebook chuẩn bị & làm sạch dữ liệu [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](../notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb) (`23` ô Markdown & Code), đã được nâng cấp toàn diện theo toàn bộ quyết định thẩm định **Q1–Q6, R1–R6, L1–L11, T1–T6** trong [`DanhGia_ThamDinh.md`](../DanhGia_ThamDinh.md) trên bộ dữ liệu thô đa nhãn **`1.060 dòng × 98 cột`** (`data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`).

---

## 1. Bảng Đối chiếu Thiết kế Làm sạch Sau Thẩm định Đa nhãn

| Hạng mục kỹ thuật | Vấn đề ở phiên bản đơn nhãn cũ (Trước thẩm định) | Giải pháp chuẩn hóa đã triển khai trong `Notebook P1` (`23` ô) |
| :--- | :--- | :--- |
| **1. Định dạng bài toán & Nhãn (`L1, Q1`)** | Chọn 1 bệnh theo thứ tự code (`Dao_on` che khuất `Lem_lep_hat`), làm méo phân bố lớp. | Chuyển sang **Đa nhãn 4 cờ nhị phân độc lập**: `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep` (`0/1`). |
| **2. Khử trùng lặp đa nguồn (`L10, Q1`)** | Ưu tiên giữ dòng có bệnh, vứt bỏ dòng còn lại. | Hợp nhất khóa `(ma_tinh, nam, tuan_trong_nam)` bằng **phép hợp logic `OR` (`max`)** trên 4 cờ bệnh, nối chuỗi `nguon_nhan` và nâng `do_tin_cay_nhan = 'cao'` nếu có nguồn xác thực. |
| **3. Chuẩn hóa giai đoạn lúa (`L2, Q2, R1, R6`)** | Trộn chữ tiếng Việt từ bản tin với mã lịch mùa vụ sinh ra 18 giá trị gây rò rỉ nhãn. | Lấy duy nhất cột `giai_doan_chuan` từ lịch mùa vụ chuẩn **5 pha** `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` (kiểm tra bằng `assert`), dùng giai đoạn bản tin riêng để đo **tỉ lệ khớp thực nghiệm R6**. |
| **4. Độ lệch vùng ĐBSH (`L3, Q3, R2`)** | Gán `Khong_benh` cho mọi tuần VFA không nhắc tên tỉnh miền Bắc (`79%` không bệnh). | Bổ sung 89 văn bản miền Bắc, gắn `do_tin_cay_nhan` (`cao`: `601` dòng / `thap`: `330` dòng). Xuất đủ `931` dòng vào file tổng thể và lọc `601` dòng `'cao'` cho tập Train/Test chính. |
| **5. Biến bệnh cùng kỳ năm trước (`L7, Q4, R5`)** | Cột chuỗi còn sót `Vang_lun` (1 dòng) và hạng mục giả `Chua_ro`. | Thay bằng **4 cờ nhị phân `cung_ky_co_*`** trên cửa sổ `[W-1, W, W+1]` năm `T-1`; đầu chuỗi điền `0` kèm cờ chỉ báo **`cung_ky_khong_co_du_lieu = 1`**. |
| **6. Biến thời gian & Cột dư thừa (`L5, L6, L9, T1`)** | Tuần/tháng để tuyến tính; giữ `cap_nhiem_*` (hằng số vùng) và `vi_do, kinh_do` (trùng mã tỉnh). | Mã hóa lượng giác **`tuan_sin, tuan_cos, thang_sin, thang_cos`** qua module dùng chung `src/tinh_dac_trung.py`; loại bỏ toàn bộ `cap_nhiem_*`, `vi_do`, `kinh_do`, `ma_vung`. |
| **7. Mã hóa & Chống rò rỉ tập Test (`L7, L8, T6`)** | Gọi `pd.get_dummies` trên toàn bảng trước khi chia Train/Test; còn cột phương sai `0`. | Đóng gói `ColumnTransformer` (`StandardScaler` + `OneHotEncoder(handle_unknown='ignore')`) + `VarianceThreshold(0.0)` vào `sklearn.Pipeline`, **chỉ `fit` trên `X_train_raw`** và lưu `bo_tien_xu_ly_pipeline.joblib`. |

---

## 2. Kiến trúc 4 Phần (`23` Ô) trong `notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`

### Phần A: Khởi tạo Môi trường, Nạp Dữ liệu & Chẩn đoán Dữ liệu Thô (Ô 1 – 7)
* Tự động định vị thư mục gốc `PROJECT_ROOT` bằng `pathlib.Path` (chạy đồng nhất trên mọi máy thành viên nhóm khi `git clone`, không phụ thuộc tên thư mục chứa dự án) và nạp các hàm chuẩn từ `src/tinh_dac_trung.py`.
* Đọc bảng thô `1.060 dòng × 98 cột`, chạy `info()`, `describe()` và chẩn đoán định lượng 5 đặc tính dữ liệu thô: các cột có `NaN` (`15` dòng trước 2019 thiếu thời tiết, `263` dòng đầu chuỗi trống 4 cờ bệnh năm trước), `26` dòng trùng khóa tuần-tỉnh đa nguồn, phân bố `nguon_nhan` $\times$ `do_tin_cay_nhan` theo vùng, và thống kê **tần suất đồng nhiễm** (`79,1%` dòng có bệnh xuất hiện đồng thời $\ge 2$ bệnh).

### Phần B: Trực quan hóa EDA Đa nhãn & Kiểm chứng Đa cộng tuyến (Ô 8 – 13)
1. **Biểu đồ B1 (`Heatmap Pearson`):** Chứng minh tương quan tuyến tính rất cao (`r = 0.87 – 0.99`) giữa `om_14ngay_*` và `nasa_14ngay_*` làm cơ sở loại bỏ `nasa_*`.
2. **Biểu đồ B2 (`Bar Chart kép`):** So sánh số ca dương tính của 4 bệnh theo vùng (`DBSCL` vs `DBSH`) trên tập tin cậy cao và phân bố số bệnh đồng nhiễm trên cùng 1 tuần-tỉnh (`0` đến `4` bệnh).
3. **Biểu đồ B3 (`Box Plot 2×2`):** Kiểm chứng sự phân hóa rõ rệt giữa nhóm `0` và `1` theo quy luật sinh học 14 ngày (Đạo ôn – giờ ướt lá đêm; Bạc lá – lượng mưa; Khô vằn – nhiệt độ cao; Lem lép hạt – độ ẩm cao).
4. **Biểu đồ B4 (`Histogram + KDE 2×3`):** Quan sát hình dáng phân phối và độ lệch phải (skewness) của 6 biến khí tượng 14 ngày chủ lực.
5. **Biểu đồ B5 (`Pairplot 5 biến`):** Đồ thị phân tán cặp theo 3 mức độ phát sinh (*Không bệnh*, *Đơn bệnh*, *Đồng nhiễm $\ge 2$*), thiết kế nhãn trục ngắn gọn 2 dòng không chồng lấn chữ.

### Phần C: Quy trình 7 Bước Làm sạch Bằng Code Kèm Chốt Kiểm chứng `assert` (Ô 14 – 20)
* **Bước 1:** Lọc `nam >= 2021` (`1.060` $\rightarrow$ `1.041` dòng).
* **Bước 2:** Lọc bỏ tuần không trồng lúa `mua_vu_chinh != 'Nghi_dong'` (`1.041` $\rightarrow$ `954` dòng).
* **Bước 3:** Gộp trùng khóa `(ma_tinh, nam, tuan_trong_nam)` bằng phép `OR` trên 4 nhãn bệnh, gộp `nguon_nhan` và nâng `do_tin_cay_nhan` (`954` $\rightarrow$ `931` dòng duy nhất).
* **Bước 4:** Gán `giai_doan_lua = giai_doan_chuan`, kiểm tra `assert` đúng 5 giá trị `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` và chạy **bảng kiểm định R6** đo tỉ lệ khớp với giai đoạn diện tích lớn nhất trong bản tin (`93,3%` tại ĐBSH, `71,6%` tại ĐBSCL trong $\pm 1$ pha liền kề).
* **Bước 5:** Điền `'Khong_goi_vu'` cho tuần không gối vụ; điền `0` cho 4 cột `cung_ky_co_*` ở `208` dòng đầu chuỗi kèm cờ `cung_ky_khong_co_du_lieu = 1` (**R5**).
* **Bước 6:** Sinh 4 đặc trưng tuần hoàn `tuan_sin, tuan_cos, thang_sin, thang_cos` từ `ma_hoa_chu_ky_thoi_gian()`.
* **Bước 7:** Chốt **`43` cột đặc trưng gốc sạch** (`4` phân loại + `6` cờ nhị phân + `4` chu kỳ `sin/cos` + `29` khí tượng), kiểm tra `assert` `0` ô `NaN` và không chứa bất kỳ cột cấm nào (`vi_do, kinh_do, ma_vung, cap_nhiem_*, giai_doan_lua_ghi_nhan_tho`).

### Phần D: Chia Tập Thời gian (`Temporal Split`), Đóng gói `sklearn.Pipeline` & Xuất 9 Tệp Sạch (Ô 21 – 23)
* Xuất bảng sạch đầy đủ `du_lieu_sach_day_du.csv` (`931 dòng × 54 cột`, gồm cả `601` dòng `'cao'` và `330` dòng `'thap'`).
* Lọc `601` dòng `do_tin_cay_nhan == 'cao'`, cắt theo ranh giới tuần thời gian tại **`(2024, Tuần 26)`** thành **Train (`479` dòng, `79,7%`)** và **Test (`122` dòng, `20,3%`)**, kiểm tra `assert (y_test.sum() > 0).all()` đảm bảo cả 4 bệnh đều có mẫu dương tính trên tập Test.
* Khởi tạo `pipeline_scaled` và `pipeline_unscaled`, **chỉ `fit` trên `X_train_raw`** (sinh `60` cột đặc trưng số, `0` cột hằng số), xuất bộ tệp `X_train`, `X_test`, `X_train_scaled`, `X_test_scaled`, `y_train`, `y_test`, `bo_tien_xu_ly_pipeline.joblib` và `cau_hinh_dac_trung_va_chia_tap.json` (định nghĩa sẵn 3 cấu hình Ablation `C0, C1, C2` cho Notebook P2).
