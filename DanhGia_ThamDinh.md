# ĐÁNH GIÁ – THẨM ĐỊNH BỘ DỮ LIỆU TRƯỚC GIAI ĐOẠN HUẤN LUYỆN MÔ HÌNH

> **Phạm vi thẩm định:** `ke_hoach_may_hoc_ung_dung.md`, `BAO_CAO_GIUA_KY.md`, `tai_lieu_ky_thuat/07_qua_trinh_lam_sach_va_huong_di_tiep_theo.md`, script `scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py`, file thô `data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` và 7 file sạch trong `data/09_du_lieu_sach_huan_luyen/`.
>
> **Phương pháp:** Đọc tài liệu + chạy kiểm tra trực tiếp bằng `pandas` trên file CSV (mọi con số dưới đây đều lấy từ kết quả chạy thực tế, không ước lượng).
>
> **Ngày thẩm định:** 11/12/2026. **Cập nhật:** 11/12/2026 – đã chốt quyết định của nhóm cho Q1–Q6 (Mục 4) và R1–R6 (Mục 5).
>
> **Ký hiệu:** ✅ **Quyết định đã chốt** = hướng xử lý nhóm đã chọn.

---

## 0. Kết luận tổng quát

| Hạng mục | Đánh giá |
| :--- | :--- |
| Báo cáo giữa kỳ (về mặt trình bày) | **Đạt** – đủ các phần ý tưởng, thu thập, tổng hợp, EDA, làm sạch, chia tập. |
| Bộ dữ liệu sạch `09_du_lieu_sach_huan_luyen/` | **Chưa sẵn sàng huấn luyện** – có 3 lỗi nghiêm trọng làm sai lệch kết quả mô hình. |
| Mức độ sửa chữa | Sửa được bằng cách chỉnh lại Notebook P1 (và một phần script `04`), không cần thu thập lại từ đầu. |

**Quy ước mức độ:**
- 🔴 **Nghiêm trọng** – phải sửa trước khi huấn luyện, nếu không kết quả mô hình không có giá trị.
- 🟠 **Quan trọng** – nên sửa, ảnh hưởng đáng kể đến độ tin cậy đánh giá.
- 🟡 **Nhỏ** – nên sửa để code sạch và đúng chuẩn.
- 🔵 **Rủi ro tương lai** – chưa gây lỗi hiện tại nhưng sẽ gây lỗi khi triển khai/cập nhật dữ liệu.

---

## 1. Các lỗi hiện tại trong bộ dữ liệu

### 🔴 L1. Nhãn `nhan_benh_chinh` được chọn theo thứ tự cố định trong code, không theo mức độ bệnh

- **Bằng chứng:**
  - `scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py`, dòng 267: `primary_label = matched_diseases[0]`.
  - `matched_diseases` được duyệt theo thứ tự cố định của `DISEASE_PATTERNS`: `Dao_on_co_bong → Dao_on_la → Bac_la → Kho_van → Lem_lep_hat → Vang_lun`.
  - 419/546 dòng có bệnh (giai đoạn 2021+, bỏ nghỉ đông) ghi nhận **từ 2 bệnh trở lên** cùng lúc. Ví dụ: `Bac_la;Lem_lep_hat` (95 dòng), `Dao_on_co_bong;Bac_la;Lem_lep_hat` (71 dòng), `Dao_on_co_bong;Dao_on_la;Bac_la;Lem_lep_hat` (51 dòng).
- **Tác động:**
  - Phân bố lớp là **nhân tạo**: Đạo ôn luôn "thắng" vì đứng đầu danh sách; Lem lép hạt xuất hiện trong phần lớn bản tin nhưng chỉ còn 51 nhãn chính.
  - Mô hình học "thứ tự ưu tiên trong code" chứ không học quy luật sinh học.
  - Mâu thuẫn với mục tiêu trong kế hoạch: *"trả về xác suất nguy cơ của từng loại bệnh"*.
- ✅ **Quyết định đã chốt (Q1): Chuyển sang bài toán Đa nhãn (Multi-label).**
  - Tạo 4 cột nhãn nhị phân `co_dao_on` (gộp `Dao_on_la` + `Dao_on_co_bong`), `co_bac_la`, `co_kho_van`, `co_lem_lep` từ danh sách đầy đủ các bệnh ghi nhận (`all_diseases_detected` / `tat_ca_benh_ghi_nhan_tho`).
  - Một dòng có thể mang nhiều nhãn = 1; dòng không có bệnh nào → cả 4 cột = 0 (thay cho lớp `Khong_benh`).
  - Bỏ `primary_disease_label` / `nhan_benh_chinh` khỏi vai trò nhãn mục tiêu (có thể giữ làm cột tham khảo).
  - Huấn luyện 4 bộ phân lớp nhị phân (hoặc `MultiOutputClassifier`), mỗi bệnh trả về 1 xác suất riêng.
  - Chỉ số đánh giá đổi theo: F1/Recall/PR-AUC **từng bệnh**, Macro-F1, Hamming Loss; ngưỡng xác suất có thể chọn riêng cho từng bệnh.

