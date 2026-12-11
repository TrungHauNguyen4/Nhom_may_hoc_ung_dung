# GIẢI THÍCH CHI TIẾT TÊN TIẾNG VIỆT CÓ DẤU & TÁC DỤNG CỦA 98 CỘT DỮ LIỆU THÔ (PHIÊN BẢN ĐA NHÃN)

Tài liệu này giải thích đầy đủ **100% các cột (`98 cột`)** của tệp [`bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`](bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv) (`1.060 dòng × 98 cột`) trong thư mục `data/08_bo_du_lieu_tong_hop_giua_ky/` bằng tiếng Việt có dấu, kèm **tác dụng thực tế và cách xử lý** trong phân tích khám phá (EDA), làm sạch dữ liệu (`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`) và huấn luyện mô hình Học máy Dự báo sớm Đa nhãn bệnh hại lúa.

---

## 1. Nhóm Định danh & Thời gian (Cột 1 – 7)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý trong dự án |
| :-: | :--- | :--- | :--- |
| 1 | `ma_dong_tong_hop` | Mã dòng tổng hợp | Khóa định danh duy nhất của từng dòng (`TH_0001` đến `TH_1060`), dùng để truy vết khi làm sạch. *(Loại khỏi biến đầu vào `X`)*. |
| 2 | `loai_nguon_ban_ghi` | Loại nguồn bản ghi | Phân biệt dòng từ bản tin định kỳ tuần VFA (`ban_tin_dinh_ky_tuan_vfa`, `1.008` dòng) hay sự kiện/thông báo từ Chi cục tỉnh, Cục BVTV & báo chí (`su_kien_chi_cuc_cuc_bvtv_bao_chi`, `52` dòng). Hỗ trợ sắp xếp giữ mốc đầu tuần chuẩn khi hợp nhất `OR`. |
| 3 | `ma_tham_chieu_goc` | Mã tham chiếu gốc | ID bài viết gốc trên hệ thống WordPress JSON API của VFA (`1.008` dòng có giá trị; trống ở `52` dòng sự kiện ngoài VFA). *(Loại khỏi `X`)*. |
| 4 | `nam` | Năm | Năm ghi nhận báo cáo (`2010–2026`), dùng để lọc chuỗi liên tục `nam >= 2021` và chia tập `Train / Test` theo ranh giới thời gian (`Temporal Split`). *(Giữ ở nhóm cột quản lý `META_COLS`, không đưa vào `X`)*. |
| 5 | `tuan_trong_nam` | Tuần trong năm | Số thứ tự tuần theo chuẩn ISO (`1–52`). Ở Bước 6 của Notebook P1 được biến đổi thành cặp biến lượng giác tuần hoàn `tuan_sin`, `tuan_cos` để tuần 52 nối liên tục với tuần 1 (**L9**). |
| 6 | `ngay_bat_dau_tuan` | Ngày bắt đầu tuần | Ngày đầu tuần báo cáo (`YYYY-MM-DD`), là mốc $t_0$ để tính lùi cửa sổ thời tiết `7 ngày` (`[t0 - 7 .. t0 - 1]`) và `14 ngày` (`[t0 - 14 .. t0 - 1]`) qua module dùng chung `src/tinh_dac_trung.py`. |
| 7 | `ngay_ket_thuc_tuan` | Ngày kết thúc tuần | Ngày cuối tuần báo cáo (`YYYY-MM-DD`), giữ ở nhóm cột quản lý truy vết thời gian. |

---

