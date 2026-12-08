# MÔ TẢ BỘ DỮ LIỆU TỔNG HỢP DẠNG THÔ (CHƯA LÀM SẠCH) — PHỤC VỤ BÁO CÁO GIỮA KỲ

Thư mục `data/10_bo_du_lieu_tong_hop_giua_ky/` chứa **bộ dữ liệu thống nhất dạng thô (Raw Unified Dataset)** được tổng hợp nguyên trạng bằng phép nối (`LEFT JOIN` & `UNION`) từ các phân hệ dữ liệu gốc (`01` $\rightarrow$ `09`) thông qua script `scripts/08_tong_hop_bo_du_lieu_tho_giua_ky.py`.

> [!IMPORTANT]
> **Nguyên tắc thiết kế cho Báo cáo Giữa kỳ:** Bộ dữ liệu này **cố ý giữ nguyên trạng thái thô tự nhiên sau khi ghép đa nguồn** (chưa xóa dòng trùng, chưa lọc tuần nghỉ đông, chưa điền giá trị khuyết `NaN`, chưa quy đổi đồng nhất đơn vị đo giữa các nguồn, chưa lọc cột đa cộng tuyến/cột rò rỉ nhãn và chưa chuẩn hóa thang đo) để nhóm thực hiện toàn bộ quy trình **Tiền xử lý & Làm sạch dữ liệu (Data Cleaning & Preprocessing)** trực tiếp bằng code Python trong chương trình huấn luyện.

---

## 1. Cấu trúc 2 Tệp Dữ liệu Thống nhất

| STT | Tên tệp CSV | Kích thước | Vai trò trong Kiến trúc 2 Tầng |
| :-: | :--- | :---: | :--- |
| **1** | `bang_1_tong_hop_khi_tuong_nong_hoc_dich_hai_tho.csv` | **1.046 dòng × 80 cột** | **Tầng 1 (Dữ liệu Bảng):** Tổng hợp 1.008 dòng bản tin tuần VFA + 38 dòng sự kiện báo chí/Cục BVTV, nối đầy đủ tọa độ (`01`), khí tượng Open-Meteo & NASA POWER (`02`), lịch mùa vụ (`03`), biến trễ cùng kỳ năm trước (`04`) và chỉ số mẫn cảm giống lúa vùng (`07`). |
| **2** | `bang_2_tong_hop_metadata_va_thong_so_anh_tang_2_tho.csv` | **560 dòng × 31 cột** | **Tầng 2 (Dữ liệu Ảnh thực địa):** Tổng hợp danh mục 560 ảnh ruộng lúa Việt Nam (`08`), ánh xạ nhãn liên kết 2 tầng (`09`) và thông số vật lý – màu sắc RGB/HSV – độ tương phản trích xuất thô trực tiếp từ mảng điểm ảnh gốc (chưa resize, chưa chuẩn hóa). |

*(Hai bảng liên kết logic với nhau thông qua ánh xạ giữa `nhan_benh_chinh_tho` của Bảng 1 và `ma_nhan_tang_1_lien_ket` / `ma_lop_he_thong_chung` của Bảng 2).*

---

## 2. Nhóm cột trong Bảng 1 (`1.046 dòng × 80 cột`)