### 🔴 L2. Cột `giai_doan_lua` chưa chuẩn hóa và gây rò rỉ nhãn

- **Bằng chứng:**
  - Cột có **18 giá trị khác nhau** cho khoảng 5–6 giai đoạn thực: `Mạ`/`mạ`, `Chín`/`chín`, `Lam_dong`/`Làm đòng`/`làm đòng`, `De_nhanh`/`Đẻ nhánh`/`đẻ nhánh`, `Tro_chin / Ma`, `Đòng – trỗ`/`đòng – trỗ`…
  - Nguyên nhân: Bước 5 điền khuyết trộn 2 nguồn có định dạng khác nhau – chữ tiếng Việt lấy từ bản tin (`giai_doan_lua_ghi_nhan_tho`) và mã không dấu lấy từ lịch mùa vụ (`giai_doan_mua_vu_tham_chieu`).
  - Sau One-Hot sinh ra 18 cột, trong đó `giai_doan_lua_Tro_chin` không đổi giá trị trên tập train.
  - Lớp `Khong_benh` gần như chỉ mang giá trị `mạ` (192) hoặc `chín` (172) viết thường → **cách viết** của giai đoạn trở thành dấu hiệu đoán nhãn.
  - Giai đoạn trong bản tin là giai đoạn **chung cho cả vùng** (regex "Các tỉnh Bắc bộ / Nam bộ", script `04` dòng 239–242), không phải của từng tỉnh.
- **Tác động:** Rò rỉ nhãn gián tiếp; chiều dữ liệu bị phình vô ích; khi triển khai, người dùng không có "giai đoạn ghi trong bản tin" mà chỉ có ngày gieo sạ (DAS) → lệch giữa huấn luyện và sử dụng.
- ✅ **Quyết định đã chốt (Q2): 5 giai đoạn chuẩn lấy từ lịch mùa vụ.**
  1. Bỏ cột giai đoạn lấy từ bản tin khỏi tập đặc trưng.
  2. Dùng `giai_doan_mua_vu_tham_chieu` (từ `quy_tac_lich_mua_vu_52_tuan.csv`), quy về đúng 5 giá trị: `Ma`, `De_nhanh`, `Lam_dong`, `Tro`, `Chin`.
  3. Giá trị ghép của tuần gối vụ (ví dụ `Tro_chin / Ma`, `De_nhanh / Lam_dong`, `Ma / De_nhanh`) → lấy giai đoạn **của vụ chính**; thông tin gối vụ giữ ở cờ `la_giai_doan_chuyen_vu` (và `mua_vu_goi_dau`).
  4. Thêm `assert df['giai_doan_lua'].nunique() <= 5` và `assert set(df['giai_doan_lua']) <= {'Ma','De_nhanh','Lam_dong','Tro','Chin'}`.
  5. ✅ Quy tắc ánh xạ các giá trị không khớp 1–1 đã chốt (Mục 5, R1):

     | Giá trị lịch mùa vụ | Giá trị chuẩn |
     | :--- | :--- |
     | `Ma`, `De_nhanh`, `Lam_dong` (đơn) | Giữ nguyên |
     | `Tro_chin` (kể cả vế vụ chính của `Tro_chin / Ma`) | Chia theo vị trí tuần trong khoảng `Tro_chin` liên tiếp của mỗi vụ: nửa đầu = `Tro`, nửa sau = `Chin` |
     | `De_nhanh / Lam_dong`, `Ma / De_nhanh` (cờ chuyển vụ = 0) | Chia theo vị trí tuần trong khoảng: nửa đầu = vế trước, nửa sau = vế sau |
     | `Ma / Hoi_xanh` | `Ma` |
     | `Lam_dat_Gieo_ma` (ĐBSH tuần 1–4) | `Ma` (đang có mạ trên ruộng mạ) |
     | `Thu_hoach / Gieo_ma` (vế vụ chính `Thu_hoach`) | `Chin` |
     | `Cay_vu_dong / Lam_ai` (`Nghi_dong`) | Không ánh xạ – đã loại ở bước lọc nghỉ đông |

