# KẾ HOẠCH TỔNG HỢP DỮ LIỆU: HỆ THỐNG DỰ ĐOÁN BỆNH HẠI LÚA TẠI ĐBSCL VÀ ĐBSH

## 1. Chủ đề dự án
**Xây dựng hệ thống Học máy (Machine Learning) dự đoán nguy cơ phát sinh bệnh hại trên cây lúa theo vùng sinh thái tại Việt Nam (Tập trung vào Đồng bằng sông Cửu Long và Đồng bằng sông Hồng).**

---

## 2. Ý tưởng & Phạm vi bài toán

### 2.1. Ý tưởng cốt lõi: Kiến trúc AI Đa tầng (2-Stage Multimodal Pipeline)
Để vừa **dự báo sớm trước khi phát bệnh**, vừa **chẩn đoán xác nhận chính xác tới từng thửa ruộng (>95%)**, hệ thống kết hợp **2 tầng bổ trợ lẫn nhau**:
*   **Tầng 1 – Dự báo Nguy cơ Sớm cấp Vùng & Thửa ruộng (Tabular ML + Nông học):** Dựa trên **vị trí vùng/tỉnh, thời điểm mùa vụ, chuỗi thời tiết – môi trường 7–14 ngày, dữ liệu cùng kỳ năm trước**, kết hợp **đặc tính kháng bệnh của giống lúa (thang IRRI 1–9), ngày gieo sạ thực tế (DAS) và kỹ thuật canh tác (mật độ sạ, mức đạm, nước, lịch phun thuốc)** để cảnh báo sớm xác suất bùng phát dịch (*Đạo ôn, Bạc lá/Cháy bìa lá, Khô vằn, Lem lép hạt*) và nhắc nông dân đi thăm đồng đúng thời điểm.
*   **Tầng 2 – Xác nhận Chẩn đoán tại Ruộng (Computer Vision + Hợp nhất Bayes):** Khi có ảnh chụp cận cảnh lá/bẹ/bông lúa ngoài ruộng, mô hình thị giác máy tính phân tích triệu chứng thực địa và hợp nhất xác suất hậu nghiệm (*Log-Linear Bayesian Late Fusion*) với Tầng 1, giúp khử hoàn toàn nhầm lẫn giữa các triệu chứng giống nhau (như *Đạo ôn* vs *Đốm nâu / Thiếu Kali*; *Bạc lá vi khuẩn* vs *Khô đầu lá sinh lý*).

### 2.2. Phạm vi địa lý (2 vùng lúa trọng điểm – 6 vùng tỉnh đại diện)
Việc chọn 2 vùng lúa lớn nhất Việt Nam tạo ra sự tương phản rõ rệt về khí hậu (nhiệt đới gió mùa cận xích đạo ở miền Nam vs. nhiệt đới gió mùa có mùa đông lạnh ở miền Bắc) và cơ cấu mùa vụ, giúp bộ dữ liệu có tính phân tách đặc trưng rất tốt cho mô hình ML:
*   **Vùng 1 – Đồng bằng sông Cửu Long (ĐBSCL):** Kiên Giang, An Giang, Đồng Tháp.
*   **Vùng 2 – Đồng bằng sông Hồng (ĐBSH):** Thái Bình, Nam Định, Hải Dương.

### 2.3. Phạm vi tài liệu này
Tài liệu này định danh và chuẩn hóa **8 nhóm dữ liệu độc lập + 1 tầng hợp nhất xác suất** phục vụ trọn vẹn kiến trúc 2 tầng:
1. Vị trí địa lý của vùng chuyên canh lúa & Quy ước ánh xạ hành chính.
2. Thời tiết, Chỉ số môi trường & Ngưỡng sinh học phát sinh bệnh.
3. Thời gian mùa vụ & Giai đoạn sinh trưởng trong năm.
4. Dữ liệu các mùa vụ cùng kỳ năm trước (Lag Data).
5. Nhãn dịch hại/bệnh lúa thực tế theo từng tỉnh (từ các nguồn đã kiểm chứng hoạt động).
6. Bộ dữ liệu mở quốc tế đối chiếu chuỗi thời gian.
7. Đặc tính kháng bệnh của 22 Giống lúa chủ lực Việt Nam & Hệ số rủi ro kỹ thuật canh tác cấp thửa ruộng (Mở rộng Tầng 1).
8. Bộ dữ liệu Ảnh bệnh lúa & thiếu hụt dinh dưỡng thực địa tại Việt Nam (Tầng 2 – Computer Vision) kèm Cầu nối hợp nhất đa tầng.

---

