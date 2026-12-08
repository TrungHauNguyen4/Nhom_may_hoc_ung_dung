# TÀI LIỆU KỸ THUẬT 05: MÔ HÌNH CÁ THỂ HÓA DỰ BÁO SỚM CẤP THỬA RUỘNG THEO GIỐNG LÚA & NGÀY GIEO SẠ (DAS)

## 1. Mục tiêu Thiết kế: Từ Dự báo Khí tượng Vùng đến Cảnh báo Sát Từng Thửa Ruộng

Hệ thống tập trung sâu vào **1 mô hình Học máy Dạng bảng duy nhất (Tabular Early-Warning System)** nhằm giải quyết trọn vẹn luồng ứng dụng thực tế:
* **Đầu vào từ người dùng:** `Vị trí (Tỉnh/Huyện)` + `Thời gian dự báo (Ngày/Tuần)` + `Các chỉ số thời tiết – môi trường 7–14 ngày qua` *(nhập trực tiếp hoặc hệ thống tự kéo từ Open-Meteo API)* + `Thông tin thửa ruộng (Giống lúa, Ngày gieo sạ, Kỹ thuật canh tác tùy chọn)`.
* **Đầu ra của hệ thống:** Phân phối **xác suất nguy cơ (`0% – 100%`)** cho 4 bệnh hại lúa trọng điểm (**Đạo ôn, Bạc lá/Cháy bìa lá, Khô vằn, Lem lép hạt**) đối chứng với trạng thái **An toàn (`Khong_benh`)**, kèm khuyến cáo phòng trừ sớm trước khi dịch bùng phát diện rộng.

Để đảm bảo **bảng dữ liệu huấn luyện giữ nguyên 100% số liệu thực tế** (không sinh dòng giả lập) nhưng khi dự báo vẫn phản ánh nhạy bén sự khác biệt giữa hai thửa ruộng trồng hai giống lúa khác nhau hoặc xuống giống lệch ngày nhau, hệ thống kết hợp **Mô hình Học máy Dự báo Nền** với **Tầng Hiệu chỉnh Nông học Thửa ruộng (`data/07_giong_lua_va_canh_tac/`)**.

---

## 2. Sơ đồ Luồng Dự báo Sớm & Cá thể hóa Thửa ruộng

```mermaid
flowchart LR
    subgraph IN["ĐẦU VÀO NGƯỜI DÙNG / API"]
        direction TB
        U1["Vị trí (Tỉnh/Huyện) & Thời điểm<br/>(01_vi_tri_dia_ly + 03_lich_mua_vu)"]
        U2["Chuỗi Khí tượng 7–14 ngày & Cùng kỳ<br/>(Tự động kéo Open-Meteo hoặc nhập tay)"]
        U3["Thông tin Thửa ruộng:<br/>Giống lúa + Ngày gieo sạ (+ Canh tác)"]
    end

    U3 -->|"Tính DAS = Ngày dự báo - Ngày sạ"| DAS["Tra cứu Giai đoạn Sinh trưởng Thực tế<br/>(bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv)"]
    U1 --> ML["MÔ HÌNH HỌC MÁY DỰ BÁO SỚM<br/>(LightGBM / XGBoost / CatBoost)<br/>Huấn luyện trên 1.046 bản ghi thực tế"]
    U2 --> ML
    DAS -->|"Cung cấp đúng Giai đoạn lúa"| ML

    ML --> P0["Xác suất Nguy cơ Nền theo Khí tượng & Giai đoạn<br/>P_nen(Dao_on, Bac_la, Kho_van, Lem_lep, Khong_benh)"]
    U3 -->|"Tra cấp nhiễm IRRI 1–9<br/>(danh_muc_22_giong_lua_chu_luc_vn.csv)"| ADJ["BỘ HIỆU CHỈNH RỦI RO THỬA RUỘNG<br/>(Hệ số kháng giống & Kỹ thuật canh tác)"]
    P0 --> ADJ
    ADJ --> OUT["XÁC SUẤT NGUY CƠ CUỐI CÙNG CHO THỬA RUỘNG (%)<br/>+ Cảnh báo Sớm & Khuyến cáo Phòng trừ"]
```

---

## 3. Ba Thành phần Dữ liệu Nông học Phục vụ Cá thể hóa (`07_giong_lua_va_canh_tac/`)

### 3.1. Xác định Chính xác Giai đoạn Sinh trưởng từ Ngày gieo sạ (`DAS`)
Thay vì chỉ dựa vào tháng dương lịch chung của toàn tỉnh, khi nông dân cung cấp `ngay_gieo_sa`, hệ thống tính chính xác **Số ngày sau sạ/cấy (`DAS = ngay_du_bao - ngay_gieo_sa`)** và đối chiếu vào `bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv` theo nhóm thời gian sinh trưởng của giống lúa đó:
* **Nhóm ngắn ngày ĐBSCL (`90–98 ngày`, ví dụ *Đài Thơm 8, OM5451, OM18, Jasmine 85*):**
  * `1–14 DAS`: Mạ $\rightarrow$ `15–35 DAS`: Đẻ nhánh $\rightarrow$ `36–54 DAS`: Làm đòng $\rightarrow$ **`55–68 DAS`: Thấp tho trỗ – Trỗ đều** $\rightarrow$ `69–98 DAS`: Chín.