### 🔴 L3. Nhãn `Khong_benh` lệch mạnh theo vùng do cách bản tin đưa tin (Reporting Bias)

- **Bằng chứng:**

  | Vùng | Có bệnh | `Khong_benh` | Tỉ lệ `Khong_benh` |
  | :--- | :---: | :---: | :---: |
  | ĐBSCL | 457 | 58 | 11% |
  | ĐBSH | 89 | 339 | 79% |

  - Riêng Hải Dương (file sạch): 134/138 dòng là `Khong_benh`; Đạo ôn = 0.
  - Script `04` gán `Khong_benh` khi **tên tỉnh không xuất hiện** trong đoạn mô tả bệnh của bản tin VFA (dòng 251–267). Bản tin VFA (Hiệp hội Lương thực) tập trung vào ĐBSCL nên các tỉnh ĐBSH ít được nhắc tên.
  - Điều này **trái với quy tắc** chính nhóm đặt ra ở kế hoạch, Mục 5.3: *"Không có bài báo không đồng nghĩa với ruộng lúa không có bệnh"*.
- **Tác động:** Mô hình sẽ học "tỉnh/vùng nào → nhãn gì" (qua `ma_tinh`, `ma_vung`, `vi_do`, `kinh_do`, `cap_nhiem_*`) thay vì học từ thời tiết. Độ chính xác cao trên giấy nhưng không có giá trị dự báo thật.
- ✅ **Quyết định đã chốt (Q3): Bổ sung nguồn nhãn cho ĐBSH rồi mới huấn luyện.**
  1. Thu thập thêm bản tin/thông báo SVGH cấp tỉnh cho 3 tỉnh ĐBSH từ: Chi cục Trồng trọt & BVTV (nay thuộc **Hưng Yên** mới – khu vực Thái Bình, **Ninh Bình** mới – khu vực Nam Định, **TP. Hải Phòng** mới – khu vực Hải Dương) và **Cục Trồng trọt & BVTV** (`ppd.gov.vn`, phần "Các tỉnh phía Bắc").
  2. Áp dụng đúng quy tắc Mục 5.3 của kế hoạch: nhãn "không có bệnh" (4 cờ = 0) **tin cậy cao** chỉ đến từ tuần có **bản tin định kỳ của chính tỉnh đó** mà không ghi nhận bệnh.
  2b. ✅ (R2) Tuần ĐBSH chỉ có bản tin VFA không nhắc tên tỉnh → **giữ lại**, gắn `do_tin_cay_nhan = 'thap'`. Huấn luyện chính chỉ dùng dòng `do_tin_cay_nhan = 'cao'`; thêm một thử nghiệm phụ có cả dòng tin cậy thấp để so sánh.
  3. Thêm cột `nguon_nhan` cho mỗi dòng (`vfa`, `chi_cuc_tinh`, `cuc_ttbvtv`, `bao_chi`) để truy vết và đánh giá theo nguồn.
  4. Sau khi bổ sung, kiểm tra lại tỉ lệ dòng không bệnh theo vùng; vẫn ghi rõ hạn chế còn lại trong báo cáo.
  5. Ánh xạ huyện → tỉnh gốc theo `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` cho văn bản sau 07/2025.
  6. ✅ (R3) Phương án dự phòng: dành **tối đa 1 tuần** thu thập bổ sung. Nếu tỉnh nào có **< 1 năm bản tin liên tục** thì coi là không đủ → vẫn giữ 2 vùng trong 1 mô hình, ghi rõ hạn chế và báo cáo kết quả tách riêng từng vùng.

### 🟠 L4. Tập Test quá nhỏ và thiếu lớp

- **Bằng chứng:**
  - `y_test` có 178 dòng: `Khong_benh` 86, `Dao_on` 74, `Lem_lep_hat` 12, `Bac_la` 6, `Kho_van` **0**.
  - `Kho_van` chỉ có ở 2022 (27) và 2023 (12).
  - Dữ liệu 2025 chỉ có 14 tuần (71 dòng), 2026 chỉ có 4 tuần (14 dòng); ngày cuối cùng là `2026-09-07`.
  - 38/174 tuần không đủ 6 tỉnh.
