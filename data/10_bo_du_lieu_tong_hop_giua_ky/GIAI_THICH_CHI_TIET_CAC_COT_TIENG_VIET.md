# GIẢI THÍCH CHI TIẾT TÊN TIẾNG VIỆT CÓ DẤU & TÁC DỤNG CỦA TỪNG CỘT DỮ LIỆU

Tài liệu này giải thích đầy đủ **100% các cột** (80 cột của **Bảng 1** và 31 cột của **Bảng 2**) trong thư mục `data/10_bo_du_lieu_tong_hop_giua_ky/` bằng tiếng Việt có dấu, kèm **tác dụng thực tế** khi đưa vào phân tích khám phá (EDA), làm sạch dữ liệu và huấn luyện mô hình Học máy.

---

## PHẦN 1: BẢNG 1 — `bang_1_tong_hop_khi_tuong_nong_hoc_dich_hai_tho.csv` (80 cột)

### 1.1. Nhóm Định danh & Thời gian (Cột 1 – 7)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 1 | `ma_dong_tong_hop` | Mã dòng tổng hợp | Khóa định danh duy nhất của từng dòng (`TH_0001` đến `TH_1046`), dùng để truy vết khi làm sạch. *(Không đưa vào huấn luyện)*. |
| 2 | `loai_nguon_ban_ghi` | Loại nguồn bản ghi | Phân biệt dòng từ bản tin định kỳ VFA hay từ bài báo/Cục BVTV, giúp lọc hoặc xử lý trùng lặp theo độ tin cậy. |
| 3 | `ma_tham_chieu_goc` | Mã tham chiếu gốc | ID bài viết gốc trên cổng VFA (trống với dòng báo chí), dùng để đối chiếu lại văn bản gốc. |
| 4 | `nam` | Năm | Năm ghi nhận báo cáo (2021–2026), dùng để chia tập `Train / Validation / Test` theo thứ tự thời gian (Temporal Split). |
| 5 | `tuan_trong_nam` | Tuần trong năm | Số thứ tự tuần theo chuẩn ISO (`1–52`), phản ánh tính chu kỳ mùa vụ trong năm. |
| 6 | `ngay_bat_dau_tuan` | Ngày bắt đầu tuần | Ngày đầu tuần báo cáo (`YYYY-MM-DD`), là mốc $t_0$ để kéo cửa sổ thời tiết 14 ngày trước đó. |
| 7 | `ngay_ket_thuc_tuan` | Ngày kết thúc tuần | Ngày cuối tuần báo cáo (`YYYY-MM-DD`). |

### 1.2. Nhóm Vị trí Địa lý & Hành chính (Cột 8 – 16)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 8 | `ma_tinh` | Mã tỉnh | Mã định danh 6 tỉnh (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`), dùng làm khóa nối bảng và mã hóa đặc trưng vùng. |
| 9 | `ten_tinh` | Tên tỉnh | Tên tiếng Việt có dấu của tỉnh, dùng để hiển thị trên biểu đồ EDA và giao diện người dùng. |
| 10 | `ma_vung` | Mã vùng sinh thái | Phân tách 2 vùng khí hậu đối lập (`DBSCL` vs `DBSH`), là đặc trưng phân loại cực mạnh cho mô hình. |
| 11 | `huyen_trong_lua_dai_dien` | Huyện trồng lúa đại diện | Cụm huyện trọng điểm lúa dùng để đặt tâm tọa độ lấy thời tiết (tránh sai số đô thị/mép biển). |
| 12 | `vi_do` | Vĩ độ | Tọa độ vĩ độ của vùng lúa, giúp mô hình học được sự khác biệt vĩ tuyến Bắc – Nam. |
| 13 | `kinh_do` | Kinh độ | Tọa độ kinh độ của vùng lúa. |
| 14 | `tinh_hanh_chinh_sau_2025` | Tỉnh hành chính sau năm 2025 | Tên tỉnh mới sau sáp nhập địa giới năm 2025, dùng để tra cứu đối chiếu văn bản hành chính mới. |
| 15 | `so_vu_lua_moi_nam` | Số vụ lúa mỗi năm | Số vụ canh tác/năm (`3` ở ĐBSCL, `2` ở ĐBSH), phản ánh áp lực lưu tồn nguồn bệnh liên tục trên đồng ruộng. |
| 16 | `tu_khoa_dia_diem_bao_chi` | Từ khóa địa điểm báo chí | Tên tỉnh/huyện khớp được trong bài báo (chỉ có ở 38 dòng báo chí), dùng để kiểm chứng độ chính xác gán địa bàn. |