## 3. Chi tiết các nhóm dữ liệu cần thu thập & Nguồn tham khảo đã kiểm chứng

### Nhóm 1: Dữ liệu Vị trí của vùng (Geospatial Data) & Ánh xạ Hành chính

Dữ liệu vị trí dùng để phân loại đặc trưng vùng sinh thái và làm tọa độ đầu vào (`lat`, `lon`) để kéo dữ liệu thời tiết – môi trường tự động từ các API khí tượng (như lưới ERA5-Land độ phân giải ~9 km của Open-Meteo).

#### 1.1. Lưu ý quan trọng khi chọn tọa độ (Tránh sai số đô thị & trùng ô lưới)
*   **Tuyệt đối không lấy tọa độ trung tâm hành chính thành phố hoặc sát mép biển:**
    *   Tọa độ nội thành (như TP. Cao Lãnh, TP. Hải Dương) chịu hiệu ứng bê tông hóa/đảo nhiệt đô thị, làm chỉ số độ ẩm đất (`soil_moisture`) trên ERA5-Land bị thấp giả tạo (`~0.20 m³/m³` so với `~0.28–0.35 m³/m³` ở vùng ruộng lúa).
    *   Tọa độ sát mép biển (như nội ô Rạch Giá – Kiên Giang) phản ánh gió biển thay vì vi khí hậu ruộng lúa nội đồng.
    *   Tọa độ TP. Nam Định và TP. Thái Bình chỉ cách nhau ~18 km, bị quy chiếu lên cùng dải vĩ độ lưới khí tượng (`20.4218`), gây hiện tượng trùng lặp đặc trưng thời tiết (>95%) giữa 2 tỉnh.
*   **Nguyên tắc chuẩn:** Đặt tọa độ tại **tâm các huyện trọng điểm chuyên canh lúa** của từng tỉnh.

#### 1.2. Bảng tọa độ chuẩn hóa cho 6 vùng lúa trọng điểm (Đã kiểm chứng trên lưới Open-Meteo)

| Mã vùng (`region`) | Tỉnh định danh (`province`) | Huyện chuyên canh lúa đại diện | Vĩ độ (`lat`) | Kinh độ (`lon`) | Tâm ô lưới ERA5 thực tế | Đặc điểm sinh thái nền |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| `DBSCL` | Kiên Giang | Tân Hiệp – Giồng Riềng | `10.0500` | `105.2800` | `(10.0176, 105.2890)` | Vựa lúa Tây sông Hậu / Tứ giác Long Xuyên, đất phèn nhẹ – phù sa, chịu tác động mặn ven vùng. |
| `DBSCL` | An Giang | Thoại Sơn – Châu Thành | `10.3800` | `105.2800` | `(10.3691, 105.2771)` | Đầu nguồn sông Hậu, phù sa ngọt dồi dào, thâm canh 3 vụ lúa. |
| `DBSCL` | Đồng Tháp | Tháp Mười – Tam Nông | `10.5600` | `105.8000` | `(10.5800, 105.7937)` | Rốn lúa vùng Đồng Tháp Mười, đất phèn và phù sa, ẩm độ đất cao, 3 vụ lúa. |
| `DBSH` | Thái Bình | Đông Hưng – Kiến Xương | `20.5000` | `106.3800` | `(20.4921, 106.4048)` | Trọng điểm lúa Bắc Bộ, mùa đông lạnh, mưa phùn nồm ẩm cao đầu xuân. |
| `DBSH` | Nam Định | Hải Hậu – Xuân Trường | `20.2000` | `106.2800` | `(20.2109, 106.2487)` | Vựa lúa ven biển Nam đồng bằng sông Hồng, chịu ảnh hưởng trực tiếp bão và gió mùa Đông Bắc. |
| `DBSH` | Hải Dương | Tứ Kỳ – Ninh Giang | `20.7800` | `106.3200` | `(20.7733, 106.2892)` | Nội đồng ĐBSH, biên độ nhiệt ngày/đêm rõ rệt, sương mù nhiều cuối đông – đầu xuân. |