- **Tác động:** Không đo được Recall/F1 của Khô vằn; F1 của Bạc lá dựa trên 6 mẫu → rất dao động, không đáng tin.
- **Hướng xử lý:**
  - Dùng **kiểm định chéo theo thời gian** (`TimeSeriesSplit` theo tuần, hoặc bỏ ra từng năm – leave-one-year-out) làm **kết quả chính**; tập Test cố định chỉ là kết quả phụ.
  - Báo cáo Macro-F1 chỉ trên các lớp có mặt và ghi rõ số mẫu mỗi lớp.

### 🟠 L5. Đặc trưng giống lúa chỉ là bản sao của mã vùng

- **Bằng chứng:** 4 cột `cap_nhiem_*_tb_giong_vung` chỉ có **1 giá trị cho mỗi vùng** (ví dụ Đạo ôn: ĐBSCL = 5.36, ĐBSH = 4.55).
- **Tác động:** Không mang thông tin giống lúa thật; tăng đa cộng tuyến với `ma_vung`; báo cáo dễ bị hiểu nhầm là "mô hình đã học theo giống lúa".
- **Hướng xử lý:** Bỏ 4 cột này khỏi đầu vào mô hình ML; giữ yếu tố giống lúa ở **tầng hậu xử lý cá thể hóa** (Bước 3 trong tài liệu 07) và ghi rõ đây là quy tắc, không phải học từ dữ liệu.

### 🟠 L6. Đặc trưng định danh vị trí bị trùng lặp

- **Bằng chứng:** `vi_do`, `kinh_do` chỉ có 6 cặp giá trị = 6 tỉnh; `ma_vung_DBSCL`/`ma_vung_DBSH` suy ra hoàn toàn từ `ma_tinh_*`.
- **Tác động:** Tăng khả năng mô hình "nhớ tỉnh" (làm L3 nặng hơn).
- ✅ **Quyết định đã chốt (Q3b): Chạy so sánh có/không có biến vị trí (ablation), chọn theo kết quả.**
  - Luôn bỏ `vi_do`, `kinh_do` (trùng hoàn toàn với mã tỉnh).
  - Chạy tối thiểu 3 cấu hình với cùng thiết kế kiểm định chéo theo thời gian:
    - **C0 – Baseline vị trí:** chỉ `ma_tinh` + mùa vụ + tuần (không thời tiết).
    - **C1 – Đầy đủ:** thời tiết + mùa vụ + giai đoạn + cùng kỳ + `ma_tinh`.
    - **C2 – Không vị trí:** như C1 nhưng bỏ `ma_tinh` và `ma_vung`.
  - ✅ (R4) Tiêu chí chọn: **PR-AUC trung bình 4 bệnh (macro)** trên kiểm định chéo theo thời gian. Nếu C1 và C2 chênh nhau **< 0,02** → chọn **C2** (không biến vị trí). C1/C2 phải vượt C0 mới chứng minh thời tiết có đóng góp.

### 🟡 L7. Cột hằng số và giá trị lạ sau mã hóa

- `giai_doan_lua_Tro_chin` và `nhan_benh_cung_ky_nam_truoc_Vang_lun` không đổi giá trị trên `X_train`.
- `nhan_benh_cung_ky_nam_truoc` vẫn còn giá trị `Vang_lun` (1 dòng) dù lớp này đã bị loại khỏi nhãn.
- **Hướng xử lý:** Loại cột có phương sai 0 sau khi chia tập (dùng `VarianceThreshold` trong Pipeline hoặc kiểm tra trên train).
- ✅ **Quyết định đã chốt (Q4):** Thay cột `nhan_benh_cung_ky_nam_truoc` bằng **4 cột cờ cùng kỳ năm trước** `cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep` (tính trên cửa sổ `[W-1, W, W+1]` năm `T-1` từ nhãn đa nhãn mới). `Vang_lun` không thuộc 4 bệnh mục tiêu nên tự động bị bỏ qua.
  - ✅ (R5) Năm đầu chuỗi (không có năm trước): điền 4 cờ `cung_ky_co_* = 0` và thêm cột `cung_ky_khong_co_du_lieu = 1` (các năm sau = 0).

### 🟡 L8. Mã hóa One-Hot trên toàn bộ dữ liệu trước khi chia tập

- **Bằng chứng:** Notebook P1, Ô 17: `pd.get_dummies(df_clean[feature_cols], ...)` chạy trên toàn bộ 921 dòng rồi mới tách train/test.
- **Tác động:** Rò rỉ nhẹ (danh sách hạng mục của tập Test lộ vào Train); khi dự báo thực tế gặp hạng mục mới sẽ lỗi số cột.
- **Hướng xử lý:** Dùng `sklearn.pipeline.Pipeline` + `ColumnTransformer` + `OneHotEncoder(handle_unknown='ignore')`, chỉ `fit` trên train; lưu cả pipeline bằng `joblib`.