## 2. Nhóm Vị trí Địa lý & Hành chính (Cột 8 – 16)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý trong dự án |
| :-: | :--- | :--- | :--- |
| 8 | `ma_tinh` | Mã tỉnh | Mã định danh 6 tỉnh (`kien_giang`, `an_giang`, `dong_thap`, `thai_binh`, `nam_dinh`, `hai_duong`). Dùng làm khóa nối và đặc trưng vị trí trong cấu hình `C0` & `C1` (bỏ ở cấu hình không vị trí `C2` khi chạy Ablation ở P2 – **Q3b**). |
| 9 | `ten_tinh` | Tên tỉnh | Tên hiển thị tiếng Việt có dấu của tỉnh, phục vụ trực quan hóa biểu đồ EDA và giao diện cảnh báo. *(Loại khỏi `X`)*. |
| 10 | `ma_vung` | Mã vùng sinh thái | Phân tách 2 vùng khí hậu đối lập (`DBSCL` vs `DBSH`). Giữ trong cột quản lý của `du_lieu_sach_day_du.csv` để báo cáo kết quả tách riêng từng vùng (**R3a**), nhưng loại khỏi ma trận `X` vì suy ra hoàn toàn từ `ma_tinh` (**L6**). |
| 11 | `huyen_trong_lua_dai_dien` | Huyện trồng lúa đại diện | Cụm huyện chuyên canh lúa dùng đặt tâm tọa độ kéo thời tiết ERA5-Land (khử sai số đô thị/mép biển). *(Loại khỏi `X`)*. |
| 12 | `vi_do` | Vĩ độ | Vĩ độ tâm vùng lúa. Loại khỏi `X` vì chỉ có 6 giá trị trùng 1-1 với `ma_tinh` (**L6, Q3b**). |
| 13 | `kinh_do` | Kinh độ | Kinh độ tâm vùng lúa. Loại khỏi `X` vì trùng 1-1 với `ma_tinh` (**L6, Q3b**). |
| 14 | `tinh_hanh_chinh_sau_2025` | Tỉnh hành chính sau năm 2025 | Đơn vị hành chính cấp tỉnh mới sau đợt sáp nhập 07/2025 (*An Giang mới, Đồng Tháp mới, Hưng Yên mới, Ninh Bình mới, TP. Hải Phòng mới*), dùng ánh xạ văn bản mới về 6 tỉnh gốc. *(Loại khỏi `X`)*. |
| 15 | `so_vu_lua_moi_nam` | Số vụ lúa mỗi năm | Số vụ canh tác/năm (`3` vụ ở ĐBSCL, `2` vụ ở ĐBSH). Loại khỏi `X` vì là hằng số theo `ma_vung`. |
| 16 | `tu_khoa_dia_diem_bao_chi` | Từ khóa địa điểm báo chí | Từ khóa tỉnh hoặc huyện (theo bảng ánh xạ 64 huyện) khớp được trong văn bản Chi cục tỉnh / báo chí (`52` dòng có giá trị). *(Loại khỏi `X`)*. |

---

## 3. Nhóm Lịch Mùa vụ & 5 Giai đoạn Sinh trưởng Chuẩn (Cột 17 – 23)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý trong dự án |
| :-: | :--- | :--- | :--- |
| 17 | `thang_uoc_tinh` | Tháng ước tính | Tháng dương lịch tương ứng với tuần báo cáo (`1–12`). Ở Bước 6 của P1 được mã hóa thành cặp biến tuần hoàn `thang_sin`, `thang_cos` (**L9**). |
| 18 | `mua_vu_chinh` | Mùa vụ chính | Tên vụ lúa chính (`Dong_Xuan`, `He_Thu`, `Thu_Dong`, `Chiem_Xuan`, `Vu_Mua`, `Nghi_dong`). Dùng làm đặc trưng phân loại mùa vụ và để lọc bỏ `87` dòng tuần `Nghi_dong` không trồng lúa ở Bước 2. |
| 19 | `mua_vu_goi_dau` | Mùa vụ gối đầu | Tên vụ kế tiếp đang gieo sạ gối đầu (`194` dòng có giá trị; `866` dòng trống được điền `'Khong_goi_vu'` ở Bước 5). |
| 20 | `la_giai_doan_chuyen_vu` | Là giai đoạn chuyển vụ | Cờ nhị phân (`1` = tuần giao thời/gối vụ, `0` = chính vụ), giữ lại thông tin lây nhiễm chéo giữa trà lúa chín và trà lúa mạ (**Q2**). |
| 21 | `giai_doan_mua_vu_tham_chieu` | Giai đoạn mùa vụ tham chiếu (gốc) | Nhãn giai đoạn mô tả gốc trong bảng lịch 52 tuần (còn dạng ghép như `Tro_chin / Ma`). Giữ ở file thô để đối chiếu quy tắc ánh xạ **R1**. *(Loại khỏi `X`)*. |
| 22 | `giai_doan_chuan` | **Giai đoạn sinh trưởng chuẩn (5 pha)** | **Cột nâng cấp thẩm định (Q2, R1):** Chuẩn hóa trực tiếp từ lịch mùa vụ 52 tuần về đúng **5 giá trị chuẩn** `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` (riêng tuần nghỉ đông là `Nghi_dong`). Được gán sang biến đặc trưng `giai_doan_lua` của mô hình, đồng bộ 100% với bảng nội suy `DAS` khi triển khai App (**T1**). |
| 23 | `giai_doan_lua_ghi_nhan_tho` | Giai đoạn lúa ghi nhận trong bản tin (thô) | Giai đoạn có diện tích đứng ruộng lớn nhất (`ha`) bóc tách từ Phần I.2 bản tin VFA (`1.015` dòng có giá trị). **Chỉ dùng làm cột tham khảo đo tỉ lệ khớp R6** (`93,3%` tại ĐBSH, `71,6%` tại ĐBSCL trong $\pm 1$ pha), **tuyệt đối không đưa vào `X`** để chống rò rỉ nhãn (**L2**). |

