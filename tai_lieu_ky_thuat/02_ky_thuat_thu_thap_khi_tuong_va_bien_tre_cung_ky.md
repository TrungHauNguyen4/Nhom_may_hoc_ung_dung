# TÀI LIỆU KỸ THUẬT 02: KỸ THUẬT THU THẬP KHÍ TƯỢNG ĐA NGUỒN, ĐẶC TRƯNG SINH HỌC & BIẾN TRỄ CÙNG KỲ

## 1. Cơ sở Sinh học – Khí tượng Nông nghiệp trong Dự báo Bệnh hại Lúa

Sự phát sinh và bùng phát thành dịch của các tác nhân nấm (*Pyricularia oryzae*, *Rhizoctonia solani*) và vi khuẩn (*Xanthomonas oryzae*) trên ruộng lúa tuân theo nguyên lý **"Tam giác bệnh hại" (Disease Triangle)**: *Cây ký chủ mẫn cảm (Giai đoạn sinh trưởng) + Nguồn mầm bệnh lưu tồn (Dữ liệu lịch sử) + Điều kiện ngoại cảnh thuận lợi trong 7–14 ngày trước phát bệnh*.

Vì vậy, hệ thống thu thập khí tượng trong `scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py` được thiết kế với 3 yêu cầu kỹ thuật khắt khe:
1. **Đa nguồn đối chứng:** Kết hợp mô hình tái phân tích mặt đất **ERA5-Land (Open-Meteo)** và dữ liệu vệ tinh khí tượng nông nghiệp **NASA POWER**.
2. **Độ phân giải dưới ngày (Sub-daily / Hourly Aggregation):** Không chỉ lấy trung bình ngày mà phải đo được **số giờ ướt lá ban đêm** từ dữ liệu từng giờ (`hourly`).
3. **Chuỗi đệm lịch sử (Historical Buffer):** Kéo lùi về từ `01/01/2019` đến `30/11/2026` (`2.891 ngày/tỉnh`) để đảm bảo tính trọn vẹn khi tạo biến trễ cùng kỳ năm trước (`YoY Lag`) cho giai đoạn từ năm `2020` trở đi.

---

## 2. Kỹ thuật Khai thác Nguồn 1: Open-Meteo Historical Weather API

* **Endpoint sử dụng:** `https://archive-api.open-meteo.com/v1/archive`
* **Múi giờ chuẩn hóa:** `Asia/Ho_Chi_Minh` (`UTC+7`) — bắt buộc chỉ định rõ để ranh giới ngày (`00:00–23:00`) và khung giờ ban đêm (`20:00–08:00`) khớp đúng nhịp sinh lý ngày/đêm tại Việt Nam.

### 2.1. Phát hiện & Xử lý Lỗi Tham số API (`HTTP 400 Bad Request`)
Trong quá trình kiểm thử trực tiếp với máy chủ Open-Meteo, chúng tôi phát hiện hai tên biến phổ biến trong tài liệu tham khảo là `soil_temperature_0_to_7cm` và `soil_moisture_0_to_7cm` chỉ hợp lệ ở truy vấn `hourly=`, nếu truyền nguyên tên vào `daily=` máy chủ trả về lỗi:
> `{"error":true,"reason":"Invalid value: Cannot initialize ForecastVariableDaily from invalid String value soil_temperature_0_to_7cm"}`

**Cách xử lý chuẩn trong code:** Bổ sung hậu tố thống kê ngày `_mean` (`soil_temperature_0_to_7cm_mean`, `soil_moisture_0_to_7cm_mean`), giúp truy vấn `daily` hoạt động ổn định 100% và không có bất kỳ giá trị khuyết (`null`) nào trên toàn bộ `17.346` dòng dữ liệu.

### 2.2. Kỹ thuật Tính Đặc trưng "Thời gian Ướt lá Ban đêm" (Leaf Wetness Duration Proxy)
Trong bệnh học thực vật, độ ẩm trung bình ngày (`do_am_tb_phan_tram = 82%`) đôi khi che khuất thực tế rằng ban trưa nắng gắt ẩm độ giảm xuống `65%`, nhưng suốt 10 tiếng ban đêm ẩm độ đạt `94–98%` kèm đọng sương — đủ để bào tử nấm *Đạo ôn* nảy mầm và xâm nhiễm qua biểu bì lá!

Để giải quyết hạn chế của dữ liệu cấp ngày, pipeline kéo đồng thời chuỗi **`hourly=relative_humidity_2m`** (`2.891 ngày × 24 giờ = 69.384 điểm dữ liệu giờ/tỉnh`, tổng cộng **`416.304` bản ghi giờ** cho 6 tỉnh) và tính 2 đặc trưng sinh học chuyên sâu:

$$\text{so\_gio\_am\_cao\_24h}(d) = \sum_{h=0}^{23} \mathbb{I}\big(\text{RH}_{d,h} \ge 90\%\big)$$

$$\text{so\_gio\_uot\_la\_ban\_dem\_20h\_08h}(d) = \sum_{h \in [20..23] \cup [0..8]} \mathbb{I}\big(\text{RH}_{d,h} \ge 90\%\big)$$

Đồng thời tính thêm:
* **Biên độ nhiệt ngày đêm:** `bien_do_nhiet_ngay_dem_c = nhiet_do_cao_nhat_c - nhiet_do_thap_nhat_c` *(biên độ $>8^\circ\text{C}$ làm giảm sức đề kháng vách tế bào lúa đối với nấm đạo ôn)*.
* **Số giờ nắng thực tế:** `so_gio_nang = sunshine_duration / 3600` *(quy đổi từ giây sang giờ)*.
* **Đóng gói module dùng chung chống lệch Huấn luyện – Triển khai (`Train–Serve Skew`):** Toàn bộ hàm tính giờ ướt lá ban đêm (`tinh_gio_uot_la_tu_chuoi_gio`), hàm tổng hợp 21 biến cửa sổ 7 ngày & 14 ngày (`tinh_dac_trung_thoi_tiet_7_14_ngay`) và hàm mã hóa lượng giác chu kỳ tuần/tháng (`ma_hoa_chu_ky_thoi_gian`) đã được chuẩn hóa tại [`src/tinh_dac_trung.py`](../src/tinh_dac_trung.py) để dùng chung thống nhất giữa script tổng hợp, Notebook và ứng dụng dự báo.

---

## 3. Kỹ thuật Khai thác Nguồn 2: NASA POWER Agroclimatology API (Đối chứng Độc lập)

* **Endpoint sử dụng:** `https://power.larc.nasa.gov/api/temporal/daily/point` (`community=AG`, `format=JSON`).
* **Xử lý giá trị khuyết đặc thù của NASA (`-999`):** Khác với chuẩn JSON thông thường dùng `null`, NASA POWER mã hóa các ngày chưa kịp tổng hợp bức xạ vệ tinh bằng số âm `-999.0` (ghi nhận 12 ô trên tổng số 17.346 dòng ở cột `ALLSKY_SFC_SW_DWN` của 2 ngày cuối tháng 11/2026). Nếu đưa thẳng `-999` vào mô hình Học máy sẽ làm lệch nghiêm trọng trung bình và phương sai!
* **Xử lý trong pipeline:** Mọi giá trị $\le -900$ tự động được chuyển về chuỗi rỗng `""` (`NaN` chuẩn), đồng thời toàn bộ 9 mã kỹ thuật vệ tinh được ánh xạ sang tiếng Việt không dấu dễ hiểu:
  * `T2M`, `T2M_MAX`, `T2M_MIN` $\rightarrow$ `nhiet_do_tb_c`, `nhiet_do_cao_nhat_c`, `nhiet_do_thap_nhat_c`
  * `T2MDEW` $\rightarrow$ `diem_suong_c`
  * `RH2M` $\rightarrow$ `do_am_tuong_doi_phan_tram`
  * `PRECTOTCORR` $\rightarrow$ `luong_mua_hieu_chinh_mm`
  * `WS10M_MAX` $\rightarrow$ `toc_do_gio_toi_da_ms`
  * `ALLSKY_SFC_SW_DWN` $\rightarrow$ `buc_xa_mat_troi_mjm2`
  * `GWETTOP` $\rightarrow$ `do_am_tang_dat_mat_ty_le`

---

## 4. Thiết kế Lịch Mùa vụ (`03_lich_mua_vu`) & Biến Trễ Cùng kỳ Năm trước (`04_du_lieu_cung_ky_nam_truoc`)

