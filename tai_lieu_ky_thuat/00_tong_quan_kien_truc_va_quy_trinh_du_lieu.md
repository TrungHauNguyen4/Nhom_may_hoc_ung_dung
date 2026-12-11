# TÀI LIỆU KỸ THUẬT 00: TỔNG QUAN KIẾN TRÚC & QUY TRÌNH XÂY DỰNG BỘ DỮ LIỆU ĐA NHÃN

## 1. Mục tiêu & Bài toán Kỹ thuật Dữ liệu (Data Engineering Scope)

Dự án hướng tới xây dựng **Hệ thống Học máy Dự báo sớm Đa nhãn (Multi-label Tabular Early Warning System) nguy cơ phát sinh bệnh hại lúa dựa trên dữ liệu khí tượng – mùa vụ và đặc tính thửa ruộng** tại hai vùng trọng điểm lương thực lớn nhất Việt Nam:
* **Đồng bằng sông Cửu Long (`DBSCL`):** Kiên Giang, An Giang, Đồng Tháp *(Khí hậu nhiệt đới gió mùa cận xích đạo, thâm canh 3 vụ lúa/năm)*.
* **Đồng bằng sông Hồng (`DBSH`):** Thái Bình, Nam Định, Hải Dương *(Khí hậu nhiệt đới gió mùa có mùa đông lạnh và mưa phùn nồm ẩm đầu xuân, canh tác 2 vụ lúa/năm)*.

Hệ thống tập trung sâu vào **mô hình Học máy Phân lớp Đa nhãn kết hợp dự báo xác suất trên dữ liệu bảng chuỗi thời gian – không gian (`Tabular Spatio-Temporal Multi-label ML`)**:
* Khi đầu vào gồm **Vị trí tỉnh, Thời điểm mùa vụ (mã hóa lượng giác `sin/cos`), Giai đoạn sinh trưởng chuẩn của lúa (`5` pha), Chuỗi thời tiết – môi trường `7–14` ngày trước đó và Dữ liệu cùng kỳ năm trước**, mô hình Học máy dự báo đồng thời **4 xác suất nguy cơ nền cấp tỉnh trong tuần (`0% – 100%`)** tương ứng với 4 cột nhãn nhị phân độc lập:
  1. `co_dao_on`: Bệnh Đạo ôn (*gộp Đạo ôn lá & Đạo ôn cổ bông*).
  2. `co_bac_la`: Bệnh Bạc lá / Cháy bìa lá.
  3. `co_kho_van`: Bệnh Khô vằn.
  4. `co_lem_lep`: Bệnh Lem lép hạt / Đen lép hạt.
* Các thông tin **Giống lúa (thang kháng bệnh IRRI 1–9), Ngày gieo sạ (`DAS`) và Kỹ thuật canh tác** của nông dân được tích hợp minh bạch ở **tầng hậu xử lý quy tắc nông học**, dùng chung module tính đặc trưng [`src/tinh_dac_trung.py`](../src/tinh_dac_trung.py) để triệt tiêu độ lệch giữa huấn luyện và triển khai (`Train–Serve Skew`).

---

## 2. Danh mục Bộ Tài liệu Kỹ thuật (`tai_lieu_ky_thuat/`)

Bộ tài liệu kỹ thuật gồm **8 chuyên đề (`00` đến `07`)** ghi lại đầy đủ quá trình thu thập, thẩm định, làm sạch và chuẩn bị huấn luyện:

