# TÀI LIỆU KỸ THUẬT 00: TỔNG QUAN KIẾN TRÚC & QUY TRÌNH XÂY DỰNG BỘ DỮ LIỆU

## 1. Mục tiêu & Bài toán Kỹ thuật Dữ liệu (Data Engineering Scope)

Dự án hướng tới xây dựng **Hệ thống AI Đa tầng (2-Stage Multimodal System): Dự báo sớm nguy cơ cấp vùng/thửa ruộng kết hợp Chẩn đoán xác nhận bằng ảnh thực địa** tại hai vùng trọng điểm lương thực lớn nhất Việt Nam:
* **Đồng bằng sông Cửu Long (`DBSCL`):** Kiên Giang, An Giang, Đồng Tháp *(Khí hậu nhiệt đới gió mùa cận xích đạo, thâm canh 3 vụ lúa/năm)*.
* **Đồng bằng sông Hồng (`DBSH`):** Thái Bình, Nam Định, Hải Dương *(Khí hậu nhiệt đới gió mùa có mùa đông lạnh và mưa phùn nồm ẩm đầu xuân, canh tác 2 vụ lúa/năm)*.

Hệ thống tích hợp **2 tầng mô hình bổ trợ lẫn nhau**:
* **Tầng 1 (Dự báo Sớm – Tabular Time-Series + Nông học cấp thửa ruộng):** Kết hợp vị trí sinh thái, chuỗi khí tượng – đất theo ngày/giờ, lịch mùa vụ, biến trễ cùng kỳ năm trước, nhãn dịch hại tuần cùng **đặc tính kháng bệnh của 22 giống lúa chủ lực (thang IRRI 1–9) và kỹ thuật canh tác** để dự báo sớm nguy cơ trước 7–14 ngày.
* **Tầng 2 (Chẩn đoán Hiện trường – Computer Vision + Hợp nhất Bayes):** Sử dụng bộ dữ liệu ảnh bệnh lúa & rối loạn dinh dưỡng thu thập thực địa tại Việt Nam kết hợp xác suất tiên nghiệm từ Tầng 1 (*Log-Linear Bayesian Late Fusion*) để chốt kết luận chính xác tại thửa ruộng.

Bộ tài liệu kỹ thuật này ghi lại toàn bộ quá trình **thẩm định nguồn, phát hiện và xử lý sai số thực nghiệm, thiết kế pipeline thu thập tự động, bóc tách văn bản (NLP Regex) và chuẩn hóa cấu trúc dữ liệu** đã thực hiện.

---

## 2. Danh mục Bộ Tài liệu Kỹ thuật

Bộ tài liệu kỹ thuật được chia thành **6 chuyên đề độc lập** trong thư mục `tai_lieu_ky_thuat/`:

| Mã tài liệu | Tên tệp | Nội dung kỹ thuật trọng tâm |
| :---: | :--- | :--- |
| **00** | `00_tong_quan_kien_truc_va_quy_trinh_du_lieu.md` | Kiến trúc tổng thể 2 tầng, sơ đồ luồng dữ liệu (Data Pipeline), triết lý lưu trữ phân tách và quy ước đặt tên chuẩn hóa. |
| **01** | `01_tham_dinh_toa_do_khong_gian_va_dia_gioi_2025.md` | Phân tích lỗi tọa độ đô thị/mép biển, lỗi trùng ô lưới khí tượng ERA5 và quy tắc ánh xạ 64 huyện sau sáp nhập tỉnh 2025. |
| **02** | `02_ky_thuat_thu_thap_khi_tuong_va_bien_tre_cung_ky.md` | Kỹ thuật gọi API Open-Meteo & NASA POWER, tính giờ ướt lá ban đêm từ chuỗi `hourly`, xử lý Cold-Start Lag và cửa sổ trượt `W±1`. |
| **03** | `03_ky_thuat_khai_thac_nguon_va_boc_tach_nhan_benh.md` | Quá trình lọc link chết, khai thác API ẩn của VFA, cào đa kênh (PPD, Báo Nông nghiệp, Khuyến nông), thuật toán Regex bóc tách nhãn bệnh và chống thiên lệch báo chí. |
| **04** | `04_kiem_dinh_chat_luong_va_huong_dan_ghep_noi_ml.md` | Thống kê kiểm định chất lượng (Data QA), phân tích tương phản dịch tễ Bắc – Nam và hướng dẫn ghép nối (`join`) chống rò rỉ dữ liệu (`Data Leakage`). |
| **05** | `05_kien_truc_2_tang_ket_hop_du_bao_va_chan_doan_anh.md` | Thiết kế Kiến trúc AI 2 tầng: Cá thể hóa Tầng 1 (22 giống lúa + canh tác + DAS), Bộ ảnh thực địa Tầng 2 (7 lớp bệnh & N-P-K) và Công thức hợp nhất Bayes. |

