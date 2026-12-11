# TÀI LIỆU KỸ THUẬT 01: THẨM ĐỊNH TỌA ĐỘ KHÔNG GIAN & XỬ LÝ ĐỊA GIỚI HÀNH CHÍNH 2025

## 1. Đặt vấn đề: Tại sao Tọa độ Địa lý quyết định chất lượng dữ liệu Học máy Nông nghiệp?

Trong dự án này, tọa độ `(vi_do, kinh_do)` không chỉ là thông tin mô tả mà là **tham số truy vấn trực tiếp** vào mô hình tái phân tích khí quyển – mặt đất **ERA5-Land** (độ phân giải lưới ngang $0.1^\circ \times 0.1^\circ \approx 9\text{–}11\text{ km}$) của Open-Meteo và vệ tinh **MERRA-2 / CERES** của NASA POWER.

Nếu đặt tọa độ sai vị trí (ví dụ: lấy mặc định tọa độ UBND tỉnh hoặc trung tâm thành phố trên Google Maps), toàn bộ chuỗi 8 năm thời tiết kéo về sẽ mang **sai số hệ thống (Systematic Bias)** và làm hỏng mối tương quan giữa thời tiết và bệnh lúa.

---

## 2. Kết quả Kiểm định Thực nghiệm Tọa độ Gốc (Geospatial Audit)

Khi chạy script kiểm tra đảo ngược địa danh (Reverse Geocoding qua OpenStreetMap Nominatim) kết hợp kiểm tra tâm ô lưới ERA5-Land thực tế trên bộ 6 tọa độ gợi ý ban đầu, chúng tôi phát hiện **3 nhóm lỗi nghiêm trọng**:

### 2.1. Lỗi 1: Hiệu ứng Đảo nhiệt & Bê tông hóa Đô thị (Urban Surface Bias)
* **Đồng Tháp (Tọa độ cũ: `10.4556, 105.6331`)** rơi thẳng vào khu dân cư nội thị **Phường Cao Lãnh** sát bờ sông Tiền. Trên lưới ERA5-Land, độ ẩm đất tầng mặt (`soil_moisture_0_to_7cm`) ngày 01/01/2024 tại điểm này chỉ đạt **`0.214 m³/m³`**, thấp hơn rất nhiều so với nền ruộng lúa ngập nước vùng Đồng Tháp Mười (`0.348 m³/m³`). Đồng thời, vị trí này mâu thuẫn với mô tả sinh thái là *"Vùng Đồng Tháp Mười"*.
* **Hải Dương (Tọa độ cũ: `20.9373, 106.3146`)** rơi chính giữa trung tâm **Phường Lê Thanh Nghị (TP. Hải Dương)**, cho giá trị độ ẩm đất chỉ **`0.203 m³/m³`** do tỷ lệ bê tông hóa đô thị cao.

### 2.2. Lỗi 2: Lệch Vi khí hậu Ven biển & Bán sơn địa
* **Kiên Giang (Tọa độ cũ: `10.0125, 105.0809`)** nằm sát mép biển nội ô **Rạch Giá** (< 1 km ra vịnh Rạch Giá). Tọa độ sát mép nước khiến thuật toán nội suy của ERA5-Land phải dịch sang ô lưới lân cận `(10.0176, 105.1314)` để tránh ô biển (`NaN`), nhưng tốc độ gió và biên độ nhiệt vẫn mang đặc trưng bờ biển thay vì vùng lúa nội đồng Tứ giác Long Xuyên / Tây sông Hậu.
* **An Giang (Tọa độ cũ: `10.5216, 105.1259`)** rơi vào khu vực giáp vùng Bảy Núi (Tịnh Biên – Châu Phú), địa hình gò đồi bán sơn địa không đại diện cho vùng thâm canh lúa 3 vụ phù sa ngọt.

### 2.3. Lỗi 3: Đa cộng tuyến Khí tượng (Grid Collinearity) giữa Nam Định và Thái Bình
Đây là phát hiện kỹ thuật quan trọng nhất ở khu vực Đồng bằng sông Hồng:
* Tọa độ cũ của **Nam Định (`20.4388, 106.1621`)** đặt tại TP. Nam Định cũ (sâu trong đất liền ~38 km, **mâu thuẫn hoàn toàn** với mô tả sinh thái *"Ven biển"*).
* Khoảng cách đường chim bay giữa TP. Nam Định và TP. Thái Bình (`20.4463, 106.3366`) chỉ khoảng **18 km**. Khi truy vấn lên lưới ERA5-Land:
  * Nam Định cũ $\rightarrow$ Tâm ô lưới `(20.421791, 106.207245)`, độ ẩm đất = `0.288`
  * Thái Bình cũ $\rightarrow$ Tâm ô lưới `(20.421791, 106.297790)`, độ ẩm đất = `0.288`
* Cả hai tỉnh bị ánh xạ lên **cùng một vĩ độ lưới `20.421791`** và chỉ cách nhau đúng 1 mắt lưới kinh độ (~9 km). Nếu giữ nguyên, mô hình Học máy sẽ nhận vào hai véc-tơ thời tiết giống nhau >95% nhưng có nhãn bệnh khác nhau, gây nhiễu ranh giới phân lớp (Decision Boundary).

---

## 3. Phương pháp Hiệu chỉnh Tọa độ về Tâm Vùng Chuyên canh Lúa

Để khắc phục triệt để cả 3 lỗi trên, chúng tôi áp dụng phương pháp **Định tâm Nông học (Agro-Ecological Centroid Placement)**: chọn trung tâm hình học của cụm 2–3 huyện có diện tích gieo cấy lúa lớn nhất và đúng bản chất sinh thái của từng tỉnh.

