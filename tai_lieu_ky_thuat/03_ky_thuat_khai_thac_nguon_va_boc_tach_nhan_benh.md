# TÀI LIỆU KỸ THUẬT 03: KỸ THUẬT THẨM ĐỊNH NGUỒN SỐNG, THU THẬP BỔ SUNG ĐBSH & BÓC TÁCH NHÃN ĐA NHÃN

## 1. Thách thức Thực tế khi Thu thập Nhãn Bệnh hại Lúa tại Việt Nam

Nhãn mục tiêu (4 cờ bệnh đa nhãn `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep`) là thành phần khó thu thập và dễ phát sinh sai lệch phương pháp luận nhất vì Việt Nam chưa có cổng Open Data cung cấp sẵn file CSV diện tích nhiễm bệnh lúa theo tuần/tỉnh. Quá trình kiểm tra kết nối mạng tự động (`HTTP HEAD/GET Probe`) đối với danh sách URL tham khảo ban đầu cho thấy:
* **100% (6/6) tên miền Sở NN&PTNT cấp tỉnh cũ** (`chicucttbvtvdongthap.gov.vn`, `sonnptnt.angiang.gov.vn`, `snnptnt.kiengiang.gov.vn`, `sonongnghiep.thaibinh.gov.vn`, `snnptnt.namdinh.gov.vn`, `sonnptnt.haiduong.gov.vn`) và `cuctrongtrot.gov.vn` **đều đã ngừng phân giải DNS** sau đợt sáp nhập Bộ/Tỉnh tháng 07/2025.
* Trên kho quốc tế, một số mã bản ghi gợi ý tự động (như `zenodo.org/records/13358055`) khi kiểm tra trực tiếp qua Zenodo REST API thực chất là bài báo vi sinh y học không liên quan đến cây lúa.

Từ thực tế đó, mọi nguồn đưa vào dự án đều phải vượt qua kiểm định kết nối `HTTP 200`, lưu trữ toàn văn JSON/CSV tách biệt từng nguồn trong `data/05_nhan_dich_hai_lua/nguon_thu_thap_goc/` và kiểm định cấu trúc tự động trước khi trích xuất nhãn.

---

## 2. Khai thác Kho 168 Bản tin Tuần Quốc gia qua WordPress REST API (VFA)

Khi phân tích REST endpoint của cổng thông tin **Hiệp hội Lương thực Việt Nam (`https://vietfood.org.vn`)**, nhóm phát hiện cổng **WordPress JSON API v2** công khai:
* Danh mục `id = 41` (`du-bao-sau-benh`): Lưu trữ trọn bộ **168 Bản tin định kỳ hàng tuần *"Tình hình sinh vật gây hại cây lúa"*** kéo dài liên tục giai đoạn `2021–2026`.
* Danh mục `id = 39` (`tien-do-san-xuat`): Chứa **18 Báo cáo tổng hợp tiến độ gieo sạ – thu hoạch lúa**.

Mỗi bản tin là báo cáo tổng hợp theo biểu mẫu thống nhất gồm 3 phần chuẩn hóa:
1. **Mục I – Tình hình thời tiết & Sinh trưởng cây lúa:** Thống kê diện tích đứng ruộng (`ha`) theo từng giai đoạn sinh trưởng tại `2.1. Các tỉnh Bắc Bộ` và `2.4. Các tỉnh Nam Bộ`.
2. **Mục II – Tình hình SVGH chủ yếu trong tuần:** Nêu từng đối tượng dịch hại (*Bệnh đạo ôn lá, Bệnh đạo ôn cổ bông, Bệnh bạc lá, Bệnh khô vằn, Bệnh đen/lem lép hạt...*) kèm tổng diện tích nhiễm (`ha`) và danh sách địa phương: *"Phân bố chủ yếu tại các tỉnh: ..."*.
3. **Mục III – Dự báo SVGH tuần tới:** Cảnh báo xu thế dịch hại tuần kế tiếp theo từng vùng.

---

## 3. Khai thác Đa Kênh & Thu thập Bổ sung Chuyên sâu cho Vùng ĐBSH (5 Kho Nguồn Gốc)