#### 1.3. Quy ước xử lý biến động sáp nhập hành chính (Từ giữa năm 2025)
Từ năm 2025, Bộ NN&PTNT hợp nhất thành **Bộ Nông nghiệp và Môi trường**, Cục Trồng trọt và Cục BVTV hợp nhất thành **Cục Trồng trọt và Bảo vệ thực vật**, đồng thời nhiều tỉnh được sáp nhập địa giới. Để dữ liệu nhất quán xuyên suốt giai đoạn `2020 – 2026`, áp dụng quy tắc ánh xạ sau khi thu thập văn bản:
*   **Giai đoạn 01/2020 – 06/2025 (Khung huấn luyện chính):** Các bản tin gọi đúng tên 6 tỉnh gốc (`Kiên Giang`, `An Giang`, `Đồng Tháp`, `Thái Bình`, `Nam Định`, `Hải Dương`).
*   **Giai đoạn 07/2025 – 2026 (Khung kiểm thử mở rộng):** Tra cứu trên cổng tỉnh mới và ánh xạ về `province` gốc dựa trên **tên huyện/khu vực** nêu trong bản tin:
    *   Tỉnh **An Giang (mới)**: Khu vực *Tân Hiệp, Giồng Riềng, Hòn Đất, Rạch Giá, Châu Thành (KG)* $\rightarrow$ gán `Kiên Giang`; khu vực *Thoại Sơn, Châu Phú, Phú Tân, Chợ Mới, Long Xuyên* $\rightarrow$ gán `An Giang`.
    *   Tỉnh **Đồng Tháp (mới)**: Khu vực *Tháp Mười, Tam Nông, Cao Lãnh, Hồng Ngự, Lấp Vò* $\rightarrow$ gán `Đồng Tháp` (tách riêng các huyện thuộc Tiền Giang cũ).
    *   Tỉnh **Hưng Yên (mới)**: Khu vực *Đông Hưng, Kiến Xương, Tiền Hải, Quỳnh Phụ, Vũ Thư, Thái Thụy, Hưng Hà* $\rightarrow$ gán `Thái Bình`.
    *   Tỉnh **Ninh Bình (mới)**: Khu vực *Hải Hậu, Xuân Trường, Giao Thủy, Nghĩa Hưng, Trực Ninh, Nam Trực, Ý Yên, Vụ Bản* $\rightarrow$ gán `Nam Định`.
    *   TP. **Hải Phòng (mới)**: Khu vực *Tứ Kỳ, Ninh Giang, Thanh Miện, Gia Lộc, Bình Giang, Cẩm Giàng, Nam Sách, Kinh Môn* $\rightarrow$ gán `Hải Dương`.

---

### Nhóm 2: Dữ liệu Thời tiết, Chỉ số Môi trường & Ngưỡng Bệnh học

Đây là nhóm đặc trưng quan trọng nhất vì nấm và vi khuẩn gây bệnh lúa phát triển phụ thuộc trực tiếp vào nhiệt độ, độ ẩm, thời gian ướt lá và lượng mưa trong **7 đến 14 ngày trước khi bệnh bùng phát**.

#### Nguồn 2.1: Open-Meteo Historical Weather API (Khuyên dùng hàng đầu)
*   **Tài liệu chính thức:** `https://open-meteo.com/en/docs/historical-weather-api`
*   **Endpoint gọi trực tiếp:** `https://archive-api.open-meteo.com/v1/archive`
*   **Loại dữ liệu:** JSON/CSV miễn phí 100%, không cần API Key, dữ liệu lịch sử theo giờ (`hourly`) và theo ngày (`daily`) từ năm 1940 đến hiện tại, múi giờ `Asia/Ho_Chi_Minh`.
*   **Các tham số chuẩn xác cần lấy (Đã kiểm chứng tên biến hợp lệ trên API):**
    *   **Tham số `daily=` (Theo ngày):**
        *   `temperature_2m_mean`, `temperature_2m_max`, `temperature_2m_min` (°C) $\rightarrow$ Tính thêm biên độ nhiệt ngày/đêm: `diurnal_temp_range = temperature_2m_max - temperature_2m_min`.
        *   `relative_humidity_2m_mean` (Độ ẩm không khí trung bình – %).
        *   `dew_point_2m_mean` (Nhiệt độ điểm sương trung bình – °C, phản ánh mức độ đọng sương trên lá).
        *   `precipitation_sum` (Tổng lượng mưa ngày – mm) và `rain_sum` (mm).
        *   `wind_speed_10m_max` (Tốc độ gió tối đa ở độ cao 10m – km/h, yếu tố gây xước lá tạo vết thương cho vi khuẩn bạc lá xâm nhập).
        *   `shortwave_radiation_sum` (Tổng bức xạ mặt trời – $MJ/m^2$) và `sunshine_duration` (Tổng thời gian nắng thực tế – giây/giờ; trời âm u ít nắng kích thích bệnh đạo ôn).
        *   `soil_temperature_0_to_7cm_mean` (Nhiệt độ đất tầng mặt 0–7cm – °C). *(Lưu ý: Bắt buộc phải có hậu tố `_mean` khi gọi trong `daily`, nếu gọi `soil_temperature_0_to_7cm` API sẽ báo lỗi HTTP 400).*
        *   `soil_moisture_0_to_7cm_mean` (Độ ẩm đất tầng mặt 0–7cm – $m^3/m^3$). *(Bắt buộc có hậu tố `_mean` trong `daily`).*
    *   **Tham số phái sinh từ `hourly=` (Khuyến nghị bổ sung để tăng độ chính xác ML):**
        *   Kéo `hourly=relative_humidity_2m` và tính **`high_humidity_hours`** = số giờ trong ngày (đặc biệt khung 20h đêm – 08h sáng) có `relative_humidity_2m >= 90%`. Đây là chỉ số đại diện cho **thời gian ướt lá (Leaf Wetness Duration)** – điều kiện tiên quyết để bào tử nấm nảy mầm.