1. **Định danh & Thời gian (7 cột):** `ma_dong_tong_hop`, `loai_nguon_ban_ghi` (`ban_tin_dinh_ky_tuan_vfa` hoặc `su_kien_bao_chi_va_cuc_bvtv`), `ma_tham_chieu_goc`, `nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`.
2. **Vị trí Địa lý & Hành chính – Nhóm 1 (9 cột):** `ma_tinh`, `ten_tinh`, `ma_vung`, `huyen_trong_lua_dai_dien`, `vi_do`, `kinh_do`, `tinh_hanh_chinh_sau_2025`, `so_vu_lua_moi_nam`, `tu_khoa_dia_diem_bao_chi`.
3. **Lịch Mùa vụ & Sinh trưởng – Nhóm 3 (6 cột):** `thang_uoc_tinh`, `mua_vu_chinh`, `mua_vu_goi_dau`, `la_giai_doan_chuyen_vu`, `giai_doan_mua_vu_tham_chieu`, `giai_doan_lua_ghi_nhan_tho`.
4. **Khí tượng Open-Meteo 14 ngày trước tuần báo cáo – Nhóm 2A (15 cột):** `om_14ngay_nhiet_do_tb_c`, `om_14ngay_nhiet_do_cao_nhat_tb_c`, `om_14ngay_nhiet_do_thap_nhat_tb_c`, `om_14ngay_bien_do_nhiet_tb_c`, `om_14ngay_do_am_tb_phan_tram`, `om_14ngay_diem_suong_tb_c`, `om_14ngay_tong_gio_am_cao_24h`, `om_14ngay_tong_gio_uot_la_ban_dem`, `om_14ngay_tong_luong_mua_mm`, `om_14ngay_so_ngay_co_mua`, `om_14ngay_toc_do_gio_dinh_kmh`, `om_14ngay_buc_xa_tb_mjm2`, `om_14ngay_tong_gio_nang`, `om_14ngay_nhiet_do_dat_tb_c`, `om_14ngay_do_am_dat_tb_m3m3`.
5. **Khí tượng Open-Meteo trong tuần hiện tại – Nhóm 2B (8 cột):** `om_tuan_*`.
6. **Khí tượng Vệ tinh NASA POWER 14 ngày & tuần – Nhóm 2C (9 cột):** `nasa_14ngay_*`, `nasa_tuan_*`.
7. **Dữ liệu Cùng kỳ Năm trước (YoY Lag) – Nhóm 4 (9 cột):** `*_cung_ky_nam_truoc_*`, `chenh_lech_*_cung_ky_*`, `nhan_benh_cung_ky_nam_truoc_tho`.
8. **Chỉ số Mẫn cảm Giống lúa Chủ lực Vùng – Nhóm 7 (8 cột):** `so_giong_lua_chu_luc_vung`, `nhom_giong_dai_dien_vung`, `cap_nhiem_*_tb_giong_vung`, `cap_nhiem_*_max_giong_vung`.
9. **Nhãn Bệnh hại & Siêu dữ liệu Văn bản Gốc – Nhóm 5 (9 cột):** `co_bung_phat_benh_tho`, `nhan_benh_chinh_tho`, `tat_ca_benh_ghi_nhan_tho`, `du_bao_benh_tuan_toi_vung_tho`, `sau_hai_di_kem_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `ten_mien_nguon`, `tieu_de_hoac_trich_doan_nguon`, `duong_dan_nguon`.

---

## 3. Nhóm cột trong Bảng 2 (`560 dòng × 31 cột`)

1. **Định danh & Liên kết 2 Tầng (10 cột):** `ma_anh`, `duong_dan_anh_tuong_doi`, `thu_muc_lop_anh_tho`, `nhan_goc_dataset_tho`, `ma_lop_he_thong_chung`, `ma_nhan_tang_1_lien_ket`, `ten_benh_tieng_viet`, `lop_anh_de_nham_lan`, `tap_chia_goi_y_ban_dau`, `nguon_goc_anh`.
2. **Thông số Vật lý Tệp ảnh Gốc (6 cột):** `che_do_mau_goc`, `chieu_rong_goc_px`, `chieu_cao_goc_px`, `tong_so_diem_anh_px`, `ty_le_khung_hinh_rong_cao`, `dung_luong_tep_byte`.
3. **Thống kê Màu sắc & Kết cấu Thô thang `0–255` (15 cột):** Trung bình & độ lệch chuẩn `R, G, B`, trung bình `H, S, V`, `do_sang_xam_tb_0_255`, `do_tuong_phan_xam_rms`, `ty_le_diem_anh_xanh_la_tho`, `ty_le_diem_anh_vang_nau_nghi_benh_tho`, `so_diem_anh_choi_sang_tren_250`, `so_diem_anh_toi_den_duoi_15`.

---

## 4. Danh mục Các Vấn đề Dữ liệu Thô Tự nhiên (Gợi ý Checklist khi Viết Code Làm sạch)

Khi nhóm bắt đầu viết code làm sạch dữ liệu cho Báo cáo Giữa kỳ, bộ dữ liệu này cung cấp sẵn **8 bài toán tiền xử lý thực tế** rất giàu tính học thuật:

1. **Xử lý dòng thiếu mốc thời gian (`11 dòng` ở Bảng 1):** Có 11 bản ghi từ báo chí không trích xuất được ngày đăng hoặc nằm ngoài khung thời tiết 2019–2026 khiến các cột `nam`, `tuan_trong_nam`, `om_*`, `nasa_*` bị rỗng (`NaN`) $\rightarrow$ Dùng code kiểm tra `isnull().sum()` và loại bỏ hoặc bóc tách lại ngày.
2. **Điền khuyết thông minh (`Imputation`):** Cột `giai_doan_lua_ghi_nhan_tho` bị khuyết `74` dòng (có thể điền khuyết từ cột `giai_doan_mua_vu_tham_chieu`); cột `mua_vu_goi_dau` trống `851` dòng (điền `"Khong_goi_vu"`); cột `nhan_benh_cung_ky_nam_truoc_tho` trống `385` dòng ở năm đầu chuỗi (điền `"Chua_ro"`).
3. **Khử trùng lặp bản ghi đa nguồn (`23 cặp trùng` `(ma_tinh, nam, tuan_trong_nam)`):** Xảy ra khi cả bản tin VFA và bài báo Nông nghiệp cùng phản ánh dịch hại tại một tỉnh trong cùng một tuần $\rightarrow$ Viết code gộp/khử trùng lặp ưu tiên giữ nhãn có bệnh.
4. **Lọc nhiễu nghiệp vụ nông học (`88 dòng` mùa `Nghi_dong`):** Các tuần mùa đông không trồng lúa tại ĐBSH cần được lọc bỏ bằng code trước khi huấn luyện để không làm lệch phân phối lớp `Khong_benh`.
5. **Đồng nhất đơn vị đo & Khử đa cộng tuyến (`Open-Meteo` vs `NASA POWER`):** Tốc độ gió Open-Meteo đo bằng **`km/h`** (`om_14ngay_toc_do_gio_dinh_kmh`) trong khi NASA POWER đo bằng **`m/s`** (`nasa_14ngay_toc_do_gio_dinh_ms`, chênh nhau `3.6 lần`); đồng thời các cặp biến nhiệt/ẩm 14 ngày vs. tuần giữa 2 nguồn có tương quan $>0.90$ $\rightarrow$ Chất liệu lý tưởng để vẽ Heatmap tương quan và lọc đặc trưng bằng code.
6. **Xử lý lớp thiểu số cực hiếm & Gộp nhãn mục tiêu:** Nhãn `nhan_benh_chinh_tho` có lớp `Vang_lun` chỉ xuất hiện **`2 mẫu`** trên 1.046 dòng, đồng thời `Dao_on_la` (`107`) và `Dao_on_co_bong` (`176`) đang tách rời $\rightarrow$ Viết code xử lý lớp hiếm và chuẩn hóa nhãn 5 lớp.
7. **Loại bỏ các cột gây rò rỉ nhãn (`Data Leakage Removal`):** Các cột `co_bung_phat_benh_tho`, `tat_ca_benh_ghi_nhan_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `tieu_de_hoac_trich_doan_nguon`, `duong_dan_nguon` phải được code tách bỏ khỏi ma trận đặc trưng `X`.
8. **Chuẩn hóa kênh màu & Kích thước ảnh ở Bảng 2:** Trong 560 ảnh có **1 ảnh hệ màu `RGBA` (4 kênh)** xen lẫn `559` ảnh `RGB` (3 kênh), độ phân giải biến thiên từ `183 px` tới `4.195 px`, và các cột số có thang đo chênh lệch hàng triệu lần (`tong_so_diem_anh_px` vs `ty_le_diem_anh_xanh_la_tho`) $\rightarrow$ Viết code ép kênh `.convert('RGB')`, resize `224×224`, lọc ảnh cháy sáng và áp dụng `StandardScaler`.
