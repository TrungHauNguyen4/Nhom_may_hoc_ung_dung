# TÀI LIỆU KỸ THUẬT 04: KIỂM ĐỊNH CHẤT LƯỢNG DỮ LIỆU (DATA QA) & HƯỚNG DẪN THIẾT KẾ HUẤN LUYỆN ĐA NHÃN

## 1. Báo cáo Kiểm định Độ đầy đủ & Tính toàn vẹn Dữ liệu (`01` $\rightarrow$ `09`)

Toàn bộ **9 phân hệ dữ liệu dạng bảng** trong `data/` đã được kiểm định tự động bằng `pandas` và các câu lệnh `assert` nghiêm ngặt:

| Phân hệ dữ liệu | Tổng số bản ghi | Số cột | Tỷ lệ đầy đủ (Non-Null) | Ghi chú kiểm định kỹ thuật |
| :--- | :---: | :---: | :---: | :--- |
| **Open-Meteo (`nguon_open_meteo/`)** | **17.346** *(2.891 × 6 tỉnh)* | 21 | **100,00%** *(0 ô trống)* | Đặt đúng tâm vùng lúa nội đồng trên lưới ERA5-Land (~9 km), đầy đủ `so_gio_uot_la_ban_dem_20h_08h`. |
| **NASA POWER (`nguon_nasa_power/`)** | **17.346** *(2.891 × 6 tỉnh)* | 15 | **99,93%** *(chỉ 12 ô trống)* | Đã chuyển mã khuyết `-999` về `NaN`; chứng minh tương quan `r = 0.87–0.99` với Open-Meteo rồi loại ở P1. |
| **Lịch mùa vụ 5 pha (`03_lich_mua_vu/`)** | **104** *(52 tuần × 2 vùng)* | 9 | **100,00%** `giai_doan_chuan` | Đã kiểm chứng `assert` chỉ nhận đúng 5 giá trị `Ma, De_nhanh, Lam_dong, Tro, Chin` (+ `Nghi_dong`). |
| **Chuỗi tuần & Cùng kỳ (`04_.../`)** | **2.478** tuần / **2.166** YoY | 18 / 19 | **100,00%** từ `2020+` | Đầy đủ từ tuần 1/2020 trên cửa sổ trượt `[W-1, W, W+1]` nhờ lớp đệm khí tượng năm `2019`. |
| **Nhãn tuần VFA (`nhan_benh_lua_...csv`)** | **1.008** *(168 bản tin × 6)* | 24 | **100,00%** 4 cờ bệnh | `168/168` bản tin vượt kiểm định khối SVGH; `528` dòng có bệnh / `480` dòng cả 4 cờ `= 0`. |
| **Sự kiện Chi cục & Báo chí (`su_kien_...csv`)** | **52** *(36 ĐBSH + 16 ĐBSCL)* | 20 | **100,00%** 4 cờ bệnh | Khai thác thêm `89` văn bản miền Bắc; gồm `10` thông báo Chi cục TT&BVTV tỉnh (`5` âm tính xác thực). |
| **Giống lúa, DAS & Canh tác (`07_.../`)** | **22 giống + 15 DAS + 11 quy tắc** | 14 / 6 / 8 | **100,00%** | Đồng bộ đúng 5 mã giai đoạn chuẩn `Ma..Chin` phục vụ tầng hậu xử lý quy tắc nông học. |
| **Bảng tổng hợp thô (`08_.../`)** | **1.060** *(1.008 + 52)* | 98 | **Giữ nguyên trạng thô** | Tích hợp 4 cờ bệnh mục tiêu, 4 cờ bệnh cùng kỳ `cung_ky_co_*`, `cung_ky_khong_co_du_lieu`, `do_tin_cay_nhan`. |
| **Bộ dữ liệu sạch & Pipeline (`09_.../`)** | **931** sạch (`601` tin cậy cao) | 54 (`60` sau mã hóa) | **100,00%** *(0 ô trống, 0 cột hằng)* | Train `479 × 60`, Test `122 × 60`, `y` `4` cột nhị phân; cả 4 bệnh đều có mẫu dương tính trên Test. |

---

## 2. Phân tích Thống kê Phân bố Đa nhãn, Đồng nhiễm & Tương phản Bắc – Nam

### 2.1. Phân bố 4 Cờ Bệnh Đa nhãn theo Tỉnh trên Tập Nhãn Tin cậy Cao (`601` dòng sạch, `2021–2026`, đã bỏ `Nghi_dong`)

