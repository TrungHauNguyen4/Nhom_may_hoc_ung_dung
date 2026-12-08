# GIẢI THÍCH CHI TIẾT TÊN TIẾNG VIỆT CÓ DẤU & TÁC DỤNG CỦA 86 CỘT DỮ LIỆU

Tài liệu này giải thích đầy đủ **100% các cột (86 cột)** của tệp `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` trong thư mục `data/08_bo_du_lieu_tong_hop_giua_ky/` bằng tiếng Việt có dấu, kèm **tác dụng thực tế** trong phân tích khám phá (EDA), làm sạch dữ liệu và huấn luyện mô hình Học máy Dự báo sớm bệnh hại lúa.

---

## 1. Nhóm Định danh & Thời gian (Cột 1 – 7)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 1 | `ma_dong_tong_hop` | Mã dòng tổng hợp | Khóa định danh duy nhất của từng dòng (`TH_0001` đến `TH_1046`), dùng để truy vết khi làm sạch. *(Không đưa vào biến đầu vào `X`)*. |
| 2 | `loai_nguon_ban_ghi` | Loại nguồn bản ghi | Phân biệt dòng từ bản tin định kỳ tuần VFA hay từ sự kiện báo chí/Cục BVTV, hỗ trợ xử lý trùng lặp theo mức độ ưu tiên. |
| 3 | `ma_tham_chieu_goc` | Mã tham chiếu gốc | ID bản tin gốc trên hệ thống VFA (trống với dòng báo chí), dùng để đối chiếu văn bản gốc. |
| 4 | `nam` | Năm | Năm ghi nhận báo cáo, dùng để lọc bỏ các dòng năm cũ rời rạc (`< 2021`) và chia tập `Train / Val / Test` theo thứ tự thời gian. |
| 5 | `tuan_trong_nam` | Tuần trong năm | Số thứ tự tuần theo chuẩn ISO (`1–52`), đại diện cho chu kỳ thời vụ trong năm. |
| 6 | `ngay_bat_dau_tuan` | Ngày bắt đầu tuần | Ngày đầu tuần báo cáo (`YYYY-MM-DD`), là mốc $t_0$ để tính lùi cửa sổ thời tiết 7 ngày và 14 ngày trước đó. |
| 7 | `ngay_ket_thuc_tuan` | Ngày kết thúc tuần | Ngày cuối tuần báo cáo (`YYYY-MM-DD`). |

---

## 2. Nhóm Vị trí Địa lý & Hành chính (Cột 8 – 16)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 8 | `ma_tinh` | Mã tỉnh | Mã định danh 6 tỉnh (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`), dùng làm khóa nối và đặc trưng phân loại địa phương. |
| 9 | `ten_tinh` | Tên tỉnh | Tên hiển thị tiếng Việt có dấu của tỉnh, phục vụ trực quan hóa biểu đồ EDA và giao diện dự báo. |
| 10 | `ma_vung` | Mã vùng sinh thái | Phân tách 2 vùng khí hậu đối lập (`DBSCL` vs `DBSH`), là biến phân vùng sinh thái cốt lõi của mô hình. |
| 11 | `huyen_trong_lua_dai_dien` | Huyện trồng lúa đại diện | Cụm huyện chuyên canh lúa dùng đặt tâm tọa độ kéo thời tiết (tránh sai số đô thị/mép biển). |
| 12 | `vi_do` | Vĩ độ | Vĩ độ địa lý của vùng lúa, phản ánh sự phân hóa bức xạ và nền nhiệt Bắc – Nam. |
| 13 | `kinh_do` | Kinh độ | Kinh độ địa lý của vùng lúa. |
| 14 | `tinh_hanh_chinh_sau_2025` | Tỉnh hành chính sau năm 2025 | Tên đơn vị hành chính cấp tỉnh mới sau đợt sáp nhập 2025, dùng tra cứu văn bản mới. |
| 15 | `so_vu_lua_moi_nam` | Số vụ lúa mỗi năm | Số vụ canh tác/năm (`3` vụ ở ĐBSCL, `2` vụ ở ĐBSH), phản ánh mức độ lưu tồn mầm bệnh liên tục trên đồng ruộng. |
| 16 | `tu_khoa_dia_diem_bao_chi` | Từ khóa địa điểm báo chí | Từ khóa tỉnh/huyện khớp được trong bài báo (chỉ có ở 38 dòng sự kiện báo chí). |

---