#### Nguồn 2.2: NASA POWER Data Access Viewer (Nguồn dự phòng / Đối chiếu khoa học)
*   **Đường dẫn (Đã kiểm chứng HTTP 200):** `https://power.larc.nasa.gov/data-access-viewer/` (Chọn cộng đồng: *Agroclimatology*).
*   **Mã tham số chuẩn trên NASA POWER:** `T2M` (Nhiệt độ TB), `T2M_MAX`, `T2M_MIN`, `T2MDEW` (Điểm sương), `RH2M` (Ẩm độ), `PRECTOTCORR` (Lượng mưa hiệu chỉnh), `WS10M_MAX` (Gió cực đại), `ALLSKY_SFC_SW_DWN` (Bức xạ mặt trời), `GWETTOP` (Độ ẩm tầng đất mặt).

#### Nguồn 2.3: Tài liệu Ngưỡng khí tượng – bệnh học để kiểm chứng nhãn & tạo đặc trưng
*   **Viện Khoa học Nông nghiệp Việt Nam (VAAS – Đã kiểm chứng HTTP 200):** `https://vaas.vn` (Cơ quan chủ quản của Viện Bảo vệ thực vật – PPRI và Viện Lúa ĐBSCL – CLRRI).
*   **Bảng quy luật sinh học tham chiếu nhanh cho 4 bệnh mục tiêu:**
    *   **Đạo ôn (*Pyricularia oryzae*):** Nhiệt độ $20\text{–}28^\circ\text{C}$ (tối ưu $24\text{–}26^\circ\text{C}$), biên độ nhiệt ngày/đêm lớn ($>8^\circ\text{C}$), ẩm độ $\ge 90\%$ kéo dài ban đêm/sương mù nhiều, trời âm u ít nắng.
    *   **Bạc lá / Cháy bìa lá (*Xanthomonas oryzae*):** Nhiệt độ cao $26\text{–}32^\circ\text{C}$, ẩm độ cao kết hợp **mưa giông lớn và gió mạnh** (`wind_speed_10m_max` cao gây rách/xước chóp lá).
    *   **Khô vằn (*Rhizoctonia solani*):** Nhiệt độ cao $28\text{–}32^\circ\text{C}$, mưa nắng xen kẽ, độ ẩm trong quần thể ruộng lúa dày đặc $>85\%$, thường nặng từ giai đoạn làm đòng – trỗ.
    *   **Lem lép hạt (Tổ hợp nấm & vi khuẩn):** Mưa dầm liên tục, độ ẩm không khí cao $>85\%$ và ít nắng đúng vào giai đoạn **lúa trỗ bông – ngậm sữa**.

---

### Nhóm 3: Dữ liệu Thời gian Mùa vụ trong năm (Crop Calendar & Phenology)

Mỗi vùng sinh thái có lịch thời vụ hoàn toàn khác nhau. Dữ liệu này được tổng hợp từ khung lịch thời vụ chỉ đạo của Bộ Nông nghiệp và Môi trường (Cục Trồng trọt & BVTV) và theo dõi tiến độ gieo cấy thực tế.

*   **Các nguồn chính thống đang hoạt động (Đã kiểm chứng HTTP 200):**
    1.  **Hiệp hội Lương thực Việt Nam (VFA) – Chuyên mục Tiến độ sản xuất:** `https://vietfood.org.vn/gao-viet/tien-do-san-xuat/` *(Cập nhật liên tục tiến độ xuống giống và thu hoạch từng vụ tại ĐBSCL và cả nước).*
    2.  **Trung tâm Khuyến nông Quốc gia – Kỹ thuật trồng trọt:** `https://khuyennongvn.gov.vn/ky-thuat-trong-trot` *(Chứa các văn bản hướng dẫn lịch thời vụ xuống giống né hạn mặn ĐBSCL và lịch lấy nước đổ ải, gieo cấy vụ Chiêm Xuân / Mùa Bắc Bộ).*
    3.  **Báo Nông nghiệp và Môi trường – Chuyên mục Trồng trọt:** `https://nongnghiepmoitruong.vn/trong-trot/` *(Tìm từ khóa: `"lịch thời vụ xuống giống ĐBSCL"` hoặc `"khung thời vụ lúa Xuân Bắc Bộ"`).*
    4.  **Cục Trồng trọt và Bảo vệ thực vật:** `https://www.ppd.gov.vn`