### 🟡 L9. Biến thời gian mang tính chu kỳ đang để dạng số tuyến tính

- `tuan_trong_nam` (1–53) và `thang_uoc_tinh` (1–12): tuần 52 và tuần 1 thực tế gần nhau nhưng mô hình coi là xa nhau.
- **Hướng xử lý:** Mã hóa `sin/cos` (ví dụ `sin(2π·tuan/52)`, `cos(2π·tuan/52)`).

### 🟡 L10. Quy tắc khử trùng lặp thiên về nhãn có bệnh

- Bước 3 sắp xếp ưu tiên `co_bung_phat_benh_tho = 1` khi trùng khóa `(ma_tinh, nam, tuan_trong_nam)` → 20 dòng bị loại luôn là dòng `Khong_benh` nếu có xung đột.
- **Hướng xử lý (theo Q1 đa nhãn):** Khi trùng khóa `(ma_tinh, nam, tuan_trong_nam)`, **gộp theo phép hợp (OR)** 4 cờ bệnh từ các nguồn thay vì chọn 1 dòng; các cột thời tiết giống nhau nên giữ nguyên; ghi danh sách nguồn vào `nguon_nhan`.

### 🟡 L11. File không liên quan trong thư mục dự án

- `Bản sao của P1_Chuanbi_dulieu_diabetes.ipynb` (4 MB) ở thư mục gốc không thuộc đề tài.
- ✅ **Quyết định đã chốt (Q6):** Chuyển vào thư mục `tham_khao/` và thêm `tham_khao/` vào `.gitignore`.

---

## 2. Lỗi tiềm ẩn khi dùng tập dữ liệu trong tương lai (triển khai / cập nhật)

### 🔵 T1. Lệch giữa dữ liệu huấn luyện và dữ liệu khi sử dụng (Train–Serve Skew)

| Đặc trưng | Lúc huấn luyện | Lúc dùng thật (Streamlit) | Rủi ro |
| :--- | :--- | :--- | :--- |
| Giai đoạn lúa | Lấy từ bản tin / lịch mùa vụ cấp vùng | Tính từ ngày gieo sạ (DAS) của thửa ruộng | Hai cách tính cho kết quả khác nhau → đầu vào lệch phân phối. |
| Thời tiết | Open-Meteo **Archive** (tái phân tích ERA5) | Dữ liệu gần nhất (archive có độ trễ vài ngày, hoặc dùng Forecast API) | Sai số hệ thống giữa 2 nguồn; vài ngày gần nhất có thể trống. |
| `so_gio_uot_la_ban_dem` | Tính từ chuỗi giờ trong script `02` | Phải tính lại đúng công thức | Nếu code app viết lại khác → sai đặc trưng quan trọng nhất của Đạo ôn. |
| `nhan_benh_cung_ky_nam_truoc` | Có giá trị `Chua_ro` (chỉ năm 2021) | Không bao giờ còn `Chua_ro` | Mô hình học một hạng mục không còn tồn tại. |

- **Hướng xử lý:** Viết **một module Python dùng chung** (ví dụ `src/tinh_dac_trung.py`) cho cả Notebook huấn luyện và App; kiểm thử so khớp đặc trưng app tạo ra với đặc trưng trong file sạch cho cùng một (tỉnh, tuần).

### 🔵 T2. Khác biệt cấp độ không gian: nhãn cấp tỉnh/vùng – dự báo cấp thửa ruộng

- Nhãn là "tỉnh có được nhắc tên trong bản tin quốc gia hay không", thời tiết là 1 điểm lưới ERA5 (~9 km) mỗi tỉnh.
- App lại hứa hẹn dự báo cho **thửa ruộng** cụ thể.
- **Hướng xử lý:** Trong báo cáo và giao diện, ghi rõ đầu ra là **"nguy cơ cấp tỉnh trong tuần"**; tầng cá thể hóa giống lúa/DAS chỉ là điều chỉnh theo quy tắc, chưa được kiểm chứng bằng dữ liệu thửa ruộng.

### 🔵 T3. Nguồn nhãn có thể cạn hoặc đổi định dạng