---

## 4. Nhóm Khí tượng Open-Meteo — Cửa sổ Ngắn hạn 7 ngày TRƯỚC tuần báo cáo (Cột 24 – 29)
*(Tính lùi trên đoạn `[t0 - 7 .. t0 - 1]` qua hàm `tinh_dac_trung_thoi_tiet_7_14_ngay` trong `src/tinh_dac_trung.py`, đo cú sốc thời tiết cấp tính sát thời điểm bùng phát dịch).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa sinh học trong mô hình (`X`) |
| :-: | :--- | :--- | :--- |
| 24 | `om_7ngay_nhiet_do_tb_c` | Nhiệt độ trung bình 7 ngày trước (°C) | Nền nhiệt ngắn hạn ngay trước tuần dự báo. |
| 25 | `om_7ngay_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB 7 ngày trước (°C) | Cú sốc chênh lệch nhiệt ngày – đêm trong 7 ngày sát trước khi phát bệnh. |
| 26 | `om_7ngay_do_am_tb_phan_tram` | Độ ẩm không khí TB 7 ngày trước (%) | Độ ẩm ngắn hạn quyết định tốc độ lây lan ổ dịch. |
| 27 | `om_7ngay_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm (20h–08h) 7 ngày trước | Tổng số giờ ẩm độ $\ge 90\%$ ban đêm trong 7 ngày gần nhất. |
| 28 | `om_7ngay_tong_luong_mua_mm` | Tổng lượng mưa 7 ngày trước (mm) | Mưa lớn dồn dập sát kỳ trỗ kích hoạt mạnh Lem lép hạt và Bạc lá. |
| 29 | `om_7ngay_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh 7 ngày trước (km/h) | Gió giật/giông bão trong 7 ngày qua gây xước rách lá mở đường cho vi khuẩn Bạc lá xâm nhập. |

---

## 5. Nhóm Khí tượng Open-Meteo — Cửa sổ Ủ bệnh 14 ngày TRƯỚC tuần báo cáo (Cột 30 – 44)
*(Tính lùi trên đoạn `[t0 - 14 .. t0 - 1]`, phản ánh trọn vẹn chu kỳ ủ bệnh 10–14 ngày của nấm và vi khuẩn trên đồng ruộng).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Ý nghĩa sinh học trong mô hình (`X`) |
| :-: | :--- | :--- | :--- |
| 30 | `om_14ngay_nhiet_do_tb_c` | Nhiệt độ trung bình 14 ngày trước (°C) | Phân tách ngưỡng nhiệt tối ưu của từng bệnh (Đạo ôn 20–28°C vs. Khô vằn/Bạc lá 27–34°C). |
| 31 | `om_14ngay_nhiet_do_cao_nhat_tb_c` | Nhiệt độ cao nhất TB 14 ngày trước (°C) | Đo mức độ nắng nóng ban ngày trong chu kỳ ủ bệnh (thuận lợi cho nấm Khô vằn). |
| 32 | `om_14ngay_nhiet_do_thap_nhat_tb_c` | Nhiệt độ thấp nhất TB 14 ngày trước (°C) | Đo mức độ se lạnh về đêm và sáng sớm (yếu tố kích hoạt mạnh bệnh Đạo ôn). |
| 33 | `om_14ngay_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB 14 ngày trước (°C) | Biên độ nhiệt lớn ($>8^\circ\text{C}$) kéo dài làm suy giảm sức đề kháng biểu bì lá lúa. |
| 34 | `om_14ngay_do_am_tb_phan_tram` | Độ ẩm không khí TB 14 ngày trước (%) | Điều kiện ẩm độ tích lũy cho quá trình sinh bào tử và lây lan. |
| 35 | `om_14ngay_diem_suong_tb_c` | Nhiệt độ điểm sương TB 14 ngày trước (°C) | Chỉ báo mức độ đọng sương mù trên phiến lá vào ban đêm – sáng sớm. |
| 36 | `om_14ngay_tong_gio_am_cao_24h` | Tổng số giờ ẩm cao ($\ge 90\%$) 14 ngày trước | Tổng thời gian ẩm ướt cả ngày lẫn đêm trong 14 ngày trước dịch. |
| 37 | `om_14ngay_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm (20h–08h) 14 ngày trước | **Đặc trưng sinh học trọng tâm:** Tổng số giờ lá ướt ban đêm để bào tử nấm Đạo ôn nảy mầm xâm nhiễm. |
| 38 | `om_14ngay_tong_luong_mua_mm` | Tổng lượng mưa 14 ngày trước (mm) | Tổng lượng giáng thủy tích lũy trong 14 ngày trước dịch. |
| 39 | `om_14ngay_so_ngay_co_mua` | Số ngày có mưa ($\ge 1$ mm) trong 14 ngày trước | Phân biệt kiểu thời tiết mưa phùn/mưa dầm kéo dài nhiều ngày với mưa rào cục bộ. |
| 40 | `om_14ngay_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh 14 ngày trước (km/h) | Tốc độ gió cực đại ở độ cao 10m phát tán nguồn bệnh đi xa và gây vết thương cơ học trên lá. |
| 41 | `om_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời TB 14 ngày trước ($MJ/m^2$) | Đo mức độ trời âm u thiếu nắng (bức xạ thấp kích thích bệnh Đạo ôn và Lem lép hạt). |
| 42 | `om_14ngay_tong_gio_nang` | Tổng số giờ nắng 14 ngày trước (giờ) | Tổng thời gian nắng thực tế trong 2 tuần trước dịch. |
| 43 | `om_14ngay_nhiet_do_dat_tb_c` | Nhiệt độ đất tầng mặt 0–7cm TB 14 ngày trước (°C) | Nhiệt độ nền đất mặt ruộng ảnh hưởng tới bộ rễ và sự nảy mầm của hạch nấm Khô vằn. |
| 44 | `om_14ngay_do_am_dat_tb_m3m3` | Độ ẩm đất tầng mặt 0–7cm TB 14 ngày trước ($m^3/m^3$) | Độ ẩm nền đất ruộng (ruộng khô hạn thiếu nước làm giảm hấp thu Silic, tăng mẫn cảm Đạo ôn). |

---

## 6. Nhóm Khí tượng Open-Meteo — Trong Tuần báo cáo hiện tại (Cột 45 – 52)
*(Giữ ở file thô để phân tích tương quan trong EDA; **loại bỏ hoàn toàn khỏi `X`** ở Bước 7 của Notebook P1 để chống rò rỉ thông tin tương lai khi dự báo sớm trước đầu tuần).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý |
| :-: | :--- | :--- | :--- |
| 45 | `om_tuan_nhiet_do_tb_c` | Nhiệt độ trung bình trong tuần (°C) | Đối chiếu EDA; loại khỏi `X` chống rò rỉ thời gian. |
| 46 | `om_tuan_bien_do_nhiet_tb_c` | Biên độ nhiệt ngày đêm TB trong tuần (°C) | Đối chiếu EDA; loại khỏi `X`. |
| 47 | `om_tuan_do_am_tb_phan_tram` | Độ ẩm trung bình trong tuần (%) | Đối chiếu EDA; loại khỏi `X`. |
| 48 | `om_tuan_tong_gio_uot_la_ban_dem` | Tổng giờ ướt lá ban đêm trong tuần (giờ) | Đối chiếu EDA; loại khỏi `X`. |
| 49 | `om_tuan_tong_luong_mua_mm` | Tổng lượng mưa trong tuần (mm) | Đối chiếu EDA; loại khỏi `X`. |
| 50 | `om_tuan_toc_do_gio_dinh_kmh` | Tốc độ gió đỉnh trong tuần (km/h) | Đối chiếu EDA; loại khỏi `X`. |
| 51 | `om_tuan_tong_so_gio_nang` | Tổng số giờ nắng trong tuần (giờ) | Đối chiếu EDA; loại khỏi `X`. |
| 52 | `om_tuan_do_am_dat_tb_m3m3` | Độ ẩm đất trung bình trong tuần ($m^3/m^3$) | Đối chiếu EDA; loại khỏi `X`. |

---

## 7. Nhóm Khí tượng Vệ tinh NASA POWER — Nguồn đối chứng độc lập (Cột 53 – 61)
*(Giữ ở file thô để vẽ Biểu đồ Heatmap B1 chứng minh độ nhất quán đa nguồn `r = 0.87 – 0.99`; **loại bỏ khỏi `X`** ở Bước 7 của Notebook P1 để khử đa cộng tuyến).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý |
| :-: | :--- | :--- | :--- |
| 53 | `nasa_14ngay_nhiet_do_tb_c` | Nhiệt độ TB 14 ngày trước (vệ tinh NASA, °C) | Đối chứng độc lập với `om_14ngay_nhiet_do_tb_c`; loại khỏi `X`. |
| 54 | `nasa_14ngay_do_am_tb_phan_tram` | Độ ẩm TB 14 ngày trước (vệ tinh NASA, %) | Đối chứng độc lập với `om_14ngay_do_am_tb_phan_tram`; loại khỏi `X`. |
| 55 | `nasa_14ngay_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh 14 ngày trước (NASA, mm) | Đối chứng lượng mưa vệ tinh NASA; loại khỏi `X`. |
| 56 | `nasa_14ngay_toc_do_gio_dinh_ms` | Tốc độ gió đỉnh 14 ngày trước (NASA, `m/s`) | Đơn vị gốc `m/s` ($\times 3.6 = \text{km/h}$); loại khỏi `X`. |
| 57 | `nasa_14ngay_buc_xa_tb_mjm2` | Bức xạ mặt trời TB 14 ngày trước (NASA CERES, $MJ/m^2$) | Đối chứng bức xạ ngắn với Open-Meteo; loại khỏi `X`. |
| 58 | `nasa_14ngay_do_am_tang_dat_mat_tb` | Độ ẩm tầng đất mặt TB 14 ngày trước (NASA, tỷ lệ `0–1`) | Đối chứng độ ẩm đất mặt; loại khỏi `X`. |
| 59 | `nasa_tuan_nhiet_do_tb_c` | Nhiệt độ TB trong tuần (vệ tinh NASA, °C) | Nhiệt độ tuần hiện tại theo NASA; loại khỏi `X`. |
| 60 | `nasa_tuan_do_am_tb_phan_tram` | Độ ẩm TB trong tuần (vệ tinh NASA, %) | Độ ẩm tuần hiện tại theo NASA; loại khỏi `X`. |
| 61 | `nasa_tuan_tong_mua_hieu_chinh_mm` | Tổng lượng mưa hiệu chỉnh trong tuần (NASA, mm) | Tổng mưa tuần hiện tại theo NASA; loại khỏi `X`. |