* **Nhóm trung ngày (`100–115 ngày`, ví dụ *ST25, ST24* và lúa *Vụ Mùa ĐBSH*):**
  * Kỳ trỗ bông nhạy cảm rơi vào **`66–80 DAS`**.
* **Nhóm dài ngày *Vụ Chiêm Xuân ĐBSH* (`125–140 ngày`, ví dụ *BC15, Bắc Thơm 7, Khang Dân 18, J02*):**
  * Kỳ đẻ nhánh gặp mưa phùn nồm ẩm rơi vào `29–62 DAS` (*Đạo ôn lá*); kỳ trỗ bông nhạy cảm với *Đạo ôn cổ bông* rơi vào **`91–106 DAS`**.

Giai đoạn suy ra từ `DAS` được truyền trực tiếp vào biến `giai_doan_lua` của mô hình Học máy, giúp mô hình phản ứng chính xác với thời điểm cây lúa mẫn cảm nhất.

### 3.2. Danh mục 22 Giống lúa Chủ lực & Thang Kháng bệnh IRRI (`danh_muc_22_giong_lua_chu_luc_vn.csv`)
Bảng dữ liệu chuẩn hóa thang điểm phản ứng dịch hại **IRRI từ `1` (Kháng rất cao) đến `9` (Nhiễm rất nặng)** cho 22 giống lúa phổ biến nhất tại ĐBSCL và ĐBSH, bao gồm các cặp giống đối chứng thực tế:
* `BAC_THOM_7` (nhiễm Bạc lá cấp `9`) vs. `BAC_THOM_7_KBL` (mang gen kháng `Xa4, xa5, Xa21` $\rightarrow$ cấp `2`).
* `BC15` (nhiễm Đạo ôn cấp `8`) vs. `BC15_02_KDO` (mang gen kháng `Pita` $\rightarrow$ cấp `2`).
* `TBR225` (nhiễm Bạc lá cấp `7`) vs. `TBR225_KBL` (mang gen `Xa7` $\rightarrow$ cấp `2`).
* `JASMINE_85`, `IR50404` (nhóm mẫn cảm cao ở ĐBSCL, cấp `7–8`) vs. `ST25`, `ST24`, `OM18` (kháng Đạo ôn tốt, cấp `2–3`).

### 3.3. Hệ số Điều chỉnh theo Kỹ thuật Canh tác (`quy_tac_he_so_rui_ro_canh_tac.csv`)
Nếu người dùng cung cấp thêm thông tin chăm sóc ruộng (mật độ gieo sạ, mức bón phân đạm N, chế độ nước mặt ruộng, lịch sử phun thuốc trong 7–14 ngày qua), hệ thống áp dụng các hệ số sinh học tương ứng (ví dụ: bón thừa đạm làm tăng hệ số Đạo ôn `1.60×` và Bạc lá `1.55×`; sạ dày `>140 kg/ha` làm tăng hệ số Khô vằn `1.55×`).

---

## 4. Công thức Hiệu chỉnh Xác suất Nguy cơ Cấp Thửa ruộng

Gọi $P_{\text{ML}}(c \mid \mathbf{x})$ là xác suất dự báo nền từ mô hình Học máy đã hiệu chỉnh (`Calibrated Classifier`) cho lớp $c \in \{\text{Dao\_on}, \text{Bac\_la}, \text{Kho\_van}, \text{Lem\_lep\_hat}, \text{Khong\_benh}\}$.

Với mỗi bệnh $c \neq \text{Khong\_benh}$, hệ số mẫn cảm giống lúa $\beta_{\text{giống}}(g, c)$ được quy đổi từ cấp nhiễm IRRI của giống $g$ so với mức nền trung bình của vùng ($\overline{\text{IRRI}}_{\text{vùng}, c}$):

$$\beta_{\text{giống}}(g, c) = \exp\!\Big(\lambda \cdot \big(\text{IRRI}_{g, c} - \overline{\text{IRRI}}_{\text{vùng}, c}\big)\Big), \quad (\lambda \approx 0.22)$$

Kết hợp với hệ số canh tác $\gamma_{\text{canh tác}}(c)$ (mặc định $= 1.0$ nếu người dùng không nhập chi tiết canh tác), điểm nguy cơ hiệu chỉnh và xác suất chuẩn hóa cuối cùng là:

$$S(c) = \begin{cases} P_{\text{ML}}(c \mid \mathbf{x}) \cdot \beta_{\text{giống}}(g, c) \cdot \gamma_{\text{canh tác}}(c), & \text{nếu } c \neq \text{Khong\_benh} \\ P_{\text{ML}}(\text{Khong\_benh} \mid \mathbf{x}), & \text{nếu } c = \text{Khong\_benh} \end{cases}$$

$$P_{\text{ruộng}}(c \mid \mathbf{x}, g) = \frac{S(c)}{\sum_{c'} S(c')}$$

Nhờ cơ chế này:
* Cùng một tuần sương mù ẩm lạnh tại Thái Bình, thửa ruộng cấy giống **`BC15` nguyên bản (cấp nhiễm 8, 95 ngày sau cấy – đang trỗ)** sẽ nhận cảnh báo nguy cơ *Đạo ôn* rất cao (ví dụ `>80%`), trong khi thửa ruộng sát bên cấy **`BC15-02 kháng đạo ôn` (cấp nhiễm 2)** được hạ mức nguy cơ xuống ngưỡng an toàn/trung bình thấp hoàn toàn tự động và nhất quán về mặt nông học.