- Số bản tin giảm mạnh: 2024 có 231 dòng, 2025 còn 71 dòng, 2026 còn 14 dòng.
- Regex trong script `04` phụ thuộc cấu trúc văn bản VFA (`Diện tích nhiễm`, `Các tỉnh Bắc bộ`…); chỉ cần VFA đổi mẫu bản tin là bóc tách sai mà **không báo lỗi**.
- Sau sáp nhập hành chính 07/2025, bản tin dùng tên tỉnh mới (An Giang mới, Hưng Yên mới, Ninh Bình mới, Hải Phòng mới) → từ khóa tỉnh cũ có thể không khớp, dẫn tới gán `Khong_benh` sai.
- **Hướng xử lý:**
  - Kiểm tra `kw_list` của `TARGET_PROVINCES` đã bao gồm tên huyện theo bảng `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` chưa.
  - Thêm kiểm tra tự động: mỗi bản tin phải tìm thấy ít nhất 1 khối bệnh; tỉ lệ `Khong_benh` theo tháng vượt ngưỡng thì cảnh báo.
  - Đánh dấu cột `nguon_nhan` / `phien_ban_regex` cho mỗi dòng để truy vết.

### 🔵 T4. Trôi dạt dữ liệu theo thời gian (Concept / Data Drift)

- Cơ cấu giống lúa, thời vụ né mặn, biến đổi khí hậu thay đổi qua các năm; chỉ có ~4 năm dữ liệu liên tục (2021–2024).
- Phân bố nhãn theo năm đã dao động mạnh (ví dụ `Bac_la`: 77 dòng năm 2022 → 14 năm 2024 → 1 năm 2025).
- **Hướng xử lý:** Đánh giá theo từng năm; lên lịch huấn luyện lại khi có dữ liệu mới; theo dõi phân bố đặc trưng thời tiết đầu vào so với tập train.

### 🔵 T5. Lớp hiếm không đủ để học ổn định

- `Kho_van` 39 mẫu (chỉ 2 năm), `Lem_lep_hat` 51 mẫu (theo nhãn chính hiện tại). Mô hình dễ học thuộc lòng các tuần cụ thể.
- **Hướng xử lý:** `class_weight='balanced'`; ưu tiên mô hình đơn giản/regularize mạnh; nếu chọn Phương án A (L1), số mẫu dương của từng bệnh sẽ tăng đáng kể.

### 🔵 T6. Phụ thuộc phiên bản thư viện và đường dẫn

- One-Hot bằng `get_dummies` → thứ tự/số cột phụ thuộc dữ liệu đầu vào; app gặp hạng mục khác là lệch cột.
- **Hướng xử lý:** Đóng gói toàn bộ tiền xử lý + mô hình trong một `Pipeline`; cố định phiên bản trong `requirements.txt`; lưu danh sách cột đặc trưng kèm mô hình.

---

## 3. Lộ trình xử lý (đã cập nhật theo quyết định Q1–Q6, R1–R6)

| Thứ tự | Việc cần làm | Lỗi giải quyết | Nơi sửa |
| :-: | :--- | :--- | :--- |
| 0 | Sao lưu `data/05_nhan_dich_hai_lua/` và `data/08_bo_du_lieu_tong_hop_giua_ky/` hiện tại | – | Thư mục `data/` |
| 1 | Chuyển file notebook diabetes vào `tham_khao/`, thêm `tham_khao/` vào `.gitignore` | L11 | Thư mục gốc |
| 2 | **Sửa script `04`:** lưu đủ 4 cờ bệnh cho mỗi dòng (bỏ `matched_diseases[0]` làm nhãn), cập nhật từ khóa tỉnh/huyện sau sáp nhập theo `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv`, bóc tách giai đoạn theo tỉnh, thêm cột `nguon_nhan`, thêm kiểm tra tự động (mỗi bản tin phải tìm thấy ≥ 1 khối bệnh) | L1, T3 | `scripts/04_...py` |
| 3 | **Bổ sung nguồn nhãn ĐBSH** (Chi cục TT&BVTV Hưng Yên / Ninh Bình / Hải Phòng mới, Cục TT&BVTV) trong **tối đa 1 tuần**; thêm cột `do_tin_cay_nhan` (R2, R3) | L3 | `scripts/04_...py` (hoặc script mới) |
| 4 | **Sửa script `02`/`06`:** tính 4 cờ cùng kỳ năm trước `cung_ky_co_*` theo cửa sổ `[W-1, W, W+1]`; ghép 4 cột nhãn mới vào file tổng hợp | L7 (Q4) | `scripts/02_...py`, `scripts/06_...py` |
| 5 | **Chạy lại toàn bộ chuỗi** `04 → 06` để sinh lại file thô `08` | – | – |
| 6 | **Sửa Notebook P1:** gộp trùng theo OR, chuẩn hóa 5 giai đoạn từ lịch mùa vụ theo bảng R1, đo tỉ lệ khớp với giai đoạn bản tin (R6), bỏ `cap_nhiem_*` / `vi_do` / `kinh_do` / cột hằng số, mã hóa sin/cos, chuyển One-Hot + Scaler vào `Pipeline`, thêm `assert` | L2, L5, L6, L7, L8, L9, L10 | `notebooks/P1_...ipynb` |
| 7 | Xuất lại `09_du_lieu_sach_huan_luyen/` với `y` dạng 4 cột nhị phân | L1 | Notebook P1 |
| 8 | Thiết kế đánh giá ở Notebook P2: kiểm định chéo theo thời gian, ablation C0/C1/C2 chọn theo macro PR-AUC (R4), đánh giá theo từng bệnh và từng vùng, thử nghiệm phụ có nhãn tin cậy thấp (R2) | L3, L4, L6 | `notebooks/P2_...ipynb` |
| 9 | **Cập nhật báo cáo:** toàn bộ số liệu (1.008 dòng, 524/484, 921 × 48, phân bố nhãn…) sẽ thay đổi sau khi chạy lại; đổi mô tả bài toán sang đa nhãn; thêm mục "Hạn chế dữ liệu & hướng xử lý" | L3, T2, T3 | `BAO_CAO_GIUA_KY.md`, tài liệu kỹ thuật 07 |
| 10 | Viết module tính đặc trưng dùng chung cho Notebook và App | T1 | `src/` (mới) |