---

## 8. Nhóm Dữ liệu Cùng kỳ Năm trước — YoY Lag cửa sổ `[W-1, W, W+1]` (Cột 62 – 74)
*(Phản ánh nền khí hậu địa phương, dị thường thời tiết so với cùng kỳ và nguồn mầm bệnh lưu tồn trên đồng ruộng từ vụ cùng kỳ năm trước — **Q4 & R5**).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý trong mô hình (`X`) |
| :-: | :--- | :--- | :--- |
| 62 | `nhiet_do_cung_ky_nam_truoc_c` | Nhiệt độ cùng kỳ năm trước (°C) | Nhiệt độ trung bình cửa sổ 3 tuần `[W-1, W, W+1]` năm `T-1` tại tỉnh đó. |
| 63 | `chenh_lech_nhiet_do_cung_ky_c` | Chênh lệch nhiệt độ so với cùng kỳ năm trước (°C) | Đo mức độ nóng/lạnh bất thường của năm nay so với cùng kỳ năm ngoái. |
| 64 | `do_am_cung_ky_nam_truoc_phan_tram` | Độ ẩm cùng kỳ năm trước (%) | Độ ẩm trung bình cửa sổ 3 tuần cùng kỳ năm ngoái. |
| 65 | `chenh_lech_do_am_cung_ky_phan_tram` | Chênh lệch độ ẩm so với cùng kỳ năm trước (%) | Đo mức độ nồm ẩm/khô hạn dị thường so với cùng kỳ năm ngoái. |
| 66 | `luong_mua_cung_ky_nam_truoc_mm` | Lượng mưa cùng kỳ năm trước (mm) | Lượng mưa trung bình tuần cùng kỳ năm ngoái. |
| 67 | `chenh_lech_luong_mua_cung_ky_mm` | Chênh lệch lượng mưa so với cùng kỳ năm trước (mm) | Phát hiện lượng mưa tăng/giảm đột biến so với quy luật hàng năm. |
| 68 | `gio_uot_la_dem_cung_ky_nam_truoc` | Số giờ ướt lá ban đêm cùng kỳ năm trước (giờ) | Nền ướt lá ban đêm của năm ngoái để đối chiếu áp lực nấm bệnh. |
| 69 | `do_am_dat_cung_ky_nam_truoc` | Độ ẩm đất cùng kỳ năm trước ($m^3/m^3$) | Nền độ ẩm đất mặt của cùng kỳ năm ngoái. |
| 70 | `cung_ky_co_dao_on` | **Cùng kỳ năm trước có bệnh Đạo ôn (`0/1`)** | **Cột mới (Q4):** Phép hợp `OR` bệnh Đạo ôn trên cửa sổ `[W-1, W, W+1]` năm `T-1` (`797` dòng có lịch sử, `263` dòng đầu chuỗi để trống ở file thô để P1 điền `0` theo **R5**). |
| 71 | `cung_ky_co_bac_la` | **Cùng kỳ năm trước có bệnh Bạc lá (`0/1`)** | **Cột mới (Q4):** Phép hợp `OR` bệnh Bạc lá trên cửa sổ `[W-1, W, W+1]` năm `T-1`. |
| 72 | `cung_ky_co_kho_van` | **Cùng kỳ năm trước có bệnh Khô vằn (`0/1`)** | **Cột mới (Q4):** Phép hợp `OR` bệnh Khô vằn trên cửa sổ `[W-1, W, W+1]` năm `T-1`. |
| 73 | `cung_ky_co_lem_lep` | **Cùng kỳ năm trước có bệnh Lem lép hạt (`0/1`)** | **Cột mới (Q4):** Phép hợp `OR` bệnh Lem lép hạt trên cửa sổ `[W-1, W, W+1]` năm `T-1`. *(Thay thế hoàn toàn cột chuỗi cũ từng gây lỗi giá trị lạ `Vang_lun`/`Chua_ro` – **L7**)*. |
| 74 | `cung_ky_khong_co_du_lieu` | **Cờ chỉ báo đầu chuỗi chưa có lịch sử bệnh năm trước (`0/1`)** | **Cột mới (R5):** Bằng `1` khi cửa sổ `[W-1, W, W+1]` năm trước chưa có bản ghi giám sát (`263` dòng ở file thô; `208` dòng trên `931` dòng sạch), bằng `0` khi đã có lịch sử xác thực. Giúp mô hình phân biệt *"chưa có dữ liệu năm trước"* với *"năm trước xác thực không có bệnh"*. |