Để khắc phục hiện tượng bản tin VFA thiên về vùng sản xuất lúa hàng hóa ĐBSCL (ít nhắc tên các tỉnh ĐBSH khi diện tích nhiễm nhỏ – lỗi **Reporting Bias L3**), [`scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py`](../scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py) khai thác và lưu trữ tách biệt **5 kho văn bản gốc**:

1. **Hiệp hội Lương thực Việt Nam (`02_hiep_hoi_luong_thuc_vfa/`):** 168 bản tin giám sát định kỳ hàng tuần cấp quốc gia.
2. **Cục Trồng trọt & Bảo vệ thực vật (`01_cuc_bvtv_ppd/`):** Xử lý phân trang **ASP.NET WebForms PostBack** trên `ppd.gov.vn`, thu thập 16 văn bản chỉ đạo và 4 tài liệu đính kèm `.pdf`/`.doc` chuyên ngành lúa & IPM.
3. **Báo Nông nghiệp và Môi trường (`04_bao_nong_nghiep/`):** Khai thác endpoint `/?mod=archive&act=search&search=<tu_khoa>`, lưu trữ toàn văn 97 bài báo dịch hại lúa kèm ngày xuất bản từ thẻ `<meta property="article:published_time">`.
4. **Trung tâm Khuyến nông Quốc gia (`03_khuyen_nong_quoc_gia/`):** 8 bài hướng dẫn quản lý dịch hại theo mùa vụ Bắc – Nam.
5. **Kho bổ sung chuyên sâu Miền Bắc – ĐBSH (`05_bo_sung_mien_bac_dbsh/` — `89` văn bản):**
   * Thu thập trực tiếp từ **Chi cục TT&BVTV Hải Phòng mới** (`chicuctrongtrotvabaovethucvat.haiphong.gov.vn` — phụ trách địa bàn Hải Dương sau sáp nhập 07/2025), **Sở NN&MT Hưng Yên mới** & cổng huyện *Đông Hưng, Kiến Xương* (địa bàn Thái Bình), **Sở NN&MT Ninh Bình mới** & cổng huyện *Nam Trực, Hải Hậu, Giao Thủy, Nghĩa Hưng* (địa bàn Nam Định), cùng Báo Hải Dương / Hải Phòng.
   * **Kỹ thuật cô lập vùng nội dung chính (DOM Main-Content Isolation):** Trước khi chạy Regex tìm tên bệnh, bộ bóc tách cắt bỏ hoàn toàn các khối thanh bên / chân trang (*"Tin khác", "Tin liên quan", "Bài viết mới"*) để không khớp nhầm tiêu đề các bài viết khác trên cùng trang web.
   * **Ánh xạ 64 huyện sau sáp nhập 07/2025:** Sử dụng bảng `anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv` (loại trừ 7 tên huyện trùng lặp liên tỉnh) để quy chiếu chính xác các văn bản tỉnh mới về đúng 3 tỉnh gốc `thai_binh`, `nam_dinh`, `hai_duong`. Kết quả trích xuất được **`52` bản ghi sự kiện/thông báo chuẩn hóa** trong `su_kien_benh_lua_tu_bao_chi_6_tinh.csv` (trong đó **`36` bản ghi thuộc ĐBSH**, bao gồm **`10` thông báo chính thức từ Chi cục TT&BVTV tỉnh** với cả `5` thông báo xác thực âm tính không phát sinh ổ dịch bệnh lúa).

---

## 4. Nâng cấp Bộ Bóc tách NLP Regex `v2.0` Sang Đa nhãn & Kiểm soát Độ tin cậy Nhãn