### Bảng Đối chiếu Trước và Sau Hiệu chỉnh (Lưu tại `01_vi_tri_dia_ly/thong_tin_6_tinh_trong_lua.csv`)

| Mã tỉnh (`ma_tinh`) | Tọa độ cũ (Lỗi) | Tọa độ mới chuẩn hóa | Cụm huyện lúa đại diện | Tâm lưới ERA5 mới | Cải thiện kỹ thuật đạt được |
| :--- | :---: | :---: | :--- | :---: | :--- |
| `kien_giang` | `(10.0125, 105.0809)` | **`(10.0500, 105.2800)`** | Tân Hiệp – Giồng Riềng – Hòn Đất | `(10.0176, 105.2890)` | Dịch sâu 22 km vào rốn lúa Tây sông Hậu, khử nhiễu gió biển Rạch Giá. |
| `an_giang` | `(10.5216, 105.1259)` | **`(10.3800, 105.2800)`** | Thoại Sơn – Châu Thành – Châu Phú | `(10.3691, 105.2771)` | Đặt đúng vùng phù sa ngọt thâm canh 3 vụ lúa lớn nhất tỉnh. |
| `dong_thap` | `(10.4556, 105.6331)` | **`(10.5600, 105.8000)`** | Tháp Mười – Tam Nông – Cao Lãnh | `(10.5800, 105.7937)` | Đúng vùng Đồng Tháp Mười, `do_am_dat` tăng từ `0.214` lên `0.348` (chuẩn đất ruộng). |
| `thai_binh` | `(20.4463, 106.3366)` | **`(20.5000, 106.3800)`** | Đông Hưng – Kiến Xương – Quỳnh Phụ | `(20.4921, 106.4048)` | Tâm vùng lúa trọng điểm Bắc sông Trà Lý, tách biệt khỏi lưới Nam Định. |
| `nam_dinh` | `(20.4388, 106.1621)` | **`(20.2000, 106.2800)`** | Hải Hậu – Xuân Trường – Giao Thủy | `(20.2109, 106.2487)` | Dịch 30 km về vựa lúa ven biển Nam Định, khớp mô tả sinh thái bão/gió mùa. |
| `hai_duong` | `(20.9373, 106.3146)` | **`(20.7800, 106.3200)`** | Tứ Kỳ – Ninh Giang – Thanh Miện | `(20.7733, 106.2892)` | Dịch về vựa lúa Nam Hải Dương, `do_am_dat` tăng từ `0.203` lên `0.250`. |

---

## 4. Giải quyết Bài toán Biến động Địa giới Hành chính Việt Nam (2025)

### 4.1. Thách thức Thực tế khi Thu thập Dữ liệu Giai đoạn 2020 – 2026
Trong quá trình kiểm tra hạ tầng mạng các nguồn dữ liệu nông nghiệp, chúng tôi ghi nhận tác động trực tiếp từ cuộc cải cách hành chính năm 2025:
1. **Cấp Trung ương:** Bộ NN&PTNT hợp nhất thành **Bộ Nông nghiệp và Môi trường**; Cục Trồng trọt và Cục Bảo vệ thực vật hợp nhất thành **Cục Trồng trọt và Bảo vệ thực vật**.
2. **Cấp Địa phương (Sáp nhập tỉnh):**
   * *Kiên Giang + An Giang* $\rightarrow$ **Tỉnh An Giang (mới)**
   * *Đồng Tháp + Tiền Giang* $\rightarrow$ **Tỉnh Đồng Tháp (mới)**
   * *Thái Bình + Hưng Yên* $\rightarrow$ **Tỉnh Hưng Yên (mới)**
   * *Nam Định + Hà Nam + Ninh Bình* $\rightarrow$ **Tỉnh Ninh Bình (mới)**
   * *Hải Dương + Hải Phòng* $\rightarrow$ **TP. Hải Phòng (mới)**

**Hệ quả kỹ thuật:** Nếu một bản tin dịch hại cuối năm 2025 hoặc năm 2026 viết *"Bệnh bạc lá gây hại tại Đông Hưng, Kiến Xương (Hưng Yên) và Hải Hậu (Ninh Bình)"*, một bộ lọc chỉ tìm chuỗi `"Thái Bình"` hoặc `"Nam Định"` sẽ **bỏ sót dữ liệu**; ngược lại nếu gán cả tỉnh Hưng Yên/Ninh Bình mới vào sẽ **lẫn dữ liệu của tỉnh khác**.

### 4.2. Giải pháp: Bảng Ánh xạ 64 Huyện Trồng lúa (`anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv`)
Chúng tôi đã xây dựng bảng tra cứu chuẩn gồm **64 đơn vị cấp huyện/thị** thuộc địa giới gốc của 6 tỉnh (trước sáp nhập), lưu trữ tại `data/01_vi_tri_dia_ly/anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` với cấu trúc:
* `ten_huyen`, `tu_khoa_tim_kiem` (từ khóa chuẩn hóa để khớp văn bản NLP theo ranh giới từ; trong `scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py` đã tự động loại trừ danh sách các tên huyện trùng lặp liên tỉnh như *Châu Thành, Tam Nông, Thanh Bình, Phú Tân, Tân Châu, Chợ Mới, An Phú* khi khớp đơn lẻ để chống gán nhầm tỉnh).
* `ma_tinh`, `ten_tinh_goc` (giữ cố định không gian sinh thái 6 tỉnh xuyên suốt từ 2019 đến 2026).
* `ten_tinh_sau_2025` (hỗ trợ tra cứu trên cổng thông tin tỉnh mới).

Nhờ thiết kế này, không gian đặc trưng địa lý của mô hình Học máy luôn **bất biến theo tọa độ sinh thái thực**, hoàn toàn miễn nhiễm với các thay đổi tên gọi hành chính theo thời gian.
