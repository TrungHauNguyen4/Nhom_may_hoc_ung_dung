# TÀI LIỆU KỸ THUẬT 05: KIẾN TRÚC DỰ BÁO NỀN CẤP TỈNH ĐA NHÃN & TẦNG HẬU XỬ LÝ QUY TẮC NÔNG HỌC THỬA RUỘNG

## 1. Nguyên tắc Tách bạch Minh bạch: Dự báo Học máy Cấp Tỉnh vs. Hậu xử lý Quy tắc Nông học (`L5, T1, T2`)

Theo kết luận thẩm định kỹ thuật (**L5, T1, T2** trong [`DanhGia_ThamDinh.md`](../DanhGia_ThamDinh.md)):
* Nhãn bệnh huấn luyện được trích xuất ở **cấp tỉnh theo tuần**, và dữ liệu khí tượng lấy từ **tâm ô lưới ERA5-Land (~9 km)** đại diện cho vùng chuyên canh lúa của tỉnh. Các cột trung bình giống theo vùng (`cap_nhiem_*_tb_giong_vung`) chỉ nhận 1 hằng số cho mỗi vùng nên đã được loại bỏ khỏi đầu vào mô hình Học máy để chống đa cộng tuyến giả tạo (**L5**).
* Do đó, hệ thống tách bạch minh bạch thành **2 tầng nối tiếp**:
  1. **Tầng 1 — Mô hình Học máy Dự báo Sớm Đa nhãn (`Tabular Multi-label ML`):** Huấn luyện trên `601` bản ghi thực tế tin cậy cao, trả về **4 xác suất nguy cơ dịch bệnh nền cấp tỉnh trong tuần** $P_{\text{ML}}(d = 1 \mid \mathbf{x}) \in (0, 1)$ cho 4 bệnh độc lập: `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep`.
  2. **Tầng 2 — Bộ Hậu xử lý Quy tắc Chuyên gia Nông học (`data/07_giong_lua_va_canh_tac/`):** Điều chỉnh từng xác suất nền một cách độc lập dựa trên **Giống lúa cụ thể (thang kháng bệnh IRRI 1–9)**, **Ngày gieo sạ (`DAS`)** và **Kỹ thuật canh tác** mà người nông dân nhập vào *(trình bày rõ trên báo cáo và giao diện là tầng quy tắc chuyên gia nông học, không phải tham số học từ dữ liệu thửa ruộng — **T2**)*.

---

## 2. Sơ đồ Luồng Dự báo Sớm Đa nhãn & Hậu xử lý Quy tắc Nông học

```mermaid
flowchart LR
    subgraph IN["ĐẦU VÀO NGƯỜI DÙNG / API"]
        direction TB
        U1["Vị trí Tỉnh & Tuần/Tháng<br/>(Mã hóa sin/cos qua src/tinh_dac_trung.py)"]
        U2["Chuỗi Khí tượng 7–14 ngày & Cùng kỳ<br/>(Tự động kéo Open-Meteo qua src/tinh_dac_trung.py)"]
        U3["Thông tin Thửa ruộng (Tùy chọn):<br/>Giống lúa + Ngày gieo sạ DAS + Canh tác"]
    end

    U3 -->|"noi_suy_giai_doan_tu_das()"| DAS["5 Giai đoạn Sinh trưởng Chuẩn<br/>{Ma, De_nhanh, Lam_dong, Tro, Chin}"]
    U1 --> ML["MÔ HÌNH HỌC MÁY ĐA NHÃN<br/>(Pipeline + 4 Bộ Phân lớp Nhị phân)<br/>Huấn luyện trên 601 bản ghi tin cậy cao"]
    U2 --> ML
    DAS -->|"Truyền đúng mã giai_doan_lua"| ML

    ML --> P0["4 Xác suất Nguy cơ Nền Cấp Tỉnh (%)<br/>P_ML(co_dao_on), P_ML(co_bac_la),<br/>P_ML(co_kho_van), P_ML(co_lem_lep)"]
    U3 -->|"Tra cấp nhiễm IRRI 1–9 & Canh tác<br/>(07_giong_lua_va_canh_tac/)"| ADJ["TẦNG HẬU XỬ LÝ QUY TẮC NÔNG HỌC<br/>(Hiệu chỉnh Tỷ số cược Odds từng bệnh)"]
    P0 --> ADJ
    ADJ --> OUT["4 XÁC SUẤT NGUY CƠ HIỆU CHỈNH (%)<br/>+ Cảnh báo Sớm & Khuyến cáo Phòng trừ"]
```