*   **Cấu trúc dữ liệu mùa vụ cần mã hóa:**

| Vùng | Tên vụ (`season`) | Khung thời gian phổ biến | Đặc điểm thời tiết & Áp lực bệnh đặc trưng |
| :--- | :--- | :--- | :--- |
| **ĐBSCL** | `Dong_Xuan` (Đông Xuân) | Xuống giống T10–T12, thu hoạch T2–T3 năm sau | Đêm se lạnh, sương mù dày, biên độ nhiệt lớn $\rightarrow$ Rất dễ bùng phát **Đạo ôn lá, Đạo ôn cổ bông**. |
| **ĐBSCL** | `He_Thu` (Hè Thu) | Tháng 4 – Tháng 8 | Nắng nóng đầu vụ xen kẽ mưa giông lớn giữa/cuối vụ $\rightarrow$ Dễ bị **Cháy bìa lá (Bạc lá), Khô vằn, Lem lép hạt**. |
| **ĐBSCL** | `Thu_Dong` (Thu Đông) | Tháng 7/8 – Tháng 11 | Mưa dầm, ẩm cao, lũ đầu nguồn $\rightarrow$ Nguy cơ cao **Lem lép hạt, Đạo ôn cổ bông, Cháy bìa lá**. |
| **ĐBSH** | `Chiem_Xuan` (Đông Xuân) | Cấy T1–T2 (quanh Lập Xuân), trỗ T5, gặt T6 | Trời nồm ẩm, mưa phùn tháng 3–4, thiếu nắng $\rightarrow$ Nguy cơ cực cao **Đạo ôn lá, Đạo ôn cổ bông**. |
| **ĐBSH** | `Vu_Mua` (Vụ Mùa) | Cấy T6–T7, trỗ T9, thu hoạch T10 | Nhiệt độ cao, mưa bão dồn dập tháng 7–9 $\rightarrow$ Nguy cơ rất cao **Bạc lá vi khuẩn, Đốm sọc vi khuẩn, Khô vằn**. |

*   **Lưu ý xử lý hiện tượng "Gối vụ" ở ĐBSCL:** Vào các tháng giao mùa (tháng 3–4, tháng 7–8, tháng 10–11), trên cùng một tỉnh miền Tây thường tồn tại song song trà lúa cuối vụ trước (giai đoạn *Trỗ – Chín*) và trà lúa đầu vụ sau (giai đoạn *Mạ – Đẻ nhánh*). Vì vậy:
    *   **Ưu tiên số 1:** Trích xuất trực tiếp `season` và `growth_stage` (*Mạ, Đẻ nhánh, Làm đòng, Trỗ – Chín*) từ nội dung bản tin BVTV của tuần đó.
    *   **Ưu tiên số 2:** Chỉ dùng bảng quy tắc `crop_calendar_rules.csv` để điền khuyết cho các bản ghi không ghi rõ tên vụ.

---

### Nhóm 4: Dữ liệu các mùa vụ cùng kỳ năm trước (Same-Period Last Year / Lag Data)

Đây là **dữ liệu phái sinh (Derived Data)** tạo bằng cách đối chiếu (join/shift) chuỗi thời gian lịch sử của chính 6 tỉnh.

*   **Quy tắc tránh mất dữ liệu năm đầu (Cold-Start Lag):**
    *   Nếu tập huấn luyện mục tiêu bắt đầu từ `01/2020`, cần kéo dữ liệu thời tiết (`weather_env_raw.csv`) lùi về từ **`01/2019`** để toàn bộ các dòng năm 2020 đều tính được đầy đủ chỉ số cùng kỳ năm trước mà không bị `NaN`.