---

## 3. Sơ đồ Luồng Thu thập & Xử lý Dữ liệu Tổng thể (End-to-End Pipeline)

```mermaid
flowchart TD
    subgraph S1["Giai đoạn 1: Thẩm định Không gian & Hành chính"]
        A1["6 Tọa độ thô ban đầu<br/>(Nội thành / Sát biển)"] -->|"Kiểm tra OSM & Lưới ERA5 (~9km)"| A2["Hiệu chỉnh về Tâm 6 cụm huyện chuyên canh lúa"]
        A2 --> D1[("01_vi_tri_dia_ly/<br/>thong_tin_6_tinh_trong_lua.csv<br/>anh_xa_64_huyen_..._2025.csv")]
    end

    subgraph S2["Giai đoạn 2: Khai thác Khí tượng & Nông học (2019–2026)"]
        D1 -->|"Kéo daily + hourly RH"| B1["Open-Meteo Archive API<br/>(ERA5-Land)"]
        D1 -->|"Kéo Agroclimatology"| B2["NASA POWER REST API<br/>(Vệ tinh đối chiếu)"]
        B1 --> D2[("02_thoi_tiet_moi_truong/<br/>17.346 dòng Open-Meteo<br/>17.346 dòng NASA POWER")]
        B2 --> D2
        C1["Quy chuẩn Cục TT&BVTV + VFA"] --> D3[("03_lich_mua_vu/<br/>quy_tac_lich_mua_vu_52_tuan.csv<br/>18 báo cáo tiến độ VFA")]
        D2 -->|"Gộp tuần ISO & Trượt cửa sổ W±1"| D4[("04_du_lieu_cung_ky_nam_truoc/<br/>2.478 dòng tuần<br/>2.166 dòng cùng kỳ YoY")]
    end

    subgraph S3["Giai đoạn 3: Khai thác Đa nguồn & Bóc tách Nhãn Dịch hại"]
        E1["VFA WordPress JSON API<br/>(168 Bản tin tuần SVGH quốc gia)"] --> F1["Lưu trữ nguyên bản JSON/CSV<br/>theo từng nguồn riêng biệt"]
        E2["Cục TT&BVTV (ppd.gov.vn)<br/>(ASP.NET Postback + File PDF/DOC)"] --> F1
        E3["Báo Nông nghiệp & Khuyến nông<br/>(105 bài báo chuyên ngành)"] --> F1
        F1 -->|"NLP Regex Parser<br/>(Mục II Thực nhiễm & Mục III Dự báo)"| D5[("05_nhan_dich_hai_lua/<br/>1.008 dòng tuần-tỉnh (524 bệnh / 484 an toàn)<br/>38 sự kiện báo chí bổ sung")]
        E4["Zenodo REST API<br/>(Records 21972083, 10399258, 7000146)"] --> D6[("06_du_lieu_quoc_te_doi_chieu/<br/>366 tuần giám sát Philippines")]
    end

    subgraph S4["Giai đoạn 4: Cá thể hóa Thửa ruộng (Tầng 1) & Chẩn đoán Ảnh (Tầng 2)"]
        G1["Đặc tính 22 Giống lúa VN (IRRI 1-9)<br/>+ Hệ số Canh tác & DAS"] --> D7[("07_giong_lua_va_canh_tac/<br/>3 bảng chuẩn nông học")]
        G2["HuggingFace Apache-2.0<br/>(Ảnh đồng ruộng Việt Nam)"] --> D8[("08_anh_benh_lua_tang_2/<br/>560 ảnh thực địa cân bằng 7 lớp")]
        D5 --> D9[("09_ket_hop_da_tang/<br/>Hợp nhất Xác suất Bayes 2 Tầng")]
        D7 --> D9
        D8 --> D9
    end
```

