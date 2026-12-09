# KẾ HOẠCH CHI TIẾT: PHÂN TÍCH KHÁM PHÁ (EDA) & LÀM SẠCH DỮ LIỆU DỰ BÁO SỚM BỆNH HẠI LÚA

Tài liệu này trình bày **kế hoạch chi tiết từng bước** cho Notebook chuẩn bị & làm sạch dữ liệu (`P1_Chuanbi_dulieu_benh_lua.ipynb`), được thiết kế theo **hướng đi chuẩn của bài mẫu giảng viên** (`Bản sao của P1_Chuanbi_dulieu_diabetes.ipynb`) nhưng điều chỉnh hoàn toàn cho **môi trường làm việc cục bộ + cộng tác nhóm qua GitHub** (chạy trực tiếp trên VS Code / Jupyter trên máy tính cá nhân của các thành viên bằng đường dẫn tương đối, **không dùng Google Colab**) trên bộ dữ liệu bảng 86 cột (`data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`).

---

## 1. Bảng Đối chiếu Quy trình Mẫu Giảng viên $\leftrightarrow$ Dự án Bệnh hại Lúa

| Giai đoạn | Trong bài mẫu `P1_Chuanbi_dulieu_diabetes.ipynb` | Áp dụng & Mở rộng cho Dự án Bệnh hại Lúa (`1.046 dòng × 86 cột`) |
| :--- | :--- | :--- |
| **1. Nạp dữ liệu (Load Data)** | Hỗ trợ chạy cục bộ + `google.colab.files.upload()` cho `diabetes.csv`. | **Chạy 100% cục bộ bằng đường dẫn tương đối (`pathlib.Path`)** tự động nhận diện thư mục gốc dự án khi thành viên `git clone` về máy (hỗ trợ cả mở từ thư mục gốc lẫn từ thư mục `notebooks/`), không dùng Colab. |
| **2. Khám phá sơ bộ (Initial EDA)** | `describe()`, `info()`, `head(5)`, `isnull().sum()`, `duplicated().sum()`, `columns`, `value_counts()`. | Kiểm tra đầy đủ 86 cột: phát hiện **15 dòng năm cũ `<2021`**, **11 dòng khuyết thời tiết**, **23 cặp trùng `(ma_tinh, nam, tuan_trong_nam)`**, **88 dòng `Nghi_dong`**, đơn vị gió NASA `m/s` vs `km/h`, và phân bố 7 nhãn thô. |
| **3. Làm sạch dữ liệu (Data Cleaning)** | Chỉ bỏ cột `PatientID` và ép kiểu `int` (vì `diabetes.csv` đã sạch sẵn). | **7 bước làm sạch thực tế bằng code Python** (lọc năm, lọc mùa vụ, khử trùng lặp, quy đổi đơn vị, điền khuyết, chuẩn hóa nhãn 5 lớp, loại bỏ cột rò rỉ nhãn). |
| **4. Trực quan hóa (Visualization)** | Box Plot, Histogram + KDE, Correlation Heatmap, Pairplot theo nhãn. | Vẽ **Box Plot, Histogram + KDE** trên các đặc trưng thời tiết chủ lực (`om_14ngay_*`, `om_7ngay_*`), vẽ **Heatmap tương quan** so sánh cả **Open-Meteo vs. NASA POWER** trước khi lọc đa cộng tuyến, và **Pairplot** theo 5 lớp bệnh. |
| **5. Chuẩn bị tập Train / Test & Chuẩn hóa** | `train_test_split(test_size=0.2, stratify=y)` + `StandardScaler`. | Chia theo **thứ tự thời gian (Temporal Split ~80/20)**: `~80%` tuần đầu (`2021–2024`) làm **Train**, `~20%` tuần cuối (`2024–2026`) làm **Test** để chống rò rỉ tương lai; sau đó `One-Hot Encoding` biến phân loại & `StandardScaler` fit trên `X_train`. |

---

## 2. Quy trình Chi tiết Từng Cell trong Notebook Sắp Triển khai

