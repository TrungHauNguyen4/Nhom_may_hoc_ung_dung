# TÀI LIỆU KỸ THUẬT 03: KỸ THUẬT THẨM ĐỊNH NGUỒN SỐNG, KHAI THÁC ĐA KÊNH & BÓC TÁCH NHÃN DỊCH HẠI LÚA

## 1. Thách thức Thực tế khi Thu thập Nhãn Bệnh hại Lúa tại Việt Nam

Nhãn mục tiêu (`nhan_benh_chinh`) là thành phần khó thu thập nhất của dự án vì Việt Nam chưa có cổng Open Data cung cấp sẵn file CSV diện tích nhiễm bệnh lúa theo tuần/tỉnh. Hơn nữa, quá trình kiểm tra kết nối mạng tự động (`HTTP HEAD/GET Probe`) đối với danh sách URL tham khảo ban đầu cho thấy:
* **100% (6/6) tên miền Sở NN&PTNT cấp tỉnh cũ** (`chicucttbvtvdongthap.gov.vn`, `sonnptnt.angiang.gov.vn`, `snnptnt.kiengiang.gov.vn`, `sonongnghiep.thaibinh.gov.vn`, `snnptnt.namdinh.gov.vn`, `sonnptnt.haiduong.gov.vn`) và `cuctrongtrot.gov.vn` **đều không còn phân giải được DNS** (do thay đổi hạ tầng cổng thông tin và sáp nhập Bộ/Tỉnh năm 2025).
* Thậm chí trên kho quốc tế, một số mã bản ghi do công cụ tìm kiếm tổng hợp tự động gợi ý (như `zenodo.org/records/13358055`) khi kiểm tra trực tiếp qua Zenodo REST API thực chất lại là bài báo vi sinh y học không liên quan đến cây lúa.

Từ thực tế đó, chúng tôi thiết lập nguyên tắc kỹ thuật bắt buộc: **Mọi nguồn đưa vào dự án phải vượt qua kiểm định kết nối `HTTP 200` và kiểm tra nội dung mẫu thực tế trước khi viết bộ thu thập**.

---

## 2. Khám phá Kỹ thuật Đột phá: Khai thác Kho Bản tin Tuần Quốc gia qua WordPress REST API (VFA)

Khi phân tích cấu trúc DOM và REST endpoint của cổng thông tin **Hiệp hội Lương thực Việt Nam (`https://vietfood.org.vn`)**, chúng tôi phát hiện hệ thống vận hành trên nền tảng có mở cổng **WordPress JSON API v2** công khai:
* `GET https://vietfood.org.vn/wp-json/wp/v2/categories?per_page=100`
  * Danh mục `id = 41` (`du-bao-sau-benh`): Chứa trọn bộ **168 Bản tin định kỳ hàng tuần *"Tình hình sinh vật gây hại cây lúa"*** kéo dài liên tục từ tháng `05/2021` đến tháng `01/2026`!
  * Danh mục `id = 39` (`tien-do-san-xuat`): Chứa **18 Báo cáo tổng hợp tiến độ gieo sạ – thu hoạch lúa**.

### Giá trị Đặc biệt của 168 Bản tin Tuần này:
Mỗi bản tin là báo cáo tổng hợp chính quy theo biểu mẫu thống nhất của ngành Bảo vệ thực vật trên phạm vi toàn quốc, gồm 3 phần chuẩn hóa:
1. **Mục I – Tình hình thời tiết & Sinh trưởng cây lúa:** Nêu rõ diện tích và giai đoạn sinh trưởng (*Mạ, Đẻ nhánh, Đòng – Trỗ, Chín*) của `Các tỉnh Bắc Bộ` và `Các tỉnh Nam Bộ`.
2. **Mục II – Tình hình SVGH chủ yếu trong tuần:** Liệt kê từng đối tượng dịch hại (*Bệnh đạo ôn lá, Bệnh đạo ôn cổ bông, Bệnh bạc lá, Bệnh khô vằn, Bệnh đen/lem lép hạt, Rầy hại lúa, Sâu cuốn lá nhỏ...*) kèm **tổng diện tích nhiễm (ha)**, **diện tích nhiễm nặng (ha)**, so sánh với kỳ trước & cùng kỳ năm trước (`CKNT`), và quan trọng nhất là câu chuẩn hóa:
   > *"Phân bố chủ yếu tại các tỉnh: Thái Bình, Nam Định, Hải Dương, ... An Giang, Đồng Tháp, Kiên Giang..."*