---

## 4. Triết lý Thiết kế Lưu trữ & Quy ước Kỹ thuật

### 4.1. Nguyên tắc "Phân tách Tầng – Không gộp sớm" (Decoupled Storage Architecture)
Một sai lầm phổ biến trong các dự án Học máy là gộp cứng (`merge`) mọi nguồn dữ liệu vào một file CSV duy nhất ngay lúc cào dữ liệu. Cách làm đó gây ra 3 rủi ro lớn:
1. **Khó truy vết lỗi nguồn (Lineage Loss):** Khi một dòng dữ liệu có giá trị bất thường, không biết lỗi sinh ra từ API khí tượng, từ quy tắc gán lịch mùa vụ hay từ bộ bóc tách văn bản.
2. **Cứng hóa cửa sổ đặc trưng (Fixed Windowing):** Mô hình cây quyết định (XGBoost/LightGBM) có thể cần trung bình trượt `7 ngày`, `10 ngày` hoặc `14 ngày` trước ngày báo cáo; nếu gộp cứng theo một cửa sổ cố định từ đầu sẽ mất khả năng thử nghiệm đặc trưng (Feature Experimentation).
3. **Trộn lẫn mức độ tin cậy của nhãn:** Nhãn từ *Bản tin định kỳ hàng tuần cấp Quốc gia* có tính hệ thống (cho phép suy luận nhãn `Khong_benh`), trong khi nhãn từ *Bài báo thời sự* chỉ phản ánh điểm nóng dịch (chỉ dùng làm nhãn dương bổ trợ, không được suy luận nhãn âm).

Do đó, kho dữ liệu được chia thành **9 thư mục độc lập** (`01_vi_tri_dia_ly` đến `09_ket_hop_da_tang`), và bên trong nhóm thời tiết/cùng kỳ tiếp tục tách thành **6 file riêng cho 6 tỉnh**, nhóm ảnh Tầng 2 tách thành **7 thư mục lớp bệnh riêng**.