---

## 3. Ba Thành phần Tham chiếu Nông học (`07_giong_lua_va_canh_tac/`) & Đồng bộ `Train–Serve`

### 3.1. Nội suy Ngày gieo sạ (`DAS`) về Đúng 5 Giai đoạn Chuẩn (`src/tinh_dac_trung.py`)
Để triệt tiêu hoàn toàn độ lệch phân phối giữa lúc huấn luyện (dùng lịch mùa vụ vùng) và lúc triển khai thực tế (`Train–Serve Skew` – **T1**), bảng [`bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv`](../data/07_giong_lua_va_canh_tac/bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv) (`15` mốc) và hàm `noi_suy_giai_doan_tu_das()` trong [`src/tinh_dac_trung.py`](../src/tinh_dac_trung.py) được chuẩn hóa trả về **đúng 1 trong 5 mã giai đoạn** `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` giống hệt tập huấn luyện:
* **Nhóm ngắn ngày ĐBSCL (`90–98 ngày` — *Đài Thơm 8, OM5451, OM18, Jasmine 85*):** `1–14 DAS` $\rightarrow$ `Ma`; `15–35 DAS` $\rightarrow$ `De_nhanh`; `36–54 DAS` $\rightarrow$ `Lam_dong`; **`55–68 DAS` $\rightarrow$ `Tro`**; `69–98 DAS` $\rightarrow$ `Chin`.
* **Nhóm trung ngày (`100–115 ngày` — *ST25, ST24* & *Vụ Mùa ĐBSH*):** Kỳ trỗ bông (`Tro`) rơi vào **`66–80 DAS`**.
* **Nhóm dài ngày *Vụ Chiêm Xuân ĐBSH* (`125–140 ngày` — *BC15, Bắc Thơm 7, Khang Dân 18, J02*):** Kỳ đẻ nhánh (`De_nhanh`) rơi vào `29–62 DAS`; kỳ trỗ bông (`Tro`) nhạy cảm với *Đạo ôn cổ bông* rơi vào **`91–106 DAS`**.

*(Nếu người dùng chưa nhập ngày gieo sạ cụ thể của ruộng, hệ thống mặc định lấy `giai_doan_chuan` của tuần đó từ bảng `quy_tac_lich_mua_vu_52_tuan.csv`).*

### 3.2. Danh mục 22 Giống lúa Chủ lực & Thang Kháng bệnh IRRI 1–9 (`danh_muc_22_giong_lua_chu_luc_vn.csv`)
Chuẩn hóa cấp phản ứng dịch hại **IRRI từ `1` (Kháng rất cao) đến `9` (Nhiễm rất nặng)** cho 22 giống lúa phổ biến nhất tại ĐBSCL và ĐBSH, bao gồm các cặp giống đối chứng gen kháng thực tế:
* `BAC_THOM_7` (nhiễm Bạc lá cấp `9`) vs. `BAC_THOM_7_KBL` (quy tụ gen `Xa4, xa5, Xa21` $\rightarrow$ cấp `2`).
* `BC15` (nhiễm Đạo ôn cấp `8`) vs. `BC15_02_KDO` (mang gen `Pita` $\rightarrow$ cấp `2`).
* `TBR225` (nhiễm Bạc lá cấp `7`) vs. `TBR225_KBL` (mang gen `Xa7` $\rightarrow$ cấp `2`).
* `JASMINE_85`, `IR50404` (mẫn cảm cao ở ĐBSCL, cấp `7–8`) vs. `ST25`, `ST24`, `OM18` (kháng Đạo ôn tốt, cấp `2–3`).