| Mã tài liệu | Tên tệp | Nội dung kỹ thuật trọng tâm |
| :---: | :--- | :--- |
| **00** | [`00_tong_quan_kien_truc_va_quy_trinh_du_lieu.md`](00_tong_quan_kien_truc_va_quy_trinh_du_lieu.md) | Kiến trúc tổng thể Dự báo sớm Đa nhãn, sơ đồ luồng dữ liệu `01 -> 09`, triết lý lưu trữ phân tách và quy ước chuẩn hóa. |
| **01** | [`01_tham_dinh_toa_do_khong_gian_va_dia_gioi_2025.md`](01_tham_dinh_toa_do_khong_gian_va_dia_gioi_2025.md) | Phân tích lỗi tọa độ đô thị/mép biển, lỗi trùng ô lưới khí tượng ERA5 và quy tắc ánh xạ 64 huyện sau sáp nhập tỉnh 07/2025. |
| **02** | [`02_ky_thuat_thu_thap_khi_tuong_va_bien_tre_cung_ky.md`](02_ky_thuat_thu_thap_khi_tuong_va_bien_tre_cung_ky.md) | Kỹ thuật gọi API Open-Meteo & NASA POWER, tính giờ ướt lá ban đêm qua module dùng chung `src/tinh_dac_trung.py`, chuẩn hóa 5 giai đoạn lúa và biến trễ cùng kỳ `W±1`. |
| **03** | [`03_ky_thuat_khai_thac_nguon_va_boc_tach_nhan_benh.md`](03_ky_thuat_khai_thac_nguon_va_boc_tach_nhan_benh.md) | Khai thác VFA REST API (168 bản tin tuần), thu thập bổ sung 89 văn bản ĐBSH, thuật toán Regex bóc tách Đa nhãn 4 cờ bệnh, kiểm định tự động và gắn `do_tin_cay_nhan`. |
| **04** | [`04_kiem_dinh_chat_luong_va_huong_dan_ghep_noi_ml.md`](04_kiem_dinh_chat_luong_va_huong_dan_ghep_noi_ml.md) | Thống kê kiểm định chất lượng (Data QA), phân tích đồng nhiễm đa bệnh & độ lệch vùng, sơ đồ ER và quy tắc thiết kế thực nghiệm Ablation `C0/C1/C2` ở giai đoạn huấn luyện. |
| **05** | [`05_ca_the_hoa_du_bao_thua_ruong_theo_giong_va_ngay_gieo_sa.md`](05_ca_the_hoa_du_bao_thua_ruong_theo_giong_va_ngay_gieo_sa.md) | Kiến trúc tách bạch Dự báo nền cấp tỉnh (ML) & Tầng hậu xử lý quy tắc nông học: nội suy 5 giai đoạn chuẩn từ `DAS` và hiệu chỉnh tỷ số cược (`Odds`) theo 22 giống lúa IRRI 1–9. |
| **06** | [`06_ke_hoach_lam_sach_va_chuan_bi_du_lieu.md`](06_ke_hoach_lam_sach_va_chuan_bi_du_lieu.md) | Đặc tả thiết kế quy trình EDA Đa nhãn, 7 bước làm sạch có `assert` kiểm chứng và đóng gói `sklearn.Pipeline` chống rò rỉ dữ liệu cho `Notebook P1`. |
| **07** | [`07_qua_trinh_lam_sach_va_huong_di_tiep_theo.md`](07_qua_trinh_lam_sach_va_huong_di_tiep_theo.md) | Giải thích chi tiết từng ô code của `P1_Chuanbi_dulieu_benh_lua.ipynb` (23 ô), ý nghĩa 9 tệp đầu ra sạch trong `09_du_lieu_sach_huan_luyen/` và kế hoạch 4 bước tiếp theo. |

---

## 3. Sơ đồ Luồng Thu thập, Tổng hợp & Làm sạch Dữ liệu Tổng thể (`01` $\rightarrow$ `09`)