### Phần A: Khởi tạo & Khám phá Dữ liệu Thô (Cells 1 – 5)
1. **Import thư viện & Cấu hình:** `pathlib.Path`, `numpy`, `pandas`, `matplotlib.pyplot`, `seaborn`, `sklearn` (bỏ `keras` và `plotly` nếu không dùng ở bước làm sạch để nhẹ môi trường cho cả nhóm).
2. **Nạp file thô bằng đường dẫn tương đối chuẩn Git:** Tự động xác định `PROJECT_ROOT` (tìm ngược lên tới thư mục chứa `data/`) để đọc `data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` (`1.046 dòng × 86 cột`), đảm bảo bất kỳ thành viên nào trong nhóm chạy trên VS Code / Jupyter đều hoạt động ngay.
3. **Thống kê mô tả & Cấu trúc:** Chạy `info()`, `describe()`, `head(5)` và nhóm thống kê chất lượng dữ liệu:
   * Đếm giá trị rỗng `isnull().sum()` theo từng cột.
   * Kiểm tra trùng lặp toàn dòng `duplicated().sum()` và **trùng lặp theo khóa nghiệp vụ** `duplicated(subset=['ma_tinh', 'nam', 'tuan_trong_nam']).sum()` (`23` cặp trùng giữa VFA và báo chí).
   * Thống kê phân bố `nam` (chỉ ra 15 dòng rời rạc giai đoạn `2010–2020`), `mua_vu_chinh` (chỉ ra 88 dòng `Nghi_dong`) và `nhan_benh_chinh_tho` (7 nhãn thô).

### Phần B: Kiểm chứng Đa cộng tuyến & Trực quan hóa EDA Trước Khi Cắt Cột (Cells 6 – 9)
*(Thực hiện đúng theo lựa chọn của bạn: vẽ Heatmap kiểm tra Open-Meteo & NASA trước, rồi mới dùng code lọc bỏ).*
1. **Heatmap Tương quan Đa nguồn (`Open-Meteo` vs. `NASA POWER` & `om_7ngay` vs. `om_14ngay` vs. `om_tuan`):**
   * Quy đổi thử `nasa_14ngay_toc_do_gio_dinh_kmh = nasa_14ngay_toc_do_gio_dinh_ms * 3.6` để chứng minh sự tương đồng đơn vị.
   * Vẽ **Heatmap Ma trận Tương quan** giữa các cặp nhiệt độ, độ ẩm, lượng mưa, bức xạ của Open-Meteo và NASA POWER $\rightarrow$ Làm bằng chứng trực quan chứng minh tính đa cộng tuyến cao ($r > 0.85\text{–}0.95$) để giải thích lý do loại bỏ các cột `nasa_*` trùng lặp và `om_tuan_*`.
2. **Box Plot theo Nhãn Bệnh (Kiểm tra Outliers & Khả năng phân tách):**
   * Vẽ Box Plot cho 8–10 đặc trưng khí tượng sinh học quan trọng nhất (`om_14ngay_nhiet_do_tb_c`, `om_14ngay_bien_do_nhiet_tb_c`, `om_14ngay_do_am_tb_phan_tram`, `om_14ngay_tong_gio_uot_la_ban_dem`, `om_14ngay_tong_luong_mua_mm`, `om_14ngay_toc_do_gio_dinh_kmh`, `om_7ngay_toc_do_gio_dinh_kmh`, `om_14ngay_tong_gio_nang`) theo 5 lớp bệnh chuẩn.
3. **Histogram + KDE (Phân phối từng đặc trưng):**
   * Vẽ lưới 2 cột (trái: Histogram, phải: KDE) giống hệt cấu trúc Cell 12 của bài mẫu giảng viên để phát hiện độ lệch phân phối (skewness) như `tong_luong_mua_mm` bị lệch phải.
4. **Pairplot theo 5 Lớp Bệnh:**
   * Vẽ Scatter Pairplot (chọn 5–6 biến khí tượng cốt lõi, `hue='nhan_benh_chinh'`) để quan sát ranh giới phân cụm giữa *Đạo ôn* (lạnh, ẩm đêm cao, ít nắng) và *Bạc lá / Khô vằn* (nóng, mưa gió lớn).

### Phần C: Pipeline 7 Bước Làm sạch Dữ liệu Bằng Code (Cells 10 – 12)
1. **Bước 1 – Lọc khung thời gian chính quy (`nam >= 2021`):**
   * Loại bỏ `15` dòng rời rạc giai đoạn `2010–2020` (trong đó có `11` dòng khuyết 100% thời tiết) $\rightarrow$ Còn lại `1.031` dòng liên tục `2021–2026`.
2. **Bước 2 – Lọc bỏ tuần không trồng lúa (`mua_vu_chinh != 'Nghi_dong'`):**
   * Loại bỏ `88` dòng nghỉ đông tại `DBSH` (khi ngoài đồng không có cây lúa) để tránh làm phồng giả tạo độ chính xác lớp `Khong_benh`.