### 1.3. Nhóm Lịch Mùa vụ & Giai đoạn Sinh trưởng (Cột 17 – 22)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 17 | `thang_uoc_tinh` | Tháng ước tính | Tháng dương lịch tương ứng với `tuan_trong_nam` (`1–12`). |
| 18 | `mua_vu_chinh` | Mùa vụ chính | Tên vụ lúa chính tại vùng (`Dong_Xuan`, `He_Thu`, `Thu_Dong`, `Chiem_Xuan`, `Vu_Mua`, `Nghi_dong`). Dùng để lọc bỏ tuần `Nghi_dong`. |
| 19 | `mua_vu_goi_dau` | Mùa vụ gối đầu | Tên vụ kế tiếp đang xuống giống song song ở ĐBSCL (trống ở các tuần không gối vụ). |
| 20 | `la_giai_doan_chuyen_vu` | Là giai đoạn chuyển vụ | Cờ nhị phân (`1` = đang giao mùa/gối vụ, `0` = bình thường), báo hiệu thời điểm dễ lây chéo mầm bệnh từ lúa già sang lúa mạ. |
| 21 | `giai_doan_mua_vu_tham_chieu` | Giai đoạn mùa vụ tham chiếu | Giai đoạn sinh trưởng chuẩn theo lịch nông học, dùng để điền khuyết cho cột `giai_doan_lua_ghi_nhan_tho`. |
| 22 | `giai_doan_lua_ghi_nhan_tho` | Giai đoạn lúa ghi nhận thô | Giai đoạn lúa thực tế trích từ bản tin tuần (có 74 ô trống cần điền khuyết bằng code). |