### 4.2. Quy ước Chuẩn hóa Định danh Tiếng Việt Không dấu (`snake_case`)
* **Mã hóa ký tự (Encoding):** Toàn bộ tệp CSV sử dụng chuẩn **`UTF-8 with BOM` (`utf-8-sig`)** để đảm bảo hiển thị đúng tiếng Việt trên cả Python (`pandas`/`csv`), R và Microsoft Excel trên Windows mà không bị lỗi font.
* **Tên thư mục, tên file và tên cột:** Chuẩn hóa 100% sang **tiếng Việt không dấu viết thường nối gạch dưới (`snake_case`)**, loại bỏ hoàn toàn các ký hiệu viết tắt khó hiểu của vệ tinh khí tượng (ví dụ: chuyển `PRECTOTCORR` $\rightarrow$ `luong_mua_hieu_chinh_mm`, `ALLSKY_SFC_SW_DWN` $\rightarrow$ `buc_xa_mat_troi_mjm2`, `GWETTOP` $\rightarrow$ `do_am_tang_dat_mat_ty_le`).
* **Đồng bộ khóa kết nối (Primary / Foreign Keys):** Mọi bảng trong hệ thống đều dùng chung bộ tên khóa chuẩn:
  * Khóa không gian: `ma_tinh` (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`), `ma_vung` (`DBSCL`, `DBSH`).
  * Khóa thời gian: `ngay` (`YYYY-MM-DD`), `nam` (`YYYY`), `tuan_trong_nam` (`1..52` theo chuẩn ISO-8601).

---

## 5. Tổng hợp Khối lượng Bộ Dữ liệu Đã Xây dựng

| Phân vùng dữ liệu | Thư mục lưu trữ | Số tệp | Khối lượng bản ghi chính |
| :--- | :--- | :---: | :--- |
| **Nhóm 1: Vị trí & Hành chính** | `data/01_vi_tri_dia_ly/` | 2 CSV | 6 tỉnh trọng điểm + 64 huyện trồng lúa ánh xạ trước/sau 2025 |
| **Nhóm 2: Khí tượng & Đất** | `data/02_thoi_tiet_moi_truong/` | 13 CSV, 1 JSON | **17.346 dòng** Open-Meteo + **17.346 dòng** NASA POWER (01/2019 – 11/2026) |
| **Nhóm 3: Lịch mùa vụ** | `data/03_lich_mua_vu/` | 3 CSV, 1 JSON | 104 quy tắc tuần-vùng + 8 giai đoạn lúa + 18 báo cáo tiến độ VFA |
| **Nhóm 4: Chuỗi tuần & Cùng kỳ** | `data/04_du_lieu_cung_ky_nam_truoc/` | 12 CSV | **2.478 dòng** tổng hợp tuần + **2.166 dòng** đối chiếu cùng kỳ cửa sổ 3 tuần |
| **Nhóm 5: Nhãn dịch hại VN** | `data/05_nhan_dich_hai_lua/` | 6 CSV, 3 JSON, 4 PDF/DOC | **1.008 dòng** nhãn tuần-tỉnh + **38 sự kiện** báo chí + **289 văn bản/bài báo gốc** |
| **Nhóm 6: Đối chiếu quốc tế** | `data/06_du_lieu_quoc_te_doi_chieu/` | 11 CSV, 7 JSON, 2 PDF | **366 tuần** quan trắc thực địa Philippines + tài liệu Bangladesh |
| **Nhóm 7: Giống lúa & Canh tác (Tầng 1+)** | `data/07_giong_lua_va_canh_tac/` | 3 CSV | **22 giống lúa** chủ lực VN (thang IRRI 1–9) + 11 hệ số canh tác + 15 mốc DAS |
| **Nhóm 8: Ảnh bệnh lúa VN (Tầng 2)** | `data/08_anh_benh_lua_tang_2/` | 560 JPG, 1 CSV, 1 JSON | **560 ảnh thực địa** cân bằng 7 lớp (80 ảnh/lớp, mở rộng tới 37.978 ảnh) |
| **Nhóm 9: Hợp nhất 2 Tầng** | `data/09_ket_hop_da_tang/` | 2 CSV, 1 JSON | Bảng ánh xạ nhãn Tầng 1 $\leftrightarrow$ Tầng 2 + Công thức & kịch bản kiểm thử Bayes |
| **Nhóm 10: Gói tổng hợp thô Giữa kỳ** | `data/10_bo_du_lieu_tong_hop_giua_ky/` | 2 CSV, 1 MD | **Bảng 1 (`1.046 dòng × 80 cột`)** + **Bảng 2 (`560 dòng × 31 cột`)** chưa làm sạch để thực hành code tiền xử lý |
| **Tổng cộng** | `data/` + `scripts/` | **71 tệp bảng/JSON + 560 ảnh + 8 script** | **Đầy đủ cả kho dữ liệu nguồn phân tách lẫn gói tổng hợp thô Giữa kỳ** |