*   **Quy tắc cửa sổ trượt 3 tuần khử lệch pha lịch Âm – Dương:**
    *   Lịch gieo cấy lúa ở Việt Nam (đặc biệt vụ Chiêm Xuân miền Bắc) phụ thuộc vào tiết khí và Tết Nguyên đán nên có thể xê dịch 1–2 tuần giữa các năm dương lịch.
    *   Thay vì chỉ lấy cứng đúng tuần `W` của năm `T - 1`, nên tính trung bình cửa sổ **`[W - 1, W, W + 1]` của năm `T - 1`** cho các đặc trưng:
        *   `prev_year_disease`: Nhãn bệnh xuất hiện tại tỉnh đó trong khoảng tuần `W ± 1` năm ngoái (phản ánh nguồn bào tử/mầm bệnh lưu tồn trên đồng ruộng).
        *   `prev_year_temp_mean` & `temp_diff_yoy = current_temp_14d - prev_year_temp_mean`.
        *   `prev_year_humidity_mean` & `humidity_diff_yoy`.
        *   `prev_year_rainfall_sum` & `rainfall_diff_yoy`.

---

### Nhóm 5: Dữ liệu Nhãn Bệnh hại lúa thực tế theo tỉnh (Target Labels – Nguồn sống đã kiểm chứng)

Đây là dữ liệu quyết định chất lượng thực tế của mô hình, nằm dưới dạng **Bản tin thông báo tình hình sinh vật gây hại (SVGH) định kỳ hàng tuần/tháng** hoặc cảnh báo dịch hại chuyên ngành. *(Lưu ý: Các tên miền Sở NN&PTNT cũ trước sáp nhập hiện đã ngừng hoạt động; dưới đây là toàn bộ các cổng thông tin đang hoạt động ổn định HTTP 200).*

#### Nguồn 5.1: Cổng thông tin Trung ương & Hiệp hội ngành hàng (Bao phủ cả 2 vùng theo tuần)
1.  **Cục Trồng trọt và Bảo vệ thực vật – Chuyên mục Cảnh báo SVGH:**
    *   **Đường dẫn trực tiếp:** `https://www.ppd.gov.vn/canh-bao-svgh.html` (và mục Tin tức: `https://www.ppd.gov.vn/tin-tuc.html`).
    *   **Giá trị dữ liệu:** Tổng hợp tình hình SVGH trên lúa theo tuần/tháng chia rõ khu vực *Các tỉnh phía Bắc (ĐBSH)* và *Các tỉnh phía Nam (ĐBSCL)*, nêu cụ thể đối tượng bệnh (Đạo ôn lá, Đạo ôn cổ bông, Bạc lá, Khô vằn, Lem lép hạt), diện tích nhiễm (ha), tỷ lệ hại (%) và giai đoạn lúa.
2.  **Hiệp hội Lương thực Việt Nam (VFA) – Chuyên mục Dự báo sâu bệnh:**
    *   **Đường dẫn trực tiếp:** `https://vietfood.org.vn/gao-viet/du-bao-sau-benh/`
    *   **Giá trị dữ liệu:** Đăng tải đều đặn các báo cáo tổng hợp tình hình sâu bệnh hại lúa và diện tích nhiễm từng tuần (đặc biệt chi tiết cho toàn vùng ĐBSCL).
3.  **Trung tâm Khuyến nông Quốc gia:**
    *   **Đường dẫn:** `https://khuyennongvn.gov.vn`
    *   **Cách tra cứu:** Dùng Google `site:khuyennongvn.gov.vn "sinh vật gây hại" OR "dự báo sâu bệnh" lúa`.

#### Nguồn 5.2: Cổng thông tin điện tử Tỉnh & Báo địa phương (Khai thác file PDF/DOC biểu mẫu tuần)
Các Chi cục Trồng trọt & BVTV và UBND cấp huyện thường đính kèm file `.pdf` / `.doc` *"Thông báo tình hình sinh vật gây hại cây trồng"* trên cổng thông tin tỉnh và báo Đảng địa phương. Danh sách cổng đang hoạt động cho 6 địa bàn:
*   **Kiên Giang & An Giang:** Cổng thông tin tỉnh An Giang (`https://angiang.gov.vn`) và Báo An Giang (`https://baoangiang.com.vn`).
*   **Đồng Tháp:** Cổng thông tin tỉnh Đồng Tháp (`https://dongthap.gov.vn`) và Báo Đồng Tháp (`https://baodongthap.vn`).
*   **Thái Bình:** Cổng thông tin tỉnh Hưng Yên mới sau sáp nhập (`https://hungyen.gov.vn` – lưu trữ nhiều văn bản cảnh báo sâu bệnh khu vực Thái Bình – Hưng Yên).
*   **Nam Định:** Cổng thông tin tỉnh Ninh Bình mới sau sáp nhập (`https://ninhbinh.gov.vn` – đăng tải thông báo SVGH các huyện/xã vùng lúa Nam Định – Ninh Bình).
*   **Hải Dương:** Cổng thông tin TP. Hải Phòng mới sau sáp nhập (`https://haiphong.gov.vn`).