> [!WARNING]
> Chạy lại script `04` sẽ cào lại dữ liệu từ web: nội dung các trang có thể đã thay đổi so với lần thu thập trước. Nên **sao lưu** thư mục `data/05_nhan_dich_hai_lua/` và `data/08_bo_du_lieu_tong_hop_giua_ky/` hiện tại trước khi chạy, để còn đối chiếu với số liệu trong báo cáo giữa kỳ.

---

## 4. Quyết định đã chốt của nhóm

| Câu hỏi | Lựa chọn của nhóm | Ảnh hưởng tới |
| :--- | :--- | :--- |
| **Q1 – Dạng bài toán** | **Đa nhãn:** 4 cột nhị phân `co_dao_on` / `co_bac_la` / `co_kho_van` / `co_lem_lep`, mỗi bệnh 1 xác suất riêng. | L1, L10, T5, cách đánh giá ở P2 |
| **Q2 – Giai đoạn lúa** | **5 giai đoạn chuẩn** (`Ma`, `De_nhanh`, `Lam_dong`, `Tro`, `Chin`) lấy từ lịch mùa vụ; giá trị ghép lấy giai đoạn của vụ chính + giữ cờ `la_giai_doan_chuyen_vu`. | L2, T1 |
| **Q3 – Lệch nhãn ĐBSH** | **Bổ sung nguồn nhãn ĐBSH** (Chi cục BVTV Hưng Yên / Ninh Bình / Hải Phòng, Cục TT&BVTV) rồi mới huấn luyện. | L3, T3 |
| **Q3b – Biến vị trí** | **Ablation:** chạy so sánh có và không có biến vị trí, chọn theo kết quả. | L6, thiết kế P2 |
| **Q4 – `Vang_lun` cùng kỳ** | **Thay bằng 4 cột cờ cùng kỳ năm trước** (`cung_ky_co_dao_on`…); `Vang_lun` tự động bị bỏ qua. | L7 |
| **Q5 – Phạm vi sửa** | **Sửa cả script `04`** (cách chọn nhãn, từ khóa tỉnh, giai đoạn theo tỉnh) và **chạy lại toàn bộ** `04 → 06 → P1`. | Lộ trình Mục 3, số liệu báo cáo |
| **Q6 – File notebook diabetes** | **Chuyển vào `tham_khao/`** và thêm vào `.gitignore`. | L11 |

---

## 5. Quyết định chi tiết đã chốt (R1–R6, phát sinh từ Mục 4)