3. **Mục III – Dự báo SVGH tuần tới:** Đưa ra cảnh báo xu thế bệnh tuần kế tiếp riêng cho từng tiểu vùng (`a) Các tỉnh Bắc Bộ`, `d) Các tỉnh Nam Bộ`).

---

## 3. Khai thác Bổ sung 3 Kênh Độc lập (PPD, Báo Nông nghiệp, Khuyến nông)

Để làm giàu dữ liệu sự kiện dịch hại và tài liệu chuyên môn (lưu tách biệt hoàn toàn trong `05_nhan_dich_hai_lua/nguon_thu_thap_goc/`), script `04_thu_thap_ban_tin_dich_hai_viet_nam.py` triển khai thêm 3 kỹ thuật thu thập chuyên biệt:

1. **Cục Trồng trọt & Bảo vệ thực vật (`01_cuc_bvtv_ppd/`):**
   * Xử lý cơ chế phân trang **ASP.NET WebForms PostBack** (`__VIEWSTATE`, `__EVENTVALIDATION`, `__EVENTTARGET = ctl00$cphMain$ctl00$pager`) trên trang `https://www.ppd.gov.vn/canh-bao-svgh.html`.
   * Thu thập 16 văn bản chỉ đạo chuyên ngành và tự động tải về 4 tệp văn bản gốc đính kèm (`.pdf`/`.doc`), bao gồm tài liệu chuyên sâu `luu_y_phong_tru_benh_dao_on_2021.doc`, công điện phòng trừ dịch hại và quyết định quy trình IPM trên cây trồng.
   * *Lọc sạch dữ liệu ngoại lai:* Trong quá trình kiểm định sau tải về, các phụ lục PDF quy trình IPM trên cây ăn quả (bưởi, cam, xoài, chuối...) đi kèm Quyết định 5114 đã được lọc bỏ để giữ thư mục đính kèm tinh gọn 100% phục vụ cây lúa và BVTV đại cương.
2. **Báo Nông nghiệp và Môi trường (`04_bao_nong_nghiep/`):**
   * Phát hiện form tìm kiếm thực của tòa soạn là `/?mod=archive&act=search&search=<tu_khoa>` (thay vì `/tim-kiem.html` chỉ trả về tin trang chủ).
   * Thực hiện 14 truy vấn chuyên biệt theo tổ hợp *(tên bệnh × tên tỉnh)*, thu thập toàn văn **97 bài báo chuyên sâu về dịch hại lúa** kèm ngày xuất bản chuẩn từ thẻ `<meta property="article:published_time">`.
3. **Trung tâm Khuyến nông Quốc gia (`03_khuyen_nong_quoc_gia/`):**
   * Thu thập 8 bài hướng dẫn kỹ thuật quản lý dịch hại theo mùa vụ Bắc – Nam.

---

## 4. Thiết kế Bộ Bóc tách Cấu trúc NLP Regex & Xử lý Lỗi Cắt cụt Văn bản

Quá trình chuyển đổi 168 bản tin văn bản dài (5.000 – 13.000 ký tự/bản tin) thành bảng cấu trúc `nhan_benh_lua_theo_tuan_6_tinh.csv` (`1.008 dòng`) đã trải qua **2 vòng tinh chỉnh kỹ thuật quan trọng**:

### 4.1. Phát hiện & Khắc phục Lỗi Cắt cụt Danh sách Tỉnh (Regex Truncation Bug)
* **Ở vòng chạy thử nghiệm đầu tiên:** Biểu thức chính quy giới hạn độ dài mỗi mục bệnh ở mức `520 ký tự` và chỉ dùng dấu ngắt mục dạng số `1.2.`, `1.3.` hoặc `– Bệnh`. Kiểm định thống kê phát hiện tỉnh `Hải Dương` bị `0` ca dương tính và bệnh `Kho_van` chỉ bắt được `4` ca!
* **Phân tích nguyên nhân gốc (Root Cause Analysis):**
  1. Trong nhiều bản tin giai đoạn 2021–2024, các mục dịch hại được ngăn cách bởi dấu gạch ngang đứng trước tên côn trùng/động vật hại (như `; – Rầy hại lúa:`, `; – Sâu cuốn lá nhỏ:`, `; – Ốc bươu vàng:`, `; – Chuột:`), khiến biểu thức ngắt cũ bỏ lỡ ranh giới của bệnh `Khô vằn`.
  2. Nhiều đoạn liệt kê tới hơn 20 tỉnh thành kéo dài tới **600–900 ký tự** (ví dụ bản tin `2024-05-16`, từ khóa `"Hải Dương"` xuất hiện ở ký tự thứ ~580, ngay sau ngưỡng cắt 520 ký tự!).
* **Giải pháp ở vòng tinh chỉnh hoàn thiện:**
  * Mở rộng cửa sổ quét mỗi mục bệnh lên **`1.200 ký tự`** kết hợp bộ nhận diện điểm dừng ngữ cảnh chính xác (`ITEM_STOP` bắt đầy đủ cả đánh số `\d+\.\d+\.` lẫn chuỗi phân cách `; – (Bệnh|Sâu|Rầy|Ốc|Chuột|Bọ|Lúa cỏ|Muỗi|Nhện)`).
  * Chuẩn hóa Unicode về dạng dựng sẵn **`NFC`** (`unicodedata.normalize('NFC', text)`) trước khi khớp từ khóa nhằm triệt tiêu lỗi lệch mã dấu tiếng Việt tổ hợp (`NFD`) và dựng sẵn (`NFC`).
* **Kết quả sau tinh chỉnh:** Số bản ghi dương tính thực tế tăng từ `455` lên **`524` bản ghi có bệnh**, trong đó `Kho_van` tăng vọt từ `4` lên **`39` ca**, `Bac_la` đạt **`177` ca**, nhóm `Dao_on` đạt **`255` ca** (`160` cổ bông + `95` đạo ôn lá), `Lem_lep_hat` đạt **`51` ca**, và cả 6/6 tỉnh đều có đầy đủ dữ liệu ghi nhận dịch!

### 4.2. Giải quyết Thiên lệch Báo chí (Reporting Bias) khi Tạo Nhãn `Khong_benh`
Một bẫy kinh điển trong Học máy ứng dụng là gán nhãn `0` (`Khong_benh`) cho mọi tuần không tìm thấy bài báo. Cách đó sai về mặt thống kê vì báo chí chỉ viết bài khi dịch bùng phát lớn; một tuần không có bài báo có thể vẫn đang nhiễm bệnh rải rác hoặc đơn giản là phóng viên không đưa tin.

Trong bộ dữ liệu này, **484 dòng nhãn `Khong_benh`** trong `nhan_benh_lua_theo_tuan_6_tinh.csv` được sinh ra **100% từ các tuần ĐÃ CÓ Bản tin giám sát định kỳ cấp Quốc gia**: tức là tuần đó hệ thống BVTV cả nước có thực hiện điều tra đồng ruộng và lập báo cáo, nhưng tỉnh mục tiêu không nằm trong nhóm tỉnh có diện tích nhiễm đáng kể. Nhờ đó, nhãn `Khong_benh` thực sự mang ý nghĩa **"An toàn / Dưới ngưỡng bùng phát dịch"** một cách khách quan.

---

## 5. Xác thực Dữ liệu Mở Quốc tế Đối chiếu (`06_du_lieu_quoc_te_doi_chieu`)

Thông qua truy vấn trực tiếp vào công cụ tìm kiếm của Zenodo API (`https://zenodo.org/api/records?q=rice+pest+surveillance+weekly+weather`), chúng tôi đã xác định đúng mã bản ghi chuẩn **`21972083`** (*A dataset of seven-year weekly rice pest surveillance, climate, and lunar-phase observations from Midsayap, Philippines*) gồm 15 tệp dữ liệu (366 tuần quan trắc liên tục kết hợp khí tượng NASA POWER), tải về đầy đủ và Việt hóa toàn bộ tên tệp/tên cột để nhóm có thể dùng kiểm thử kiến trúc mô hình chuỗi thời gian độc lập với dữ liệu Việt Nam.