### 1.4. Nhóm Khí tượng Open-Meteo — Cửa sổ 14 ngày TRƯỚC tuần báo cáo (Cột 23 – 37)
*(Đây là nhóm biến đầu vào **quan trọng nhất** cho bài toán dự báo sớm vì không bị rò rỉ dữ liệu tương lai).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 23 | `om_14ngay_nhiet_do_tb_c` | Nhiệt độ trung bình 14 ngày trước (°C) | Xác định ngưỡng nhiệt phù hợp cho từng loại nấm/vi khuẩn (Đạo ôn ưa 20–28°C, Khô vằn ưa 28–34°C). |
| 24 | `om_14ngay_nhiet_do_cao_nhat_tb_c` | Nhiệt độ cao nhất trung bình 14 ngày trước (°C) | Phản ánh mức độ nắng nóng ban ngày (nắng gắt kéo dài ức chế nấm đạo ôn nhưng kích thích khô vằn). |
| 25 | `om_14ngay_nhiet_do_thap_nhat_tb_c` | Nhiệt độ thấp nhất trung bình 14 ngày trước (°C) | Phản ánh độ se lạnh ban đêm (đêm lạnh <23°C kích thích mạnh đạo ôn lá và cổ bông). |
| 26 | `om_14ngay_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm trung bình 14 ngày trước (°C) | Chênh lệch nhiệt ngày – đêm (>8°C làm cây lúa sốc nhiệt, giảm sức đề kháng vách tế bào). |
| 27 | `om_14ngay_do_am_tb_phan_tram` | Độ ẩm không khí trung bình 14 ngày trước (%) | Điều kiện nền để bào tử nấm và vi khuẩn tồn tại trên ruộng lúa. |
| 28 | `om_14ngay_diem_suong_tb_c` | Nhiệt độ điểm sương trung bình 14 ngày trước (°C) | Phản ánh mức độ bão hòa hơi nước và khả năng đọng sương trên lá vào sáng sớm. |
| 29 | `om_14ngay_tong_gio_am_cao_24h` | Tổng số giờ ẩm cao ($\ge 90\%$) trong 14 ngày trước | Tổng thời gian không khí ẩm ướt trong suốt 14 ngày (tính từ chuỗi từng giờ). |
| 30 | `om_14ngay_tong_gio_uot_la_ban_dem` | Tổng số giờ ướt lá ban đêm (20h–08h) 14 ngày trước | **Đặc trưng sinh học chủ lực:** Đo thời gian lá ướt ban đêm để bào tử nấm nảy mầm xâm nhiễm. |
| 31 | `om_14ngay_tong_luong_mua_mm` | Tổng lượng mưa 14 ngày trước (mm) | Mưa lớn/mưa dầm rửa trôi phấn, làm rách lá và phát tán vi khuẩn bạc lá, nấm lem lép hạt. |
| 32 | `om_14ngay_so_ngay_co_mua` | Số ngày có mưa ($\ge 1$ mm) trong 14 ngày trước | Phân biệt mưa dầm nhiều ngày (gây lem lép hạt/đạo ôn) với 1 trận mưa rào lớn. |
| 33 | `om_14ngay_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh 14 ngày trước (km/h) | Gió mạnh/giông bão làm lá lúa va đập xước rách, mở đường cho vi khuẩn **Bạc lá** xâm nhập. |
| 34 | `om_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời trung bình 14 ngày trước ($MJ/m^2$) | Đo cường độ ánh sáng; bức xạ thấp (trời âm u) làm tăng mạnh nguy cơ **Đạo ôn**. |
| 35 | `om_14ngay_tong_gio_nang` | Tổng số giờ nắng 14 ngày trước (giờ) | Ít giờ nắng kéo dài trong vụ Chiêm Xuân là tín hiệu cảnh báo đỏ bệnh Đạo ôn. |
| 36 | `om_14ngay_nhiet_do_dat_tb_c` | Nhiệt độ đất tầng mặt 0–7cm trung bình 14 ngày trước (°C) | Phản ánh nhiệt độ vùng gốc rễ lúa, liên quan tới bệnh Khô vằn và nghẹt rễ. |
| 37 | `om_14ngay_do_am_dat_tb_m3m3` | Độ ẩm đất tầng mặt 0–7cm trung bình 14 ngày trước ($m^3/m^3$) | Phản ánh độ ẩm nền của ruộng lúa (đất khô hạn làm lúa giảm hấp thu Silic, dễ nhiễm đạo ôn). |

### 1.5. Nhóm Khí tượng Open-Meteo — Trong Tuần báo cáo hiện tại (Cột 38 – 45)
*(Dùng để đánh giá điều kiện thời tiết **ngay trong tuần phát bệnh** hoặc đối chiếu đa cộng tuyến với cửa sổ 14 ngày).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 38 | `om_tuan_nhiet_do_tb_c` | Nhiệt độ trung bình trong tuần (°C) | Nhiệt độ không khí trung bình của tuần báo cáo. |
| 39 | `om_tuan_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm trung bình trong tuần (°C) | Chênh lệch nhiệt ngày – đêm trong tuần báo cáo. |
| 40 | `om_tuan_do_am_tb_phan_tram` | Độ ẩm trung bình trong tuần (%) | Độ ẩm không khí trung bình trong tuần báo cáo. |
| 41 | `om_tuan_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm trong tuần (giờ) | Số giờ ẩm $\ge 90\%$ ban đêm trong tuần báo cáo. |
| 42 | `om_tuan_tong_luong_mua_mm` | Tổng lượng mưa trong tuần (mm) | Lượng mưa tích lũy trong tuần báo cáo. |
| 43 | `om_tuan_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh trong tuần (km/h) | Cơn gió mạnh nhất ghi nhận trong tuần báo cáo. |
| 44 | `om_tuan_tong_so_gio_nang` | Tổng số giờ nắng trong tuần (giờ) | Tổng thời gian nắng trong tuần báo cáo. |
| 45 | `om_tuan_do_am_dat_tb_m3m3` | Độ ẩm đất trung bình trong tuần ($m^3/m^3$) | Độ ẩm đất tầng mặt trong tuần báo cáo. |