| Vùng | Tỉnh (`ma_tinh`) | Tổng dòng (`cao`) | `co_dao_on` (`=1`) | `co_bac_la` (`=1`) | `co_kho_van` (`=1`) | `co_lem_lep` (`=1`) | Có $\ge 1$ bệnh | Không bệnh (4 cờ `=0`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `DBSCL` | **An Giang** (`an_giang`) | **167** | 80 | 91 | 15 | 104 | **134** | 33 |
| `DBSCL` | **Đồng Tháp** (`dong_thap`) | **167** | 86 | 124 | 13 | 138 | **161** | 6 |
| `DBSCL` | **Kiên Giang** (`kien_giang`) | **166** | 101 | 124 | 22 | 138 | **152** | 14 |
| `DBSH` | **Nam Định** (`nam_dinh`) | **45** | 14 | 37 | 23 | 22 | **45** | 0 |
| `DBSH` | **Thái Bình** (`thai_binh`) | **43** | 18 | 29 | 26 | 20 | **43** | 0 |
| `DBSH` | **Hải Dương** (`hai_duong`) | **13** | 3 | 4 | 4 | 2 | **8** | 5 |
| **Tổng** | **6 tỉnh (`do_tin_cay_nhan = 'cao'`)** | **601** | **302** | **409** | **103** | **424** | **543** | **58** |

*(Bên cạnh `601` dòng `do_tin_cay_nhan = 'cao'`, bảng `du_lieu_sach_day_du.csv` giữ đầy đủ `330` dòng tuần tại `DBSH` chỉ có bản tin VFA quốc gia không nhắc tên tỉnh với `do_tin_cay_nhan = 'thap'`, tổng cộng `931` dòng tuần canh tác duy nhất).*

### 2.2. Hiện tượng Đồng nhiễm Đa bệnh (Cơ sở Sinh học của Bài toán Đa nhãn)
* Trên tập thô (`1.060` dòng): trong `575` dòng có phát sinh bệnh, có tới **`455` dòng (`79,1%`) xuất hiện đồng thời từ 2 đến 4 bệnh** (`1 bệnh`: 120, `2 bệnh`: 201, `3 bệnh`: 244, `4 bệnh`: 10).
* Trên tập sạch tin cậy cao (`601` dòng): trong `543` dòng có bệnh, có **`438` dòng (`80,7%`) đồng nhiễm $\ge 2$ bệnh** (`0 bệnh`: 58, `1 bệnh`: 105, `2 bệnh`: 193, `3 bệnh`: 233, `4 bệnh`: 12).
* Điều này chứng minh trên đồng ruộng nhiệt đới ẩm gió mùa, các tổ hợp như *Đạo ôn cổ bông + Bạc lá + Lem lép hạt* giai đoạn trỗ – chín hoặc *Bạc lá + Khô vằn* vụ Hè Thu / Vụ Mùa luôn đi kèm nhau; việc chuyển sang **4 đầu ra nhị phân độc lập** giúp mô hình học đúng quy luật khí tượng của từng tác nhân gây bệnh.

---

## 3. Sơ đồ Liên kết Khóa (`ER Diagram`) Giữa Các Phân hệ Độc lập

```mermaid
erDiagram
    THONG_TIN_6_TINH ||--o{ THOI_TIET_NGAY_OPEN_METEO : "ma_tinh"
    THONG_TIN_6_TINH ||--o{ CUNG_KY_NAM_TRUOC : "ma_tinh"
    THONG_TIN_6_TINH ||--o{ NHAN_BENH_DA_NHAN : "ma_tinh"
    QUY_TAC_LICH_MUA_VU ||--o{ NHAN_BENH_DA_NHAN : "ma_vung + tuan_trong_nam"
    CUNG_KY_NAM_TRUOC ||--o| NHAN_BENH_DA_NHAN : "ma_tinh + nam + tuan_trong_nam"

    THONG_TIN_6_TINH {
        string ma_tinh PK
        string ma_vung
        float vi_do
        float kinh_do
    }
    QUY_TAC_LICH_MUA_VU {
        string ma_vung PK
        int tuan_trong_nam PK
        string mua_vu_chinh
        string giai_doan_chuan
        int la_giai_doan_chuyen_vu
    }
    THOI_TIET_NGAY_OPEN_METEO {
        date ngay
        string ma_tinh FK
        float nhiet_do_tb_c
        float bien_do_nhiet_ngay_dem_c
        int so_gio_uot_la_ban_dem_20h_08h
        float tong_luong_mua_mm
    }
    CUNG_KY_NAM_TRUOC {
        string ma_tinh FK
        int nam
        int tuan_trong_nam
        float chenh_lech_nhiet_do_cung_ky_c
        float chenh_lech_do_am_cung_ky_phan_tram
        float chenh_lech_luong_mua_cung_ky_mm
    }
    NHAN_BENH_DA_NHAN {
        string ma_tinh FK
        int nam
        int tuan_trong_nam
        int co_dao_on
        int co_bac_la
        int co_kho_van
        int co_lem_lep
        string nguon_nhan
        string do_tin_cay_nhan
    }
```

---

## 4. Năm Quy tắc Thiết kế Bắt buộc cho Giai đoạn Huấn luyện Mô hình (`Notebook P2`)

1. **Chống rò rỉ thời gian & Dùng đúng `sklearn.Pipeline` đã đóng gói:**
   * Chỉ sử dụng các biến khí tượng cửa sổ quá khứ `[t0 - 14 .. t0 - 1]` và `[t0 - 7 .. t0 - 1]`.
   * Khi chạy kiểm định chéo (`TimeSeriesSplit` / `Leave-One-Year-Out`), bắt buộc đặt `ColumnTransformer` (`StandardScaler` + `OneHotEncoder(handle_unknown='ignore')`) và `VarianceThreshold(0.0)` bên trong `Pipeline` để mỗi fold chỉ `fit` trên phần Train của fold đó (tương tự `bo_tien_xu_ly_pipeline.joblib` ở Notebook P1).
2. **Thiết kế Đa nhãn 4 Bộ Phân lớp Nhị phân & Bộ Chỉ số Đánh giá Chuẩn (`Q1`):**
   * Huấn luyện 4 bộ phân lớp nhị phân độc lập (hoặc `MultiOutputClassifier` / `ClassifierChain`) với `class_weight='balanced'` (hoặc `scale_pos_weight` riêng cho từng bệnh, đặc biệt cho `co_kho_van`).
   * Báo cáo đầy đủ **`PR-AUC` (Average Precision)**, **`F1-Score`**, **`Recall`** riêng cho từng bệnh, kèm **`Macro PR-AUC`**, **`Macro-F1`** và **`Hamming Loss`**; tối ưu ngưỡng quyết định xác suất riêng cho từng bệnh trên tập Validation.
3. **Kiểm định Chéo Theo Thời gian Làm Kết quả Chính (`L4`):**
   * Do tập Test cố định cuối chuỗi (`122` dòng, `2024-W26 .. 2026-W41`) có `7` mẫu dương tính `co_kho_van`, cần dùng **kiểm định chéo theo chuỗi thời gian (`TimeSeriesSplit` theo tuần hoặc `Leave-One-Year-Out`)** trên tập `do_tin_cay_nhan == 'cao'` (`601` dòng) làm thước đo chính thức; tập Test cố định là kiểm chứng bổ trợ.
4. **Thực nghiệm Ablation Biến Vị trí `C0 / C1 / C2` (`L6, Q3b, R4`):**
   * Sử dụng danh sách cột đã cấu hình sẵn trong `data/09_du_lieu_sach_huan_luyen/cau_hinh_dac_trung_va_chia_tap.json` để so sánh 3 cấu hình:
     * **C0 (Baseline vị trí & mùa vụ):** chỉ `ma_tinh` + mùa vụ + giai đoạn + `sin/cos` tuần/tháng (không có thời tiết).
     * **C1 (Đầy đủ):** thời tiết + mùa vụ + giai đoạn + cùng kỳ + `ma_tinh` (`43` đặc trưng gốc).
     * **C2 (Thuần khí tượng – sinh học, không vị trí):** như C1 nhưng bỏ `ma_tinh` (`42` đặc trưng gốc).
   * Chọn cấu hình theo **Macro PR-AUC trung bình 4 bệnh**: nếu `C1` và `C2` chênh lệch `< 0,02` thì chọn **`C2`** để chứng minh mô hình dự báo dựa trên cơ chế thời tiết thực sự chứ không học thuộc lòng tên tỉnh.
5. **Đánh giá Tách riêng Từng Vùng & Đối chứng Độ tin cậy Nhãn (`R2, R3a`):**
   * Báo cáo bảng kết quả tách riêng cho `DBSCL` (`500` dòng `cao`) và `DBSH` (`101` dòng `cao`), đồng thời chạy thêm **1 thử nghiệm phụ trên toàn bộ `931` dòng (`cao + thap`)** để lượng hóa tác động của độ lệch nguồn bản tin.