## 3. Nhóm Lịch Mùa vụ & Giai đoạn Sinh trưởng (Cột 17 – 22)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 17 | `thang_uoc_tinh` | Tháng ước tính | Tháng dương lịch tương ứng với tuần báo cáo (`1–12`). |
| 18 | `mua_vu_chinh` | Mùa vụ chính | Tên vụ lúa chính (`Dong_Xuan`, `He_Thu`, `Thu_Dong`, `Chiem_Xuan`, `Vu_Mua`, `Nghi_dong`). Dùng làm đặc trưng mùa vụ và để lọc bỏ tuần `Nghi_dong`. |
| 19 | `mua_vu_goi_dau` | Mùa vụ gối đầu | Tên vụ kế tiếp đang gieo sạ gối đầu tại ĐBSCL (trống nếu không phải tuần giao vụ). |
| 20 | `la_giai_doan_chuyen_vu` | Là giai đoạn chuyển vụ | Cờ nhị phân (`1` = tuần gối vụ, `0` = bình thường), phản ánh nguy cơ lây nhiễm chéo giữa trà lúa chín và trà lúa mạ. |
| 21 | `giai_doan_mua_vu_tham_chieu` | Giai đoạn mùa vụ tham chiếu | Giai đoạn sinh trưởng điển hình theo lịch thời vụ chuẩn, dùng điền khuyết cho cột thực tế bên dưới. |
| 22 | `giai_doan_lua_ghi_nhan_tho` | Giai đoạn lúa ghi nhận (thô) | Giai đoạn sinh trưởng thực tế trích từ bản tin BVTV (*Mạ, Đẻ nhánh, Làm đòng, Trỗ, Chín*) — quyết định bộ phận lúa nhạy cảm với từng bệnh. |

---