### 4.1. Khắc phục Triệt để Lỗi Cắt cụt Văn bản & Lỗi Đơn nhãn Thứ tự Cố định (`L1`)
* **Mở rộng cửa sổ quét & `re.finditer` toàn diện:** Sử dụng biểu thức điểm dừng `ITEM_STOP` nhận diện đầy đủ cả mục đánh số lẫn dấu ngắt đối tượng sâu hại (`; – Rầy`, `; – Sâu cuốn lá`, `; – Ốc bươu vàng`...), chuẩn hóa Unicode `NFC`, và dùng `re.finditer` quét trọn mọi khối mô tả bệnh trong Phần II (tránh khớp nhầm từ nhắc thoáng qua ở đoạn mở đầu).
* **Kiểm định tự động cấu trúc bản tin (`T3`):** Mọi bản tin tuần VFA đều phải qua chốt kiểm tra tự động phát hiện $\ge 1$ khối SVGH; kết quả **`168/168` bản tin đạt `100%`** (`0` bản tin lỗi định dạng).
* **Chuyển từ chọn bệnh đầu tiên sang Đa nhãn 4 cờ nhị phân (`Q1`):** Thay vì gán `primary_label = matched_diseases[0]` khiến bệnh đứng đầu danh sách (`Dao_on`) che khuất các bệnh đồng nhiễm phía sau, bộ bóc tách xuất đầy đủ **4 cờ nhị phân độc lập**:
  * `co_dao_on` (gộp `Dao_on_la` + `Dao_on_co_bong`): **`288`** dòng dương tính trong VFA (`324` toàn tập thô).
  * `co_bac_la`: **`401`** dòng dương tính trong VFA (`426` toàn tập thô).
  * `co_kho_van`: tăng từ `39` (đơn nhãn cũ) lên **`89`** dòng trong VFA (**`108`** toàn tập thô).
  * `co_lem_lep`: tăng vọt từ `51` (đơn nhãn cũ) lên **`425`** dòng trong VFA (**`436`** toàn tập thô).

### 4.2. Bóc tách Giai đoạn Diện tích Đứng ruộng Lớn nhất Làm Cột Tham khảo (`R6`)
Ở Phần I.2 của bản tin VFA (`2.1. Các tỉnh Bắc Bộ` và `2.4. Các tỉnh Nam Bộ`), hàm `extract_stage_for_province_or_region` ưu tiên câu nêu đích danh tỉnh; nếu chỉ có bảng thống kê toàn miền thì cộng dồn diện tích đứng ruộng hiện tại (`ha`, loại trừ phần đã thu hoạch) để chọn giai đoạn chiếm diện tích lớn nhất. Cột `giai_doan_lua_ghi_nhan_tho` này **chỉ dùng để kiểm chứng tỉ lệ khớp với lịch mùa vụ chuẩn ở Notebook P1 (`R6`)**, không đưa vào ma trận đặc trưng `X`.

### 4.3. Phân tầng Độ tin cậy Nhãn `do_tin_cay_nhan` Chống Thiên lệch Đưa tin (`L3, R2`)
Mỗi bản ghi được gắn cặp thuộc tính truy vết **`nguon_nhan`** (`vfa`, `chi_cuc_tinh`, `bao_chi`) và **`do_tin_cay_nhan`**:
* **`do_tin_cay_nhan = 'cao'`:** Gán cho toàn bộ các tuần giám sát tại vùng trọng tâm ĐBSCL của VFA, mọi tuần tại ĐBSH có ghi nhận bệnh dương tính, và mọi thông báo định kỳ chính thức từ Chi cục TT&BVTV tỉnh (kể cả tuần Chi cục xác thực không có dịch bệnh).
* **`do_tin_cay_nhan = 'thap'`:** Gán cho các tuần tại ĐBSH mà chỉ có bản tin quốc gia VFA không nhắc tên tỉnh (không có thông báo cấp tỉnh đối chứng), giúp tách riêng `601` dòng tin cậy cao cho tập huấn luyện chính và giữ `330` dòng tin cậy thấp cho thử nghiệm phụ đối chứng ở giai đoạn huấn luyện mô hình.

---

## 5. Xác thực Dữ liệu Mở Quốc tế Đối chiếu (`06_du_lieu_quoc_te_doi_chieu`)

Thông qua Zenodo REST API, dự án lưu trữ độc lập 3 bản ghi quốc tế đã xác thực (`21972083` — 366 tuần giám sát dịch hại lúa & khí tượng NASA POWER tại Midsayap, Philippines; `10399258`; `7000146`) để đối chiếu phương pháp luận chuỗi thời gian mà không trộn lẫn với dữ liệu thực địa Việt Nam.