| Điểm | Nội dung | Lựa chọn của nhóm | Áp dụng tại |
| :--- | :--- | :--- | :--- |
| **R1a** | Giá trị `Tro_chin` của lịch mùa vụ (kể cả vế vụ chính của `Tro_chin / Ma`) | Chia theo vị trí tuần trong khoảng `Tro_chin` liên tiếp của mỗi vụ: **nửa đầu = `Tro`, nửa sau = `Chin`**. | L2 – Notebook P1 |
| **R1b** | Giá trị chuyển tiếp trong cùng vụ `De_nhanh / Lam_dong`, `Ma / De_nhanh` (cờ chuyển vụ = 0) | Chia theo vị trí tuần: **nửa đầu khoảng = vế trước, nửa sau = vế sau**. | L2 – Notebook P1 |
| **R1c** | `Ma / Hoi_xanh`, `Lam_dat_Gieo_ma`, `Thu_hoach` (của `Thu_hoach / Gieo_ma`) | `Ma / Hoi_xanh` → `Ma`; `Thu_hoach` → `Chin`; `Lam_dat_Gieo_ma` → `Ma` (đang có mạ trên ruộng mạ). | L2 – Notebook P1 |
| **R2** | Tuần ĐBSH chỉ có bản tin VFA (không nhắc tên tỉnh, không có bản tin cấp tỉnh) | **Giữ lại**, thêm cột `do_tin_cay_nhan` (`cao` / `thap`); huấn luyện chính chỉ trên nhãn tin cậy cao, thử nghiệm phụ có thêm nhãn tin cậy thấp. | L3 – script `04`, Notebook P1, P2 |
| **R3a** | Phương án dự phòng nếu không đủ bản tin cấp tỉnh ĐBSH | **Vẫn giữ 2 vùng trong 1 mô hình**, ghi rõ hạn chế + báo cáo kết quả tách riêng từng vùng. | L3 – P2, báo cáo |
| **R3b** | Ngưỡng "không đủ" và thời gian thu thập bổ sung | Ngưỡng: **< 1 năm bản tin liên tục / tỉnh**; thời gian tối đa: **1 tuần**. | L3 – lộ trình bước 3 |
| **R4a** | Chỉ số chính chọn cấu hình ablation C0 / C1 / C2 | **PR-AUC trung bình 4 bệnh (macro)** trên kiểm định chéo theo thời gian. | L6 – P2 |
| **R4b** | C1 và C2 chênh nhau rất ít | Chênh **< 0,02** → chọn **C2** (không biến vị trí). | L6 – P2 |
| **R5** | 4 cờ cùng kỳ năm trước cho năm đầu chuỗi | **Điền 0** và thêm cột **`cung_ky_khong_co_du_lieu = 1`**. | L7 – script `02`/`06`, Notebook P1 |
| **R6** | Giai đoạn bóc tách theo tỉnh từ bản tin (script `04`) | **Chỉ là cột tham khảo:** dùng để kiểm chứng / hiệu chỉnh lịch mùa vụ (đo tỉ lệ khớp), **không đưa vào mô hình**. | L2 – script `04`, Notebook P1 |

### 5.1. Quy ước kỹ thuật khi triển khai (để thống nhất cách code)

- **Khoảng liên tiếp (R1a, R1b):** xác định theo từng `(ma_vung, mua_vu_chinh)` trên bảng 52 tuần; ✅ nếu số tuần trong khoảng là số lẻ, tuần chính giữa được gán vào **nửa đầu** (đã được nhóm xác nhận). Ví dụ: khoảng `Tro_chin` gồm 5 tuần → **3 tuần đầu = `Tro`**, **2 tuần sau = `Chin`**. ✅ Quy ước này áp dụng cho cả `De_nhanh / Lam_dong` và `Ma / De_nhanh` (đã được nhóm xác nhận): khoảng lẻ thì vế trước nhận tuần chính giữa. Ví dụ: khoảng `De_nhanh / Lam_dong` gồm 5 tuần → 3 tuần đầu = `De_nhanh`, 2 tuần sau = `Lam_dong`; khoảng `Ma / De_nhanh` gồm 5 tuần → 3 tuần đầu = `Ma`, 2 tuần sau = `De_nhanh`.
- **Thứ tự áp dụng:** chuẩn hóa giai đoạn ngay trên bảng `quy_tac_lich_mua_vu_52_tuan.csv` (thêm cột `giai_doan_chuan`), sau đó mới ghép vào dữ liệu – để App dùng chung đúng một bảng (giảm rủi ro T1).
- **Cột `do_tin_cay_nhan`:** `cao` = có bản tin định kỳ của chính tỉnh, hoặc bản tin VFA/Cục có nhắc tên tỉnh; `thap` = chỉ có bản tin VFA không nhắc tên tỉnh.
- **Kiểm tra tỉ lệ khớp (R6):** báo cáo % tuần mà giai đoạn bản tin trùng `giai_doan_chuan` của lịch mùa vụ, theo từng vùng – đưa vào mục "Chứng minh quy trình làm sạch" của báo cáo.