### 1.6. Nhóm Khí tượng Vệ tinh NASA POWER — Nguồn đối chứng độc lập (Cột 46 – 54)
*(Giữ nguyên để nhóm code kiểm tra tương quan giữa 2 nguồn vệ tinh, quy đổi đơn vị gió `m/s` $\leftrightarrow$ `km/h` và lọc đa cộng tuyến).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 46 | `nasa_14ngay_nhiet_do_tb_c` | Nhiệt độ TB 14 ngày trước (vệ tinh NASA, °C) | Đối chứng độc lập với `om_14ngay_nhiet_do_tb_c`. |
| 47 | `nasa_14ngay_do_am_tb_phan_tram` | Độ ẩm TB 14 ngày trước (vệ tinh NASA, %) | Đối chứng độc lập với độ ẩm Open-Meteo. |
| 48 | `nasa_14ngay_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh 14 ngày trước (NASA, mm) | Lượng mưa vệ tinh đã hiệu chỉnh sai số. |
| 49 | `nasa_14ngay_toc_do_gio_dinh_ms` | Tốc độ gió đỉnh 14 ngày trước (NASA, **m/s**) | Lưu ý đơn vị là `m/s` (cần nhân `3.6` nếu quy đổi sang `km/h` của Open-Meteo). |
| 50 | `nasa_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời TB 14 ngày trước (NASA, $MJ/m^2$) | Bức xạ đo từ vệ tinh CERES của NASA. |
| 51 | `nasa_14ngay_do_am_tang_dat_mat_tb` | Độ ẩm tầng đất mặt TB 14 ngày trước (NASA, tỷ lệ) | Chỉ số độ ẩm đất mặt vệ tinh NASA (`0–1`). |
| 52 | `nasa_tuan_nhiet_do_tb_c` | Nhiệt độ TB trong tuần (vệ tinh NASA, °C) | Nhiệt độ tuần hiện tại theo nguồn NASA. |
| 53 | `nasa_tuan_do_am_tb_phan_tram` | Độ ẩm TB trong tuần (vệ tinh NASA, %) | Độ ẩm tuần hiện tại theo nguồn NASA. |
| 54 | `nasa_tuan_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh trong tuần (NASA, mm) | Lượng mưa tuần hiện tại theo nguồn NASA. |

### 1.7. Nhóm Dữ liệu Cùng kỳ Năm trước — YoY Lag (Cột 55 – 63)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 55 | `nhiet_do_cung_ky_nam_truoc_c` | Nhiệt độ cùng kỳ năm trước (°C) | Nhiệt độ trung bình cửa sổ 3 tuần `[W-1, W, W+1]` của năm ngoái. |
| 56 | `chenh_lech_nhiet_do_cung_ky_c` | Chênh lệch nhiệt độ so với cùng kỳ năm trước (°C) | Phát hiện năm nay nóng hơn hay lạnh hơn năm ngoái tại cùng thời điểm. |
| 57 | `do_am_cung_ky_nam_truoc_phan_tram` | Độ ẩm cùng kỳ năm trước (%) | Độ ẩm trung bình cùng kỳ năm ngoái. |
| 58 | `chenh_lech_do_am_cung_ky_phan_tram` | Chênh lệch độ ẩm so với cùng kỳ năm trước (%) | Phát hiện năm nay ẩm nồm hơn hay khô hanh hơn năm ngoái. |
| 59 | `luong_mua_cung_ky_nam_truoc_mm` | Lượng mưa cùng kỳ năm trước (mm) | Lượng mưa trung bình tuần cùng kỳ năm ngoái. |
| 60 | `chenh_lech_luong_mua_cung_ky_mm` | Chênh lệch lượng mưa so với cùng kỳ năm trước (mm) | Phát hiện dị thường mưa lớn/hạn hán bất thường so với năm ngoái. |
| 61 | `gio_uot_la_dem_cung_ky_nam_truoc` | Số giờ ướt lá ban đêm cùng kỳ năm trước (giờ) | Nền ướt lá của năm ngoái để so sánh áp lực nấm bệnh. |
| 62 | `do_am_dat_cung_ky_nam_truoc` | Độ ẩm đất cùng kỳ năm trước ($m^3/m^3$) | Nền độ ẩm đất của năm ngoái. |
| 63 | `nhan_benh_cung_ky_nam_truoc_tho` | Nhãn bệnh cùng kỳ năm trước (thô) | Loại bệnh đã từng xuất hiện ở tỉnh này vào đúng tuần này năm ngoái (phản ánh nguồn mầm bệnh lưu tồn). |

### 1.8. Nhóm Đặc trưng Giống lúa Chủ lực Vùng (Cột 64 – 71)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 64 | `so_giong_lua_chu_luc_vung` | Số giống lúa chủ lực của vùng | Số lượng giống phổ biến thống kê được tại vùng sinh thái (`DBSCL` hoặc `DBSH`). |
| 65 | `nhom_giong_dai_dien_vung` | Nhóm giống đại diện của vùng | Tên 5 giống lúa chiếm diện tích lớn nhất tại vùng đó. |
| 66 | `cap_nhiem_dao_on_tb_giong_vung` | Cấp nhiễm Đạo ôn trung bình của giống vùng (1–9) | Mức độ nhạy cảm nền (thang IRRI) của bộ giống vùng đối với bệnh Đạo ôn. |
| 67 | `cap_nhiem_dao_on_max_giong_vung` | Cấp nhiễm Đạo ôn cao nhất của giống vùng (1–9) | Mức nhiễm nặng nhất nếu vùng còn trồng giống mẫn cảm (ví dụ BC15, IR50404). |
| 68 | `cap_nhiem_bac_la_tb_giong_vung` | Cấp nhiễm Bạc lá trung bình của giống vùng (1–9) | Mức độ nhạy cảm nền của bộ giống vùng đối với bệnh Bạc lá. |
| 69 | `cap_nhiem_bac_la_max_giong_vung` | Cấp nhiễm Bạc lá cao nhất của giống vùng (1–9) | Mức nhiễm nặng nhất (ví dụ Bắc Thơm 7 nguyên bản cấp 9). |
| 70 | `cap_nhiem_kho_van_tb_giong_vung` | Cấp nhiễm Khô vằn trung bình của giống vùng (1–9) | Mức độ nhạy cảm nền của bộ giống vùng đối với bệnh Khô vằn. |
| 71 | `cap_nhiem_lem_lep_tb_giong_vung` | Cấp nhiễm Lem lép hạt trung bình của giống vùng (1–9) | Mức độ nhạy cảm nền của bộ giống vùng đối với bệnh Lem lép hạt. |

### 1.9. Nhóm Nhãn Mục tiêu & Siêu dữ liệu Hậu nghiệm (Cột 72 – 80)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 72 | `co_bung_phat_benh_tho` | Có bùng phát bệnh (nhãn nhị phân thô) | **Nhãn mục tiêu nhị phân (`y_binary`):** `1` = có bệnh, `0` = an toàn. *(Phải loại khỏi `X` khi dự báo đa lớp để tránh rò rỉ nhãn)*. |
| 73 | `nhan_benh_chinh_tho` | Nhãn bệnh chính (thô) | **Nhãn mục tiêu đa lớp (`y_multiclass`):** Tên loại bệnh chính xuất hiện (`Bac_la`, `Dao_on_la`, `Dao_on_co_bong`, `Lem_lep_hat`, `Kho_van`, `Vang_lun`, `Khong_benh`). |
| 74 | `tat_ca_benh_ghi_nhan_tho` | Tất cả các bệnh cùng ghi nhận (thô) | Danh sách các bệnh đồng nhiễm trong tuần (ngăn cách `;`). *(Loại khỏi `X` khi huấn luyện)*. |
| 75 | `du_bao_benh_tuan_toi_vung_tho` | Dự báo bệnh tuần tới theo vùng (thô) | Xu thế cảnh báo tuần kế tiếp trích từ Mục III bản tin VFA (dùng tham khảo hoặc làm nhãn phụ). |
| 76 | `sau_hai_di_kem_tho` | Sâu hại đi kèm (thô) | Sâu hại xuất hiện đồng thời (`Ray_nau`, `Sau_cuon_la`...) — rầy nâu là môi giới truyền bệnh Vàng lùn. |
| 77 | `dien_tich_nhiem_ghi_nhan_ha_tho` | Diện tích nhiễm ghi nhận (ha, thô) | Số `ha` nhiễm bệnh ghi nhận trên cả nước/bài báo. *(Loại khỏi `X` để tránh rò rỉ dữ liệu)*. |
| 78 | `ten_mien_nguon` | Tên miền nguồn tin | Trang web gốc phát hành bản tin (`vietfood.org.vn`, `nongnghiepmoitruong.vn`, `ppd.gov.vn`). |
| 79 | `tieu_de_hoac_trich_doan_nguon` | Tiêu đề hoặc trích đoạn nguồn | Đoạn văn bản bằng chứng chứng minh có bệnh tại tỉnh. *(Loại khỏi `X`)*. |
| 80 | `duong_dan_nguon` | Đường dẫn URL nguồn | Link bài viết gốc để kiểm chứng thủ công khi cần. *(Loại khỏi `X`)*. |

---

## PHẦN 2: BẢNG 2 — `bang_2_tong_hop_metadata_va_thong_so_anh_tang_2_tho.csv` (31 cột)

### 2.1. Nhóm Định danh, Nhãn & Liên kết 2 Tầng (Cột 1 – 10)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 1 | `ma_anh` | Mã ảnh | Mã định danh duy nhất của từng bức ảnh (`bac_la_0001` ... `la_khoe_0080`). |
| 2 | `duong_dan_anh_tuong_doi` | Đường dẫn ảnh tương đối | Đường dẫn tới tệp `.jpg` gốc để DataLoader nạp ảnh vào mô hình CNN/EfficientNet. |
| 3 | `thu_muc_lop_anh_tho` | Thư mục lớp ảnh thô | Tên thư mục chứa ảnh (`dao_on`, `bac_la`, `kho_van`, `dom_nau`, `vang_lun_virus`, `thieu_dinh_duong_npk`, `la_khoe`). |
| 4 | `nhan_goc_dataset_tho` | Nhãn gốc của bộ dữ liệu | Nhãn nguyên bản từ kho dữ liệu Việt Nam trên HuggingFace. |
| 5 | `ma_lop_he_thong_chung` | Mã lớp hệ thống chung | **Nhãn mục tiêu chuẩn (`y_vision`)** của Tầng 2 (7 lớp cân bằng, 80 ảnh/lớp). |
| 6 | `ma_nhan_tang_1_lien_ket` | Mã nhãn Tầng 1 liên kết | Khóa nối logic với cột `nhan_benh_chinh_tho` ở Bảng 1 để thực hiện hợp nhất xác suất Bayes 2 tầng. |
| 7 | `ten_benh_tieng_viet` | Tên bệnh tiếng Việt | Tên hiển thị đầy đủ tiếng Việt có dấu của lớp bệnh/tình trạng dinh dưỡng. |
| 8 | `lop_anh_de_nham_lan` | Các lớp ảnh dễ nhầm lẫn | Liệt kê các bệnh có hình thái giống nhau để tập trung đánh giá trên Confusion Matrix và dùng Tầng 1 khử nhiễu. |
| 9 | `tap_chia_goi_y_ban_dau` | Tập chia gợi ý ban đầu | Đánh dấu sẵn tỷ lệ chia `huan_luyen` (70%), `kiem_dinh` (15%), `kiem_thu` (15%). |
| 10 | `nguon_goc_anh` | Nguồn gốc ảnh | Truy vết vị trí dòng gốc trên kho dữ liệu mở Apache-2.0. |

### 2.2. Nhóm Thông số Vật lý Tệp ảnh Gốc (Cột 11 – 16)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 11 | `che_do_mau_goc` | Chế độ màu gốc của ảnh | Phát hiện ảnh `RGBA` (4 kênh) lẫn trong `RGB` (3 kênh) để code xử lý `.convert("RGB")` trước khi đưa vào mạng CNN. |
| 12 | `chieu_rong_goc_px` | Chiều rộng ảnh gốc (pixel) | Thống kê phân bố kích thước ảnh trước khi `Resize(224, 224)`. |
| 13 | `chieu_cao_goc_px` | Chiều cao ảnh gốc (pixel) | Thống kê phân bố chiều cao ảnh gốc. |
| 14 | `tong_so_diem_anh_px` | Tổng số điểm ảnh (pixel) | Đánh giá độ phân giải thô của ảnh (có ảnh nhỏ 183 px và ảnh lớn >4.000 px). |
| 15 | `ty_le_khung_hinh_rong_cao` | Tỷ lệ khung hình (Rộng / Cao) | Kiểm tra mức độ méo hình nếu resize ép về hình vuông `1:1`. |
| 16 | `dung_luong_tep_byte` | Dung lượng tệp ảnh (byte) | Kiểm tra ảnh bị nén quá mức hoặc file lỗi dung lượng quá nhỏ. |

### 2.3. Nhóm Đặc trưng Màu sắc & Kết cấu Thô trích xuất từ Ảnh (Cột 17 – 31)
*(Có thể dùng trực tiếp để vẽ EDA phân biệt màu vết bệnh hoặc huấn luyện mô hình ML cổ điển như Random Forest / SVM làm Baseline so sánh với CNN).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 17 | `kenh_do_r_tb_0_255` | Giá trị trung bình kênh Đỏ R (0–255) | Đo sắc đỏ trung bình của toàn ảnh (tăng cao khi lá bị vàng/cháy nâu). |
| 18 | `kenh_xanh_la_g_tb_0_255` | Giá trị trung bình kênh Xanh lá G (0–255) | Đo sắc xanh diệp lục trung bình của lá lúa. |
| 19 | `kenh_xanh_duong_b_tb_0_255` | Giá trị trung bình kênh Xanh dương B (0–255) | Hỗ trợ phân tách nền bầu trời/nước ruộng. |
| 20 | `kenh_do_r_do_lech_chuan` | Độ lệch chuẩn kênh Đỏ R | Đo độ biến thiên màu đỏ (ảnh có vết bệnh đốm xen kẽ lá xanh có độ lệch chuẩn cao). |
| 21 | `kenh_xanh_la_g_do_lech_chuan` | Độ lệch chuẩn kênh Xanh lá G | Đo độ đồng đều của màu xanh lá. |
| 22 | `kenh_xanh_duong_b_do_lech_chuan` | Độ lệch chuẩn kênh Xanh dương B | Đo độ phân tán kênh xanh dương. |
| 23 | `sac_do_h_tb_0_255` | Sắc độ màu trung bình H (Hue, 0–255) | Phân biệt tông màu vàng cam (Tungro/Thiếu đạm) với tông xanh (Lá khỏe) ít bị ảnh hưởng bởi ánh sáng. |
| 24 | `do_bao_hoa_s_tb_0_255` | Độ bão hòa màu trung bình S (Saturation, 0–255) | Đo độ đậm nhạt của màu lá và vết bệnh. |
| 25 | `cuong_do_sang_v_tb_0_255` | Cường độ sáng trung bình V (Value, 0–255) | Đánh giá điều kiện ánh sáng lúc chụp ảnh ngoài đồng (nắng gắt hay râm mát). |
| 26 | `do_sang_xam_tb_0_255` | Độ sáng ảnh xám trung bình (0–255) | Chỉ số độ sáng tổng thể của bức ảnh. |
| 27 | `do_tuong_phan_xam_rms` | Độ tương phản ảnh xám (RMS) | Đo độ sắc nét và tương phản giữa vết bệnh với nền lá. |
| 28 | `ty_le_diem_anh_xanh_la_tho` | Tỷ lệ điểm ảnh màu xanh lá (thô) | Ước lượng phần trăm diện tích mô lá còn xanh khỏe trên ảnh. |
| 29 | `ty_le_diem_anh_vang_nau_nghi_benh_tho` | Tỷ lệ điểm ảnh màu vàng/nâu nghi bệnh (thô) | Ước lượng phần trăm diện tích vết cháy, đốm nâu hoặc lá vàng trên ảnh. |
| 30 | `so_diem_anh_choi_sang_tren_250` | Số điểm ảnh bị chói sáng ($\ge 250$) | Phát hiện ảnh bị lóa nắng mặt trời cần xử lý cân bằng sáng/CLAHE. |
| 31 | `so_diem_anh_toi_den_duoi_15` | Số điểm ảnh tối đen ($\le 15$) | Phát hiện ảnh bị bóng râm che khuất hoặc nền tối nhiều. |