```mermaid
flowchart TD
    subgraph S1["Giai đoạn 1: Thẩm định Không gian & Hành chính"]
        A1["6 Tọa độ thô ban đầu<br/>(Nội thành / Sát biển)"] -->|"Kiểm tra OSM & Lưới ERA5 (~9km)"| A2["Hiệu chỉnh về Tâm 6 cụm huyện chuyên canh lúa"]
        A2 --> D1[("01_vi_tri_dia_ly/<br/>thong_tin_6_tinh_trong_lua.csv<br/>anh_xa_64_huyen_..._2025.csv")]
    end

    subgraph S2["Giai đoạn 2: Khai thác Khí tượng & Lịch Mùa vụ 5 Pha Chuẩn (2019–2026)"]
        D1 -->|"Kéo daily + hourly RH"| B1["Open-Meteo Archive API<br/>(ERA5-Land)"]
        D1 -->|"Kéo Agroclimatology"| B2["NASA POWER REST API<br/>(Vệ tinh đối chiếu)"]
        B1 --> D2[("02_thoi_tiet_moi_truong/<br/>17.346 dòng Open-Meteo<br/>17.346 dòng NASA POWER")]
        B2 --> D2
        C1["Quy chuẩn Bộ NN&MT + VFA"] --> D3[("03_lich_mua_vu/<br/>quy_tac_lich_mua_vu_52_tuan.csv<br/>(Chuẩn hóa 5 pha giai_doan_chuan)")]
        D2 -->|"Gộp tuần ISO & Trượt cửa sổ W±1"| D4[("04_du_lieu_cung_ky_nam_truoc/<br/>2.478 dòng tuần<br/>2.166 dòng cùng kỳ YoY")]
    end

    subgraph S3["Giai đoạn 3: Khai thác Đa nguồn & Bóc tách Nhãn Dịch hại Đa nhãn"]
        E1["VFA WordPress JSON API<br/>(168 Bản tin tuần SVGH quốc gia)"] --> F1["Kho lưu trữ toàn văn tách biệt 5 nguồn"]
        E2["Cục TT&BVTV + Báo Nông nghiệp<br/>+ Khuyến nông (121 văn bản/bài)"] --> F1
        E3["Thu thập bổ sung Miền Bắc ĐBSH<br/>(89 văn bản Chi cục tỉnh & cổng huyện)"] --> F1
        F1 -->|"NLP Regex v2.0 Đa nhãn + Kiểm định T3"| D5[("05_nhan_dich_hai_lua/<br/>1.008 dòng VFA + 52 dòng Chi cục/Báo chí<br/>(4 cờ bệnh + nguon_nhan + do_tin_cay_nhan)")]
        E4["Zenodo REST API<br/>(Records 21972083, 10399258, 7000146)"] --> D6[("06_du_lieu_quoc_te_doi_chieu/<br/>366 tuần giám sát Philippines")]
    end

    subgraph S4["Giai đoạn 4: Tổng hợp Thô & Làm sạch Đa nhãn (Module dùng chung + Notebook P1)"]
        G1["22 Giống lúa VN (IRRI 1-9)<br/>+ 15 mốc DAS 5 pha + 11 hệ số canh tác"] --> D7[("07_giong_lua_va_canh_tac/<br/>3 bảng hậu xử lý nông học")]
        M1["src/tinh_dac_trung.py<br/>(Module tính đặc trưng dùng chung)"] --> D8
        D1 & D2 & D3 & D4 & D5 & D7 --> D8[("08_bo_du_lieu_tong_hop_giua_ky/<br/>bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv<br/>(1.060 dòng × 98 cột thô)")]
        D8 -->|"Notebook P1 (23 ô): Lọc Nghi_dong, Gộp OR,<br/>Kiểm chứng R6, Temporal Split, sklearn.Pipeline"| D9[("09_du_lieu_sach_huan_luyen/<br/>9 tệp sạch: 931×54 đầy đủ,<br/>Train 479×60, Test 122×60, 4 nhãn y, Pipeline")]
    end
```

---

## 4. Triết lý Thiết kế Lưu trữ & Chống Sai lệch Phương pháp luận

### 4.1. Nguyên tắc "Phân tách Tầng – Truy vết Độ tin cậy – Dùng chung Logic Đặc trưng"
1. **Phân tách nguồn gốc (`01` đến `07`) trước khi tổng hợp (`08`) và làm sạch (`09`):** Giữ nguyên toàn văn JSON/CSV của 5 nguồn tin độc lập giúp bóc tách lại nhãn đa nhãn và kiểm chứng từng câu văn bằng chứng bất cứ lúc nào mà không phụ thuộc trạng thái mạng bên ngoài.
2. **Minh bạch mức độ tin cậy nhãn (`nguon_nhan` & `do_tin_cay_nhan`):** Không gộp mù quáng các tuần không nhắc tên tỉnh ở miền Bắc trong bản tin VFA với nhãn âm tính xác thực. Dữ liệu được gắn rõ `do_tin_cay_nhan = 'cao'` (`601` dòng sạch) để huấn luyện/đánh giá chính và `'thap'` (`330` dòng sạch) để làm thử nghiệm đối chứng.
3. **Đồng bộ tuyệt đối công thức đặc trưng (`src/tinh_dac_trung.py`):** Mọi phép tính giờ ướt lá ban đêm (`20h–08h, RH >= 90%`), cửa sổ trượt `7 & 14 ngày`, biến lượng giác `sin/cos` và nội suy `DAS` sang 5 giai đoạn chuẩn được viết một lần duy nhất trong `src/tinh_dac_trung.py`, loại bỏ hoàn toàn rủi ro lệch công thức khi đưa lên ứng dụng dự báo.