*   **Cú pháp Google Dorks tải thẳng file biểu mẫu thống kê (.pdf / .doc):**
    *   `site:gov.vn "thông báo tình hình sinh vật gây hại" ("Đồng Tháp" OR "An Giang" OR "Kiên Giang") lúa filetype:pdf`
    *   `site:gov.vn "tình hình sinh vật gây hại" ("Thái Bình" OR "Nam Định" OR "Hải Dương") ("đạo ôn" OR "bạc lá" OR "khô vằn") filetype:pdf`
    *   `site:hungyen.gov.vn OR site:ninhbinh.gov.vn "sinh vật gây hại" lúa ("đạo ôn" OR "bạc lá" OR "khô vằn")`
    *   `site:baodongthap.vn OR site:baoangiang.com.vn "sinh vật gây hại" OR "đạo ôn" OR "cháy bìa lá" lúa`

#### Nguồn 5.3: Báo Nông nghiệp và Môi trường (Kho tin tức dịch hại lịch sử 2019–2026)
*   **Đường dẫn chuyên mục trực tiếp:**
    *   Trồng trọt: `https://nongnghiepmoitruong.vn/trong-trot/`
    *   Bảo vệ thực vật: `https://nongnghiepmoitruong.vn/thuoc-bao-ve-thuc-vat/`
*   **Cú pháp tìm đúng bản tin dự báo định kỳ:**
    *   `site:nongnghiepmoitruong.vn ("tình hình sinh vật gây hại" OR "dự báo sâu bệnh") ("Đồng Tháp" OR "An Giang" OR "Kiên Giang" OR "ĐBSCL")`
    *   `site:nongnghiepmoitruong.vn ("tình hình sinh vật gây hại" OR "bạc lá" OR "đạo ôn") ("Thái Bình" OR "Nam Định" OR "Hải Dương")`
*   **Quy tắc chống sai lệch khi gán nhãn `Khong_benh` (Reporting Bias):**
    *   *Không có bài báo không đồng nghĩa với ruộng lúa không có bệnh* (báo chí chỉ đưa tin khi dịch tăng mạnh).
    *   Chỉ tạo dòng dữ liệu nhãn `Khong_benh` (hoặc `Nguy_co_thap`) từ các **tuần có bản tin định kỳ của Cục BVTV / VFA / Chi cục** mà trong tuần đó tỉnh mục tiêu không ghi nhận ổ dịch hoặc diện tích nhiễm nằm dưới ngưỡng phòng trừ.

#### Nguồn 5.4: Bộ dữ liệu mở quốc tế (Đã xác thực mã bản ghi – Dùng kiểm thử pipeline & tham khảo cấu trúc)
1.  **Zenodo – Chuỗi thời gian 7 năm giám sát dịch hại lúa theo tuần & khí tượng NASA POWER (Khớp cấu trúc bài toán nhất):**
    *   **Đường dẫn chính xác:** `https://zenodo.org/records/21972083`
    *   **Tên bộ dữ liệu:** *A dataset of seven-year weekly rice pest surveillance, climate, and lunar-phase observations from Midsayap, Philippines* (366 tuần quan trắc thực địa kết hợp nhiệt độ, độ ẩm, lượng mưa hiệu chỉnh, tốc độ gió và độ ẩm tầng đất mặt).
    *   **Bản ghi liên quan hệ thống giám sát dịch hại lúa:** `https://zenodo.org/records/10399258` (*Digitalization of the Rice Pest Surveillance System in the Philippines*).
2.  **Kaggle – Rice Pest and Diseases (Tabular Weather + Pest/Disease):**
    *   **Đường dẫn:** `https://www.kaggle.com/datasets/zsinghrahulk/rice-pest-and-diseases`
3.  **Mendeley Data:**
    *   **Đường dẫn:** `https://data.mendeley.com` *(Lưu ý: Phần lớn kết quả trên Mendeley là ảnh lá lúa cho Computer Vision; khi tìm cần kèm từ khóa `"meteorological" tabular CSV` để lọc đúng dữ liệu dạng bảng).*

---

## 4. Quy trình chốt danh sách dữ liệu đã thu thập (Cấu trúc Tiếng Việt không dấu tách biệt)

Toàn bộ dữ liệu thô và dữ liệu bóc tách đã được thu thập đầy đủ vào thư mục `data/` với **tên thư mục, tên file và tên trường chuẩn hóa bằng tiếng Việt không dấu (`snake_case`)**, tách riêng theo 6 phân vùng:

1.  **`01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv`** & **`anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv`**: Chứa 6 tỉnh mục tiêu kèm `ma_vung`, `huyen_trong_lua_dai_dien`, `vi_do`, `kinh_do` theo đúng **Bảng 1.2** và bảng ánh xạ 64 huyện trồng lúa (**Mục 1.3**).
2.  **`02_thoi_tiet_moi_truong/nguon_open_meteo/theo_tinh/<ma_tinh>_thoi_tiet_ngay_2019_2026.csv`** (và bản đối chiếu vệ tinh tại `nguon_nasa_power/theo_tinh/`): Kéo tự động cho cả 6 tọa độ vùng lúa giai đoạn **01/01/2019 – 30/11/2026** ($6 \text{ tỉnh} \times 2.891 \text{ ngày} = 17.346 \text{ dòng}$), gồm đầy đủ `nhiet_do_tb_c`, `bien_do_nhiet_ngay_dem_c`, `do_am_tb_phan_tram`, `diem_suong_tb_c`, `so_gio_uot_la_ban_dem_20h_08h`, `tong_luong_mua_mm`, `toc_do_gio_toi_da_kmh`, `so_gio_nang`, `nhiet_do_dat_0_7cm_c`, `do_am_dat_0_7cm_m3m3`.
3.  **`03_lich_mua_vu/quy_tac_lich_mua_vu_52_tuan.csv`**: Bảng quy đổi 52 tuần × 2 vùng (`ma_vung`, `tuan_trong_nam`, `mua_vu_chinh`, `mua_vu_goi_dau`, `giai_doan_sinh_truong_pho_bien`) kèm kho báo cáo tiến độ sản xuất thực tế từ VFA.
4.  **`04_du_lieu_cung_ky_nam_truoc/so_sanh_cung_ky_theo_tinh/<ma_tinh>_cung_ky_nam_truoc_2020_2026.csv`**: Chuỗi đối chiếu cùng kỳ năm trước theo cửa sổ trượt 3 tuần cho từng tỉnh.
5.  **`05_nhan_dich_hai_lua/bang_nhan_benh_da_boc_tach/nhan_benh_lua_theo_tuan_6_tinh.csv`**: Trích xuất từ 168 bản tin tuần chính thức (`1.008 dòng` gồm **524 bản ghi có bệnh** và **484 bản ghi `Khong_benh`**), kèm `su_kien_benh_lua_tu_bao_chi_6_tinh.csv` và toàn bộ văn bản gốc lưu riêng tại `nguon_thu_thap_goc/`.
6.  **`06_du_lieu_quoc_te_doi_chieu/`**: Các bộ dữ liệu mở quốc tế từ Zenodo đã Việt hóa tên file và tên cột để đối chiếu độc lập.
7.  **`07_giong_lua_va_canh_tac/` (Cá thể hóa Tầng 1 cấp thửa ruộng)**: Gồm `danh_muc_22_giong_lua_chu_luc_vn.csv` (thang nhiễm IRRI 1–9 cho Đạo ôn, Bạc lá, Khô vằn, Lem lép hạt, Rầy nâu của 22 giống lúa phổ biến ĐBSCL & ĐBSH), `quy_tac_he_so_rui_ro_canh_tac.csv` (mật độ sạ, đạm N, nước, thuốc BVTV) và `bang_noi_suy_giai_doan_lua_theo_ngay_gieo_sa.csv`.
8.  **`08_anh_benh_lua_tang_2/` (Chẩn đoán hiện trường Tầng 2)**: Bộ chuẩn cân bằng **560 ảnh thực địa ruộng lúa Việt Nam** (`80 ảnh/lớp × 7 lớp`: `dao_on`, `bac_la`, `kho_van`, `dom_nau`, `vang_lun_virus`, `thieu_dinh_duong_npk`, `la_khoe` từ kho mở `Apache-2.0` `minhhungg/rice-disease-dataset`, có thể mở rộng tới 37.978 ảnh) kèm `danh_muc_anh_benh_lua_tang_2.csv`.
9.  **`09_ket_hop_da_tang/` (Hợp nhất Xác suất 2 Tầng)**: Gồm `bang_anh_xa_nhan_tang_1_va_tang_2.csv`, `cau_hinh_cong_thuc_ket_hop_2_tang.json` (*Log-Linear Bayesian Late Fusion*) và `bang_kiem_thu_ket_hop_xac_suat_2_tang.csv`.

Với đầy đủ 9 phân vùng dữ liệu tách biệt trên, dự án đã hoàn thiện trọn vẹn nguyên liệu cho cả **nhánh Học máy dạng bảng (Dự báo sớm Tầng 1)**, **nhánh Thị giác máy tính (Chẩn đoán ảnh Tầng 2)** và **cơ chế hợp nhất đa phương thức**.