### 4.1. Mô hình hóa Hiện tượng "Gối vụ" tại ĐBSCL và "Nghỉ đông" tại ĐBSH
Bảng `quy_tac_lich_mua_vu_52_tuan.csv` (`104 dòng = 52 tuần × 2 vùng`) không gán cứng 1 tháng = 1 vụ đơn lẻ, mà thiết kế 3 trường bổ trợ quan trọng:
1. `mua_vu_chinh` và `mua_vu_goi_dau`: Bắt chính xác các tuần chuyển giao tại ĐBSCL (tuần 11–14: thu hoạch *Đông Xuân* song song xuống giống *Hè Thu*; tuần 27–31: *Hè Thu* gối *Thu Đông*; tuần 38–44: *Thu Đông* gối *Đông Xuân*).
2. `la_giai_doan_chuyen_vu` (`0` hoặc `1`): Cờ nhị phân giúp mô hình nhận biết thời điểm tồn tại đồng thời cả lúa chín (nhạy cảm *Đạo ôn cổ bông, Lem lép hạt*) và lúa mạ (nhạy cảm *Bọ trĩ, Đạo ôn lá*).
3. Trạng thái `Nghi_dong` (`Khong_trong_lua`) cho các tuần `43..52` tại `DBSH` (cuối tháng 10 đến hết tháng 12, khi đồng ruộng miền Bắc đã gặt xong lúa Mùa và chuyển sang trồng cây vụ Đông hoặc phơi ải).
4. **Chuẩn hóa trực tiếp cột `giai_doan_chuan` về đúng 5 giai đoạn sinh trưởng (`Ma, De_nhanh, Lam_dong, Tro, Chin`):** Ở tuần chuyển vụ (`la_giai_doan_chuyen_vu = 1`), lấy giai đoạn của vụ chính; các khoảng liên tiếp mang nhãn kép (`Tro_chin`, `De_nhanh / Lam_dong`, `Ma / De_nhanh`) trong cùng `(ma_vung, mua_vu_chinh)` được chia nửa đầu là pha trước và nửa sau là pha sau (khoảng lẻ tuần thì tuần giữa thuộc nửa đầu). Thiết kế này giúp mô hình không bị rò rỉ nhãn từ cách viết tiếng Việt trong bản tin và khớp 100% với đầu ra nội suy `DAS` khi triển khai.

### 4.2. Thuật toán Cửa sổ Trượt 3 Tuần (`[W-1, W, W+1]`) cho Dữ liệu Cùng kỳ Năm trước (`YoY Lag`)
Khi tính đặc trưng cùng kỳ năm trước tại `so_sanh_cung_ky_theo_tinh/<ma_tinh>_cung_ky_nam_truoc_2020_2026.csv` (`361 tuần/tỉnh × 6 = 2.166 dòng`), chúng tôi giải quyết 2 bài toán thực tế:
1. **Khử lỗi mất năm đầu (`Cold-Start Lag`):** Nhờ đã kéo dữ liệu thời tiết năm `2019` làm lớp đệm, ngay từ tuần 1 của năm `2020`, toàn bộ 6 tỉnh đã có đầy đủ giá trị `*_cung_ky_nam_truoc` mà không bị mất dòng nào.
2. **Khử lệch pha lịch Âm – Dương / Tiết khí:** Nông lịch gieo cấy lúa Việt Nam (nhất là vụ Chiêm Xuân quanh Tết Nguyên đán) có độ xê dịch 1–2 tuần trên lịch Dương giữa các năm. Thay vì đối chiếu cứng tuần `(nam - 1, tuan = W)` dễ gặp nhiễu ngẫu nhiên của một tuần mưa/nắng đơn lẻ, pipeline tính trung bình trên **cửa sổ lân cận 3 tuần `[W-1, W, W+1]` của năm `T-1`** (có xử lý vòng lặp biên tuần 1 $\leftrightarrow$ tuần 52):

$$\bar{X}_{\text{cùng kỳ}}(T, W) = \frac{1}{3} \sum_{k \in \{-1, 0, +1\}} X_{\text{tuần}}(T-1, W+k)$$

$$\Delta X_{\text{YoY}}(T, W) = X_{\text{tuần}}(T, W) - \bar{X}_{\text{cùng kỳ}}(T, W)$$

Bộ biến chênh lệch `chenh_lech_nhiet_do_cung_ky_c`, `chenh_lech_do_am_cung_ky_phan_tram`, `chenh_lech_luong_mua_cung_ky_mm` giúp mô hình Học máy phát hiện trực tiếp **dị thường thời tiết (Weather Anomalies)** so với nền khí hậu thông thường của chính tuần đó tại địa phương đó. Bên cạnh khí tượng cùng kỳ, ở bước tổng hợp (`scripts/06`), hệ thống còn tính **4 cờ bệnh cùng kỳ năm trước** (`cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep`) theo phép hợp `OR` trên đúng cửa sổ `[W-1, W, W+1]` năm `T-1`, đi kèm cờ chỉ báo đầu chuỗi **`cung_ky_khong_co_du_lieu`** (`1` khi năm trước chưa có dữ liệu giám sát, điền `0` cho 4 cờ bệnh ở Notebook P1 để mô hình không nhầm với trạng thái xác thực không có bệnh).