### 3.3. Hệ số Điều chỉnh theo Kỹ thuật Canh tác (`quy_tac_he_so_rui_ro_canh_tac.csv`)
Cung cấp `11` quy tắc hệ số sinh học $\gamma_{\text{canh tác}}(d)$ theo 4 nhóm yếu tố: mật độ gieo sạ, mức bón phân đạm N, chế độ nước mặt ruộng và lịch sử phun thuốc BVTV trong 7–14 ngày qua (ví dụ: bón thừa đạm làm tăng hệ số nguy cơ Đạo ôn `1.60×` và Bạc lá `1.55×`; sạ dày `>140 kg/ha` làm tăng hệ số Khô vằn `1.55×`; vừa phun thuốc đặc trị trong 7 ngày giảm hệ số còn `0.25–0.40×`).

---

## 4. Công thức Hiệu chỉnh Tỷ số Cược Độc lập (`Independent Multi-label Odds Scaling`)

Khác với bài toán đơn nhãn cũ (nơi tổng xác suất các lớp buộc phải bằng `1`), trong bài toán **Đa nhãn**, một ruộng lúa có thể đồng thời có nguy cơ cao cả *Bạc lá* lẫn *Lem lép hạt* sau mưa bão. Vì vậy, xác suất của từng bệnh $d \in \{\text{co\_dao\_on}, \text{co\_bac\_la}, \text{co\_kho\_van}, \text{co\_lem\_lep}\}$ được hiệu chỉnh **độc lập thông qua Tỷ số cược (`Odds`)** để luôn đảm bảo đầu ra nằm chặt trong khoảng $(0, 1)$ mà không triệt tiêu lẫn nhau:

1. **Hệ số mẫn cảm giống lúa $\beta_{\text{giống}}(g, d)$** so với mức trung bình chuẩn IRRI (`5.0`):
   $$\beta_{\text{giống}}(g, d) = \exp\!\Big(\lambda \cdot \big(\text{IRRI}_{g, d} - 5.0\big)\Big), \qquad (\lambda \approx 0.22)$$
2. **Hiệu chỉnh Tỷ số cược (`Odds`) từ xác suất nền cấp tỉnh $P_{\text{ML}}(d \mid \mathbf{x})$** (với $P_{\text{ML}}$ được kẹp an toàn trong $[\varepsilon, 1-\varepsilon], \varepsilon = 10^{-4}$):
   $$\text{Odds}_{\text{ruộng}}(d) = \frac{P_{\text{ML}}(d \mid \mathbf{x})}{1 - P_{\text{ML}}(d \mid \mathbf{x})} \cdot \beta_{\text{giống}}(g, d) \cdot \gamma_{\text{canh tác}}(d)$$
3. **Quy đổi ngược về xác suất hiệu chỉnh cuối cùng cho từng bệnh $d$:**
   $$P_{\text{ruộng}}(d \mid \mathbf{x}, g) = \frac{\text{Odds}_{\text{ruộng}}(d)}{1 + \text{Odds}_{\text{ruộng}}(d)} \in (0, 1)$$

Nhờ công thức tỷ số cược độc lập này:
* Nếu không nhập thông tin giống/canh tác ($\beta = 1, \gamma = 1$), hệ thống giữ nguyên chính xác xác suất nền cấp tỉnh $P_{\text{ML}}(d \mid \mathbf{x})$.
* Cùng một tuần mưa phùn nồm ẩm tại Thái Bình có nguy cơ nền Đạo ôn cấp tỉnh $P_{\text{ML}} = 65\%$, ruộng cấy **`BC15` nguyên bản (IRRI cấp 8, bón thừa đạm)** được nâng cảnh báo lên mức nguy cấp (`~85%`), trong khi ruộng cấy **`BC15-02 kháng đạo ôn` (IRRI cấp 2, bón đạm cân đối)** được điều chỉnh xuống mức trung bình thấp (`~45%`) hoàn toàn hợp lý về mặt bệnh học thực vật.