---

## 9. Nhóm Đặc trưng Mẫn cảm Bộ Giống lúa Chủ lực Vùng (Cột 75 – 82)
*(Giữ ở file thô để minh bạch nguồn tổng hợp; **loại bỏ cả 8 cột khỏi `X`** ở Bước 7 của Notebook P1 theo thẩm định **L5** vì chỉ mang 1 hằng số cho mỗi vùng. Thông tin giống lúa cụ thể được chuyển sang tầng hậu xử lý quy tắc nông học IRRI 1–9).*

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Lý do loại khỏi `X` ở Notebook P1 |
| :-: | :--- | :--- | :--- |
| 75 | `so_giong_lua_chu_luc_vung` | Số giống lúa chủ lực của vùng | Hằng số theo vùng (`DBSCL`: 14, `DBSH`: 14 kể cả giống chung); loại khỏi `X`. |
| 76 | `nhom_giong_dai_dien_vung` | Nhóm giống đại diện của vùng | Chuỗi liệt kê 5 mã giống tiêu biểu của vùng; loại khỏi `X`. |
| 77 | `cap_nhiem_dao_on_tb_giong_vung` | Cấp nhiễm Đạo ôn TB của bộ giống vùng (1–9) | Hằng số theo vùng (**L5**), trùng thông tin với biến vùng/tỉnh; loại khỏi `X`. |
| 78 | `cap_nhiem_dao_on_max_giong_vung` | Cấp nhiễm Đạo ôn cao nhất của giống trong vùng | Hằng số theo vùng (**L5**); loại khỏi `X`. |
| 79 | `cap_nhiem_bac_la_tb_giong_vung` | Cấp nhiễm Bạc lá TB của bộ giống vùng (1–9) | Hằng số theo vùng (**L5**); loại khỏi `X`. |
| 80 | `cap_nhiem_bac_la_max_giong_vung` | Cấp nhiễm Bạc lá cao nhất của giống trong vùng | Hằng số theo vùng (**L5**); loại khỏi `X`. |
| 81 | `cap_nhiem_kho_van_tb_giong_vung` | Cấp nhiễm Khô vằn TB của bộ giống vùng (1–9) | Hằng số theo vùng (**L5**); loại khỏi `X`. |
| 82 | `cap_nhiem_lem_lep_tb_giong_vung` | Cấp nhiễm Lem lép hạt TB của bộ giống vùng (1–9) | Hằng số theo vùng (**L5**); loại khỏi `X`. |