## 4. Nhóm Khí tượng Open-Meteo — Cửa sổ Ngắn hạn 7 ngày TRƯỚC tuần báo cáo (Cột 23 – 28)
*(Đo các biến động thời tiết cấp tính ngay sát thời điểm bùng phát dịch, đặc biệt hiệu quả để bắt bệnh Bạc lá sau giông bão và Đạo ôn cổ bông khi lúa vừa trỗ).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 23 | `om_7ngay_nhiet_do_tb_c` | Nhiệt độ trung bình 7 ngày trước (°C) | Nền nhiệt ngắn hạn ngay trước tuần dự báo. |
| 24 | `om_7ngay_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB 7 ngày trước (°C) | Cú sốc chênh lệch nhiệt ngày – đêm trong tuần sát trước khi phát bệnh. |
| 25 | `om_7ngay_do_am_tb_phan_tram` | Độ ẩm không khí TB 7 ngày trước (%) | Độ ẩm ngắn hạn quyết định tốc độ lây lan ổ dịch. |
| 26 | `om_7ngay_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm (20h–08h) 7 ngày trước | Số giờ ẩm độ $\ge 90\%$ ban đêm trong 7 ngày gần nhất. |
| 27 | `om_7ngay_tong_luong_mua_mm` | Tổng lượng mưa 7 ngày trước (mm) | Mưa lớn dồn dập trong 7 ngày sát kỳ trỗ dễ gây Lem lép hạt và Bạc lá. |
| 28 | `om_7ngay_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh 7 ngày trước (km/h) | Cơn gió/giông mạnh nhất trong 7 ngày qua gây xước lá mở đường cho vi khuẩn Bạc lá. |

---

## 5. Nhóm Khí tượng Open-Meteo — Cửa sổ Ủ bệnh 14 ngày TRƯỚC tuần báo cáo (Cột 29 – 43)
*(Nhóm đặc trưng dự báo sớm chủ lực phản ánh trọn chu kỳ ủ bệnh 10–14 ngày của nấm và vi khuẩn trên đồng ruộng).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 29 | `om_14ngay_nhiet_do_tb_c` | Nhiệt độ trung bình 14 ngày trước (°C) | Phân tách ngưỡng nhiệt tối ưu của từng bệnh (Đạo ôn 20–28°C vs. Khô vằn/Bạc lá 27–33°C). |
| 30 | `om_14ngay_nhiet_do_cao_nhat_tb_c` | Nhiệt độ cao nhất TB 14 ngày trước (°C) | Đo mức độ nắng nóng ban ngày trong chu kỳ ủ bệnh. |
| 31 | `om_14ngay_nhiet_do_thap_nhat_tb_c` | Nhiệt độ thấp nhất TB 14 ngày trước (°C) | Đo mức độ lạnh về đêm và sáng sớm (yếu tố kích hoạt mạnh bệnh Đạo ôn). |
| 32 | `om_14ngay_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB 14 ngày trước (°C) | Biên độ nhiệt lớn (>8°C) kéo dài làm suy giảm sức đề kháng tự nhiên của lá lúa. |
| 33 | `om_14ngay_do_am_tb_phan_tram` | Độ ẩm không khí TB 14 ngày trước (%) | Điều kiện ẩm độ tích lũy cho quá trình nhân mật độ bào tử. |
| 34 | `om_14ngay_diem_suong_tb_c` | Nhiệt độ điểm sương TB 14 ngày trước (°C) | Chỉ báo hiện tượng sương mù đọng giọt trên phiến lá vào sáng sớm. |
| 35 | `om_14ngay_tong_gio_am_cao_24h` | Tổng số giờ ẩm cao ($\ge 90\%$) 14 ngày trước | Tổng thời gian ẩm ướt cả ngày lẫn đêm trong 2 tuần trước dịch. |
| 36 | `om_14ngay_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm (20h–08h) 14 ngày trước | **Đặc trưng sinh học đắt giá nhất:** Thời gian lá ướt liên tục ban đêm để nấm xâm nhiễm. |
| 37 | `om_14ngay_tong_luong_mua_mm` | Tổng lượng mưa 14 ngày trước (mm) | Tổng lượng giáng thủy tích lũy trong 14 ngày trước dịch. |
| 38 | `om_14ngay_so_ngay_co_mua` | Số ngày có mưa ($\ge 1$ mm) trong 14 ngày trước | Phân biệt kiểu thời tiết mưa dầm kéo dài nhiều ngày với mưa giông cục bộ. |
| 39 | `om_14ngay_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh 14 ngày trước (km/h) | Tốc độ gió cực đại ở độ cao 10m phát tán bào tử đi xa và gây tổn thương cơ học trên lá. |
| 40 | `om_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời TB 14 ngày trước ($MJ/m^2$) | Đo mức độ âm u thiếu sáng (bức xạ thấp thuận lợi cho nấm Đạo ôn phát triển). |
| 41 | `om_14ngay_tong_gio_nang` | Tổng số giờ nắng 14 ngày trước (giờ) | Tổng thời gian có nắng thực tế trong 2 tuần trước dịch. |
| 42 | `om_14ngay_nhiet_do_dat_tb_c` | Nhiệt độ đất tầng mặt 0–7cm TB 14 ngày trước (°C) | Nhiệt độ nền đất mặt ruộng ảnh hưởng tới hoạt động của bộ rễ và hạch nấm Khô vằn. |
| 43 | `om_14ngay_do_am_dat_tb_m3m3` | Độ ẩm đất tầng mặt 0–7cm TB 14 ngày trước ($m^3/m^3$) | Độ ẩm nền đất ruộng (ruộng thiếu nước làm cây giảm hấp thu Silic, tăng mẫn cảm Đạo ôn). |

---

## 6. Nhóm Khí tượng Open-Meteo — Trong Tuần báo cáo hiện tại (Cột 44 – 51)
*(Dùng để phân tích tương quan đồng thời trong EDA; nếu bài toán yêu cầu dự báo sớm hoàn toàn trước ngày đầu tuần thì bỏ nhóm này khỏi `X`).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 44 | `om_tuan_nhiet_do_tb_c` | Nhiệt độ trung bình trong tuần (°C) | Nhiệt độ không khí trung bình của chính tuần báo cáo. |
| 45 | `om_tuan_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB trong tuần (°C) | Chênh lệch nhiệt ngày – đêm trong tuần báo cáo. |
| 46 | `om_tuan_do_am_tb_phan_tram` | Độ ẩm trung bình trong tuần (%) | Độ ẩm không khí trung bình trong tuần báo cáo. |
| 47 | `om_tuan_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm trong tuần (giờ) | Số giờ ẩm cao ban đêm ngay trong tuần báo cáo. |
| 48 | `om_tuan_tong_luong_mua_mm` | Tổng lượng mưa trong tuần (mm) | Tổng lượng mưa rơi trong tuần báo cáo. |
| 49 | `om_tuan_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh trong tuần (km/h) | Tốc độ gió lớn nhất trong tuần báo cáo. |
| 50 | `om_tuan_tong_so_gio_nang` | Tổng số giờ nắng trong tuần (giờ) | Tổng số giờ nắng trong tuần báo cáo. |
| 51 | `om_tuan_do_am_dat_tb_m3m3` | Độ ẩm đất trung bình trong tuần ($m^3/m^3$) | Độ ẩm tầng đất mặt trung bình trong tuần báo cáo. |

---