### 4.2. Quy ước Chuẩn hóa Định danh Tiếng Việt Không dấu (`snake_case`)
* **Mã hóa ký tự (Encoding):** Toàn bộ tệp CSV sử dụng chuẩn **`UTF-8 with BOM` (`utf-8-sig`)** tương thích hoàn toàn với cả Python (`pandas`/`csv`), R và Microsoft Excel trên Windows.
* **Khóa kết nối đồng bộ:** Khóa không gian `ma_tinh` (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`), `ma_vung` (`DBSCL`, `DBSH`); khóa thời gian `ngay` (`YYYY-MM-DD`), `nam` (`YYYY`), `tuan_trong_nam` (`1..52` chuẩn ISO-8601).

---

## 5. Tổng hợp Khối lượng Bộ Dữ liệu Đã Xây dựng

| Phân vùng dữ liệu | Thư mục lưu trữ | Số tệp | Khối lượng bản ghi chính |
| :--- | :--- | :---: | :--- |
| **Nhóm 1: Vị trí & Hành chính** | `data/01_vi_tri_dia_ly/` | 2 CSV | 6 tỉnh trọng điểm + 64 huyện trồng lúa ánh xạ trước/sau 07/2025 |
| **Nhóm 2: Khí tượng & Đất** | `data/02_thoi_tiet_moi_truong/` | 13 CSV, 1 JSON | **17.346 dòng** Open-Meteo + **17.346 dòng** NASA POWER (`01/2019 – 11/2026`) |
| **Nhóm 3: Lịch mùa vụ 5 pha** | `data/03_lich_mua_vu/` | 3 CSV, 1 JSON | 104 quy tắc tuần-vùng (có `giai_doan_chuan` 5 pha) + 10 dòng mô tả + 18 báo cáo VFA |
| **Nhóm 4: Chuỗi tuần & Cùng kỳ** | `data/04_du_lieu_cung_ky_nam_truoc/` | 12 CSV | **2.478 dòng** tổng hợp tuần + **2.166 dòng** đối chiếu cùng kỳ cửa sổ `[W-1, W, W+1]` |
| **Nhóm 5: Nhãn dịch hại Đa nhãn** | `data/05_nhan_dich_hai_lua/` | 7 CSV, 4 JSON, 4 PDF/DOC | **1.008 dòng** tuần-tỉnh VFA + **52 bản ghi** Chi cục tỉnh & báo chí + **378 văn bản gốc** (gồm 89 văn bản bổ sung ĐBSH) |
| **Nhóm 6: Đối chiếu quốc tế** | `data/06_du_lieu_quoc_te_doi_chieu/` | 11 CSV, 7 JSON, 2 PDF | **366 tuần** quan trắc thực địa Philippines + tài liệu Bangladesh |
| **Nhóm 7: Giống lúa & Canh tác** | `data/07_giong_lua_va_canh_tac/` | 3 CSV | **22 giống lúa** chủ lực VN (IRRI 1–9) + 15 mốc `DAS` 5 pha chuẩn + 11 hệ số canh tác |
| **Nhóm 8: Bộ tổng hợp thô Đa nhãn** | `data/08_bo_du_lieu_tong_hop_giua_ky/` | 1 CSV, 2 MD | **`bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` (`1.060 dòng × 98 cột`)** + Từ điển 98 cột |
| **Nhóm 9: Dữ liệu sạch & Pipeline** | `data/09_du_lieu_sach_huan_luyen/` | 7 CSV, 1 Joblib, 1 JSON | **`du_lieu_sach_day_du.csv` (`931 × 54`)**, Train `479 × 60`, Test `122 × 60`, 4 nhãn `y`, `sklearn.Pipeline` & cấu hình Ablation `C0–C2` |