---

## 10. Nhóm 4 Nhãn Mục tiêu Đa nhãn, Truy vết Độ tin cậy & Văn bản Gốc (Cột 83 – 98)

| STT | Tên cột trong file | Tên tiếng Việt có dấu | Tác dụng / Cách xử lý trong dự án |
| :-: | :--- | :--- | :--- |
| 83 | `co_dao_on` | **Nhãn mục tiêu 1: Có bệnh Đạo ôn (`0/1`)** | **Nhãn đầu ra `y[:, 0]` (Q1):** Bằng `1` nếu tỉnh ghi nhận *Đạo ôn lá* hoặc *Đạo ôn cổ bông* trong tuần (`324` dòng dương tính ở file thô; `302` dòng trên tập tin cậy cao `601` dòng: `219` Train + `83` Test). |
| 84 | `co_bac_la` | **Nhãn mục tiêu 2: Có bệnh Bạc lá (`0/1`)** | **Nhãn đầu ra `y[:, 1]` (Q1):** Bằng `1` nếu ghi nhận *Bạc lá / Cháy bìa lá / Đốm sọc vi khuẩn* (`426` dòng ở file thô; `409` dòng trên tập tin cậy cao: `342` Train + `67` Test). |
| 85 | `co_kho_van` | **Nhãn mục tiêu 3: Có bệnh Khô vằn (`0/1`)** | **Nhãn đầu ra `y[:, 2]` (Q1):** Bằng `1` nếu ghi nhận *Khô vằn* (`108` dòng ở file thô; `103` dòng trên tập tin cậy cao: `96` Train + `7` Test — khắc phục triệt để lỗi `0` mẫu Test trước đây). |
| 86 | `co_lem_lep` | **Nhãn mục tiêu 4: Có bệnh Lem lép hạt (`0/1`)** | **Nhãn đầu ra `y[:, 3]` (Q1):** Bằng `1` nếu ghi nhận *Lem lép hạt / Đen lép hạt* (`436` dòng ở file thô; `424` dòng trên tập tin cậy cao: `352` Train + `72` Test). *(Dòng có cả 4 nhãn `83..86` bằng `0` đại diện cho trạng thái không phát sinh bệnh)*. |
| 87 | `nguon_nhan` | **Nguồn gán nhãn** | **Cột mới (Q3, T3):** Ghi nhận nguồn gốc nhãn (`vfa`, `chi_cuc_tinh`, `bao_chi`; khi gộp trùng ở Bước 3 sẽ nối dạng `bao_chi;vfa` hoặc `chi_cuc_tinh;vfa`). Giữ trong `META_COLS` để truy vết. |
| 88 | `do_tin_cay_nhan` | **Độ tin cậy của nhãn (`cao` / `thap`)** | **Cột mới (R2):** `'cao'` cho các tuần ĐBSCL thuộc phạm vi giám sát trọng tâm của VFA, các tuần ĐBSH có ghi nhận bệnh hoặc có thông báo định kỳ của Chi cục tỉnh; `'thap'` cho các tuần ĐBSH chỉ có bản tin VFA quốc gia không nhắc tên tỉnh. Dùng lọc `601` dòng `'cao'` cho tập huấn luyện/kiểm thử chính. |
| 89 | `phien_ban_regex` | **Phiên bản bộ bóc tách Regex** | **Cột mới (T3):** Mã phiên bản thuật toán trích xuất (`v2.0_multilabel_2026_12`) phục vụ kiểm soát chất lượng khi cập nhật bản tin mới. *(Loại khỏi `X`)*. |
| 90 | `co_bung_phat_benh_tho` | Cờ có bùng phát bệnh (tham khảo thô) | Cờ tổng hợp cũ (`1` nếu có bất kỳ bệnh nào kể cả Vàng lùn). *(Loại khỏi `X` và `y`)*. |
| 91 | `nhan_benh_chinh_tho` | Nhãn bệnh chính đơn nhãn (tham khảo thô) | Cột đơn nhãn cũ chọn theo thứ tự ưu tiên code (**L1**). Giữ ở file thô làm bằng chứng đối chiếu trước/sau thẩm định, loại bỏ hoàn toàn ở Notebook P1. |
| 92 | `tat_ca_benh_ghi_nhan_tho` | Tất cả các bệnh ghi nhận (chuỗi thô) | Chuỗi liệt kê toàn bộ mã bệnh phát hiện cách nhau bởi dấu `;`. *(Hậu nghiệm, loại khỏi `X`)*. |
| 93 | `du_bao_benh_tuan_toi_vung_tho` | Dự báo bệnh tuần tới theo vùng (thô) | Nhận định xu thế bệnh tuần kế tiếp trích từ Mục III bản tin VFA (`849` dòng có giá trị). *(Hậu nghiệm, loại khỏi `X`)*. |
| 94 | `sau_hai_di_kem_tho` | Sâu hại đi kèm (thô) | Các đối tượng côn trùng hại lúa cùng tuần (`Ray_nau`, `Sau_cuon_la`..., `468` dòng có giá trị). *(Hậu nghiệm, loại khỏi `X`)*. |
| 95 | `dien_tich_nhiem_ghi_nhan_ha_tho` | Diện tích nhiễm ghi nhận (ha, thô) | Thống kê diện tích nhiễm (`ha`) nêu trong văn bản (`564` dòng có giá trị). *(Hậu nghiệm, loại khỏi `X` chống rò rỉ nhãn)*. |
| 96 | `ten_mien_nguon` | Tên miền cổng thông tin nguồn | Tên miền gốc (`vietfood.org.vn`, `chicuctrongtrotvabaovethucvat.haiphong.gov.vn`, `nongnghiepmoitruong.vn`...). *(Loại khỏi `X`)*. |
| 97 | `tieu_de_hoac_trich_doan_nguon` | Tiêu đề hoặc trích đoạn bằng chứng | Câu văn gốc chứng minh sự xuất hiện của bệnh tại địa phương (`582` dòng có giá trị). *(Loại khỏi `X`)*. |
| 98 | `duong_dan_nguon` | Đường dẫn URL nguồn | Liên kết trực tiếp tới bản tin/thông báo gốc để kiểm chứng độc lập. *(Loại khỏi `X`)*. |

---

## 11. Phụ lục: 5 Biến Chuẩn hóa Sinh thêm trong File Sạch `du_lieu_sach_day_du.csv` (`931 dòng × 54 cột`)

Khi chạy qua [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](../../notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb), từ `98` cột thô trên, pipeline giữ lại `7` cột quản lý (`META_COLS`), `4` cột nhãn mục tiêu (`83..86`) và tạo bộ **`43` đặc trưng gốc sạch** (trong đó thay `tuan_trong_nam`, `thang_uoc_tinh`, `giai_doan_chuan` bằng 5 cột chuẩn hóa sau):
1. `giai_doan_lua`: Biến phân loại nhận đúng 1 trong 5 giai đoạn chuẩn `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` lấy từ `giai_doan_chuan`.
2. `tuan_sin` & `tuan_cos`: Tọa độ lượng giác $\sin(2\pi \cdot \text{tuần}/52)$ và $\cos(2\pi \cdot \text{tuần}/52)$ từ `src/tinh_dac_trung.py`.
3. `thang_sin` & `thang_cos`: Tọa độ lượng giác $\sin(2\pi \cdot \text{tháng}/12)$ và $\cos(2\pi \cdot \text{tháng}/12)$ từ `src/tinh_dac_trung.py`.