## 7. Nhóm Khí tượng Vệ tinh NASA POWER — Nguồn đối chứng độc lập (Cột 52 – 60)
*(Giữ nguyên để nhóm thực hành đối chiếu chéo đa nguồn, đổi đơn vị `m/s` $\rightarrow$ `km/h` và lọc bỏ đa cộng tuyến bằng code).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 52 | `nasa_14ngay_nhiet_do_tb_c` | Nhiệt độ TB 14 ngày trước (vệ tinh NASA, °C) | Đối chứng độc lập với nhiệt độ Open-Meteo. |
| 53 | `nasa_14ngay_do_am_tb_phan_tram` | Độ ẩm TB 14 ngày trước (vệ tinh NASA, %) | Đối chứng độc lập với độ ẩm Open-Meteo. |
| 54 | `nasa_14ngay_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh 14 ngày trước (NASA, mm) | Lượng mưa vệ tinh NASA đã qua hiệu chỉnh trạm đo. |
| 55 | `nasa_14ngay_toc_do_gio_dinh_ms` | Tốc độ gió đỉnh 14 ngày trước (NASA, **m/s**) | Đo bằng `m/s` (cần nhân `3.6` khi code làm sạch để đồng nhất với `km/h` của Open-Meteo). |
| 56 | `nasa_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời TB 14 ngày trước (NASA, $MJ/m^2$) | Bức xạ sóng ngắn từ cảm biến vệ tinh CERES của NASA. |
| 57 | `nasa_14ngay_do_am_tang_dat_mat_tb` | Độ ẩm tầng đất mặt TB 14 ngày trước (NASA, tỷ lệ) | Tỷ lệ bão hòa nước tầng đất mặt (`0–1`) theo vệ tinh NASA. |
| 58 | `nasa_tuan_nhiet_do_tb_c` | Nhiệt độ TB trong tuần (vệ tinh NASA, °C) | Nhiệt độ tuần hiện tại theo nguồn NASA. |
| 59 | `nasa_tuan_do_am_tb_phan_tram` | Độ ẩm TB trong tuần (vệ tinh NASA, %) | Độ ẩm tuần hiện tại theo nguồn NASA. |
| 60 | `nasa_tuan_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh trong tuần (NASA, mm) | Tổng mưa tuần hiện tại theo nguồn NASA. |

---

## 8. Nhóm Dữ liệu Cùng kỳ Năm trước — YoY Lag (Cột 61 – 69)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 61 | `nhiet_do_cung_ky_nam_truoc_c` | Nhiệt độ cùng kỳ năm trước (°C) | Nhiệt độ trung bình cửa sổ 3 tuần `[W-1, W, W+1]` của năm trước tại tỉnh đó. |
| 62 | `chenh_lech_nhiet_do_cung_ky_c` | Chênh lệch nhiệt độ so với cùng kỳ năm trước (°C) | Đo mức độ nóng/lạnh bất thường của năm nay so với cùng kỳ năm ngoái. |
| 63 | `do_am_cung_ky_nam_truoc_phan_tram` | Độ ẩm cùng kỳ năm trước (%) | Độ ẩm trung bình cùng kỳ năm ngoái. |
| 64 | `chenh_lech_do_am_cung_ky_phan_tram` | Chênh lệch độ ẩm so với cùng kỳ năm trước (%) | Đo mức độ nồm ẩm/khô hạn dị thường so với cùng kỳ năm ngoái. |
| 65 | `luong_mua_cung_ky_nam_truoc_mm` | Lượng mưa cùng kỳ năm trước (mm) | Lượng mưa trung bình tuần cùng kỳ năm ngoái. |
| 66 | `chenh_lech_luong_mua_cung_ky_mm` | Chênh lệch lượng mưa so với cùng kỳ năm trước (mm) | Phát hiện lượng mưa tăng/giảm đột biến so với quy luật hàng năm. |
| 67 | `gio_uot_la_dem_cung_ky_nam_truoc` | Số giờ ướt lá ban đêm cùng kỳ năm trước (giờ) | Nền ướt lá ban đêm của năm ngoái để đối chiếu áp lực nấm bệnh. |
| 68 | `do_am_dat_cung_ky_nam_truoc` | Độ ẩm đất cùng kỳ năm trước ($m^3/m^3$) | Nền độ ẩm đất mặt của cùng kỳ năm ngoái. |
| 69 | `nhan_benh_cung_ky_nam_truoc_tho` | Nhãn bệnh cùng kỳ năm trước (thô) | Loại bệnh đã phát sinh tại tỉnh đó vào tuần này năm ngoái (phản ánh nguồn bào tử lưu tồn trên gốc rạ/đất). |

---

## 9. Nhóm Đặc trưng Mẫn cảm Bộ Giống lúa Chủ lực Vùng (Cột 70 – 77)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 70 | `so_giong_lua_chu_luc_vung` | Số giống lúa chủ lực của vùng | Số giống lúa thương mại phổ biến thống kê tại vùng (`DBSCL` hoặc `DBSH`). |
| 71 | `nhom_giong_dai_dien_vung` | Nhóm giống đại diện của vùng | Mã 5 giống lúa chủ lực tiêu biểu của vùng. |
| 72 | `cap_nhiem_dao_on_tb_giong_vung` | Cấp nhiễm Đạo ôn trung bình của bộ giống vùng (1–9) | Chỉ số nhạy cảm nền (thang IRRI 1–9) của vùng đối với bệnh Đạo ôn. |
| 73 | `cap_nhiem_dao_on_max_giong_vung` | Cấp nhiễm Đạo ôn cao nhất của giống trong vùng (1–9) | Rủi ro trần khi địa phương gieo cấy giống cực mẫn cảm (như IR50404, BC15). |
| 74 | `cap_nhiem_bac_la_tb_giong_vung` | Cấp nhiễm Bạc lá trung bình của bộ giống vùng (1–9) | Chỉ số nhạy cảm nền của vùng đối với bệnh Bạc lá. |
| 75 | `cap_nhiem_bac_la_max_giong_vung` | Cấp nhiễm Bạc lá cao nhất của giống trong vùng (1–9) | Rủi ro trần khi địa phương cấy giống mẫn cảm nặng (như Bắc Thơm 7 nguyên bản cấp 9). |
| 76 | `cap_nhiem_kho_van_tb_giong_vung` | Cấp nhiễm Khô vằn trung bình của bộ giống vùng (1–9) | Chỉ số nhạy cảm nền của vùng đối với bệnh Khô vằn. |
| 77 | `cap_nhiem_lem_lep_tb_giong_vung` | Cấp nhiễm Lem lép hạt trung bình của bộ giống vùng (1–9) | Chỉ số nhạy cảm nền của vùng đối với bệnh Lem lép hạt. |

---

## 10. Nhóm Nhãn Mục tiêu & Siêu dữ liệu Văn bản Gốc (Cột 78 – 86)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa trong dự án |
| :-: | :--- | :--- | :--- |
| 78 | `co_bung_phat_benh_tho` | Có bùng phát bệnh (nhãn nhị phân thô) | **Nhãn mục tiêu nhị phân (`y_binary`):** `1` = có dịch bệnh, `0` = an toàn. *(Bắt buộc loại khỏi `X` khi huấn luyện phân lớp đa lớp)*. |
| 79 | `nhan_benh_chinh_tho` | Nhãn bệnh chính (thô) | **Nhãn mục tiêu chính (`y`):** Tên bệnh bùng phát (`Bac_la`, `Dao_on_la`, `Dao_on_co_bong`, `Lem_lep_hat`, `Kho_van`, `Vang_lun`, `Khong_benh`). |
| 80 | `tat_ca_benh_ghi_nhan_tho` | Tất cả các bệnh cùng ghi nhận (thô) | Chuỗi liệt kê toàn bộ các bệnh đồng nhiễm tại tỉnh trong tuần đó. *(Loại khỏi `X`)*. |
| 81 | `du_bao_benh_tuan_toi_vung_tho` | Dự báo bệnh tuần tới theo vùng (thô) | Nhận định xu thế bệnh tuần kế tiếp trích từ Mục III bản tin VFA (dùng đối chiếu hoặc làm nhãn phụ). |
| 82 | `sau_hai_di_kem_tho` | Sâu hại đi kèm (thô) | Các đối tượng côn trùng gây hại cùng thời điểm (`Ray_nau`, `Sau_cuon_la`...). |
| 83 | `dien_tich_nhiem_ghi_nhan_ha_tho` | Diện tích nhiễm ghi nhận (ha, thô) | Thống kê diện tích nhiễm (ha) nêu trong bản tin/bài báo. *(Loại khỏi `X` chống rò rỉ nhãn)*. |
| 84 | `ten_mien_nguon` | Tên miền nguồn tin | Cổng thông tin gốc cung cấp bản ghi (`vietfood.org.vn`, `nongnghiepmoitruong.vn`, `ppd.gov.vn`). |
| 85 | `tieu_de_hoac_trich_doan_nguon` | Tiêu đề hoặc trích đoạn nguồn | Đoạn văn bản gốc chứng minh sự xuất hiện của bệnh tại tỉnh. *(Loại khỏi `X`)*. |
| 86 | `duong_dan_nguon` | Đường dẫn URL nguồn | Liên kết trực tiếp tới văn bản/bài báo gốc để kiểm chứng. *(Loại khỏi `X`)*. |