3. **Bước 3 – Khử trùng lặp theo khóa `(ma_tinh, nam, tuan_trong_nam)`:**
   * Sắp xếp ưu tiên giữ dòng từ bản tin chính quy VFA hoặc ưu tiên dòng có ghi nhận bệnh dương tính (`co_bung_phat_benh_tho == 1`), hợp nhất danh sách bệnh nếu cùng tuần có 2 nguồn báo cáo $\rightarrow$ Mỗi `(tỉnh, năm, tuần)` chỉ còn duy nhất 1 dòng.
4. **Bước 4 – Chuẩn hóa Nhãn mục tiêu 5 lớp (`nhan_benh_chinh`):**
   * Gộp `Dao_on_la` + `Dao_on_co_bong` $\rightarrow$ **`Dao_on`**.
   * Loại bỏ lớp cực hiếm `Vang_lun` (`2` mẫu, không đủ chia tập Train/Test).
   * Chốt 5 lớp chuẩn: **`Dao_on`**, **`Bac_la`**, **`Lem_lep_hat`**, **`Kho_van`**, **`Khong_benh`**.
5. **Bước 5 – Điền khuyết (`Imputation`):**
   * `giai_doan_lua`: điền giá trị thiếu từ cột `giai_doan_mua_vu_tham_chieu`.
   * `mua_vu_goi_dau`: điền `"Khong_goi_vu"`.
   * `nhan_benh_cung_ky_nam_truoc`: điền `"Chua_ro"` cho các tuần đầu năm 2021 chưa có nhãn năm 2020.
   * Kiểm tra `isnull().sum().sum() == 0` (đảm bảo sạch 100% không còn ô trống).
6. **Bước 6 – Loại bỏ các cột gây Rò rỉ dữ liệu & Đa cộng tuyến:**
   * **Loại cột định danh / hậu nghiệm văn bản:** `ma_dong_tong_hop`, `loai_nguon_ban_ghi`, `ma_tham_chieu_goc`, `ngay_ket_thuc_tuan`, `huyen_trong_lua_dai_dien`, `tinh_hanh_chinh_sau_2025`, `tu_khoa_dia_diem_bao_chi`, `co_bung_phat_benh_tho`, `tat_ca_benh_ghi_nhan_tho`, `du_bao_benh_tuan_toi_vung_tho`, `sau_hai_di_kem_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `ten_mien_nguon`, `tieu_de_hoac_trich_doan_nguon`, `duong_dan_nguon`.
   * **Loại cột thời tiết tương lai & trùng nguồn:** Loại bỏ `om_tuan_*` (chống rò rỉ trong tuần) và toàn bộ `nasa_*` (sau khi đã chứng minh tương quan cao ở Heatmap), giữ lại bộ đặc trưng dự báo sớm sạch gồm: **`om_7ngay_*` + `om_14ngay_*` + `YoY Lag` + `Mùa vụ/Giai đoạn` + `Vị trí/Giống lúa vùng`**.
7. **Bước 7 – Xử lý Ngoại lai (Outlier Capping nhẹ cho lượng mưa/gió nếu cần) & Mã hóa (`Encoding`):**
   * Giữ nguyên ngoại lai vật lý hợp lệ (như bão gió lớn `>50 km/h`, mưa lớn `>200 mm`) vì đây chính là tín hiệu kích hoạt bệnh *Bạc lá* và *Lem lép hạt* (chỉ log kiểm tra không có giá trị phi lý như nhiệt độ âm hay độ ẩm $>100\%$).
   * Mã hóa các cột phân loại (`ma_tinh`, `ma_vung`, `mua_vu_chinh`, `mua_vu_goi_dau`, `giai_doan_lua`, `nhan_benh_cung_ky_nam_truoc`) bằng `One-Hot Encoding` (`pd.get_dummies`) hoặc giữ riêng bản chưa One-Hot cho các mô hình cây (`CatBoost`/`LightGBM`), và mã hóa nhãn `y` sang số nguyên `0..4` (`LabelEncoder`).

### Phần D: Chia tập Thời gian (Temporal Split), Chuẩn hóa Thang đo & Xuất Dữ liệu Sạch (Cells 13 – 15)
1. **Chia tập theo thứ tự thời gian (~80% Train / ~20% Test):**
   * Sắp xếp toàn bộ bảng sạch tăng dần theo `(nam, tuan_trong_nam)`.
   * Xác định mốc cắt thời gian tự nhiên đạt tỷ lệ xấp xỉ **80% đầu làm Train** (`2021 – giữa/cuối 2024`) và **20% cuối làm Test** (`cuối 2024 – 2026`), đảm bảo **cùng 1 tuần của 6 tỉnh không bị xé lẻ** giữa Train và Test.
   * Bỏ cột `nam` và `ngay_bat_dau_tuan` khỏi `X_train`, `X_test` (chỉ giữ `tuan_trong_nam` dạng tuần hoàn $\sin/\cos$ hoặc số tuần để mô hình khái quát hóa cho năm tương lai).
2. **Chuẩn hóa thang đo (`StandardScaler`):**
   * Chỉ `fit_transform()` trên các cột số của `X_train`, sau đó `transform()` trên `X_test` (giống chuẩn Cell 16 của bài mẫu, tránh rò rỉ phân phối tập Test).
3. **Xuất các tệp dữ liệu sạch sẵn sàng cho Giai đoạn Huấn luyện:**
   * Lưu tại thư mục mới `data/09_du_lieu_sach_huan_luyen/`:
     * `du_lieu_sach_day_du.csv` (toàn bộ bảng sạch trước khi One-Hot / Scale).
     * `X_train.csv`, `X_test.csv`, `y_train.csv`, `y_test.csv` (đã mã hóa, sẵn sàng đưa thẳng vào `RandomForest`, `XGBoost`, `LightGBM`, `MLP` ở bước tiếp theo).
     * `X_train_scaled.csv`, `X_test_scaled.csv` (đã chuẩn hóa `StandardScaler` cho các mô hình nhạy cảm thang đo như `SVM`, `Logistic Regression`, `Neural Network`).

---

## 3. Danh sách Các Gói Thư viện (Packages) Cần Cài đặt cho Dự án (`requirements.txt`)

Để tất cả thành viên trong nhóm khi `git clone` về máy đều cài đặt đồng bộ và chạy mượt mà cả giai đoạn **Làm sạch/EDA** lẫn **Huấn luyện mô hình & Demo**, dự án sử dụng các gói thư viện sau (chia theo từng giai đoạn):

### 3.1. Nhóm Thư viện Cốt lõi cho Bước Làm sạch & EDA (Bắt buộc cài ngay)
* `numpy` — Xử lý mảng và tính toán số học.
* `pandas` — Đọc CSV, thao tác bảng, lọc, điền khuyết, ghép nối chuỗi thời gian.
* `matplotlib` & `seaborn` — Vẽ các biểu đồ EDA (Boxplot, Histogram/KDE, Heatmap tương quan, Pairplot).
* `scikit-learn` — `StandardScaler`, `LabelEncoder`, chia tập và các chỉ số đánh giá.
* `jupyter` & `ipykernel` — Chạy file `.ipynb` trực tiếp trên VS Code hoặc JupyterLab.

### 3.2. Nhóm Thư viện Huấn luyện Mô hình & Demo (Cho giai đoạn tiếp theo)
* `xgboost`, `lightgbm`, `catboost` — Các mô hình Gradient Boosting mạnh nhất cho dữ liệu bảng.
* `imbalanced-learn` — Hỗ trợ xử lý mất cân bằng lớp (`SMOTE` / `Class Weights`) nếu cần thử nghiệm.
* `joblib` — Lưu và nạp mô hình đã huấn luyện (`.pkl` / `.joblib`).
* `streamlit` *(tùy chọn cho giai đoạn cuối)* — Dựng giao diện web cục bộ chạy dự báo thử nghiệm.

### 3.3. Nhóm Thư viện Thu thập Dữ liệu (Đã cài sẵn trên máy)
* `requests`, `beautifulsoup4`, `lxml` — Đã sử dụng trong bộ `scripts/01..04`.

*(Lưu ý: Khi bắt đầu bước viết Notebook, nên tạo thêm 1 tệp `requirements.txt` ở thư mục gốc dự án để các thành viên khác chỉ cần chạy đúng 1 lệnh `pip install -r requirements.txt` là đồng bộ môi trường).*

---

## 4. Xác nhận trước khi viết Code Notebook

Bạn vui lòng xem qua kế hoạch 4 phần (Cells 1–15) đã chỉnh cho môi trường làm việc nhóm trên máy cục bộ + GitHub ở trên. Nếu bạn đồng ý, hãy xác nhận để tôi tạo `requirements.txt`, viết Notebook `P1_Chuanbi_dulieu_benh_lua.ipynb` và chạy kiểm thử xuất ra tập dữ liệu sạch!
