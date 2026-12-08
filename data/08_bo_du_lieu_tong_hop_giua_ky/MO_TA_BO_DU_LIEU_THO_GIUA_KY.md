# MÔ TẢ BỘ DỮ LIỆU BẢNG TỔNG HỢP DẠNG THÔ (CHƯA LÀM SẠCH) — PHỤC VỤ BÁO CÁO GIỮA KỲ

Thư mục `data/08_bo_du_lieu_tong_hop_giua_ky/` chứa **1 tệp dữ liệu bảng thống nhất duy nhất dạng thô (Raw Unified Tabular Dataset)**: `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` (`1.046 dòng × 86 cột`), được tổng hợp nguyên trạng từ các phân hệ dữ liệu gốc (`01` $\rightarrow$ `07`) thông qua script `scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py`.

> [!IMPORTANT]
> **Nguyên tắc thiết kế cho Báo cáo Giữa kỳ:** Bộ dữ liệu này **cố ý giữ nguyên trạng thái thô tự nhiên sau khi ghép nối đa nguồn** (chưa xóa 15 dòng năm cũ trước 2021, chưa xóa dòng trùng, chưa lọc tuần nghỉ đông không trồng lúa, chưa điền giá trị khuyết `NaN`, chưa quy đổi đồng nhất đơn vị đo gió giữa các nguồn, chưa lọc cột đa cộng tuyến/cột rò rỉ nhãn và chưa mã hóa số học) để nhóm thực hiện toàn bộ quy trình **Tiền xử lý & Làm sạch dữ liệu (Data Cleaning & Preprocessing)** trực tiếp bằng code Python trong chương trình huấn luyện.

---

## 1. Thông số Tổng quan Tệp Dữ liệu Thống nhất

* **Tên tệp:** `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`
* **Quy mô:** **`1.046 dòng × 86 cột`** (gộp từ `1.008` dòng bản tin định kỳ hàng tuần VFA/Cục BVTV và `38` dòng sự kiện dịch hại từ Báo Nông nghiệp & Cục BVTV).
* **Phạm vi không gian:** 6 tỉnh đại diện cho 2 vùng sinh thái lúa trọng điểm (`DBSCL`: Kiên Giang, An Giang, Đồng Tháp; `DBSH`: Thái Bình, Nam Định, Hải Dương).
* **Định hướng bài toán:** Phân lớp đa lớp kết hợp dự báo xác suất nguy cơ (`predict_proba`) cho 4 bệnh hại lúa chủ lực (*Đạo ôn, Bạc lá/Cháy bìa lá, Khô vằn, Lem lép hạt*) đối chứng với trạng thái *Không bệnh*.

---

## 2. Cấu trúc 7 Khối Cột trong File Tổng hợp (86 cột)

1. **Khối 1 – Định danh & Mốc thời gian (7 cột, STT 1–7):** `ma_dong_tong_hop`, `loai_nguon_ban_ghi`, `ma_tham_chieu_goc`, `nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`.
2. **Khối 2 – Vị trí Địa lý & Hành chính (9 cột, STT 8–16):** `ma_tinh`, `ten_tinh`, `ma_vung`, `huyen_trong_lua_dai_dien`, `vi_do`, `kinh_do`, `tinh_hanh_chinh_sau_2025`, `so_vu_lua_moi_nam`, `tu_khoa_dia_diem_bao_chi`.
3. **Khối 3 – Lịch Mùa vụ & Giai đoạn Sinh trưởng (6 cột, STT 17–22):** `thang_uoc_tinh`, `mua_vu_chinh`, `mua_vu_goi_dau`, `la_giai_doan_chuyen_vu`, `giai_doan_mua_vu_tham_chieu`, `giai_doan_lua_ghi_nhan_tho`.
4. **Khối 4 – Thời tiết & Chỉ số Môi trường Đa cửa sổ / Đa nguồn (38 cột, STT 23–60):**
   * *4A. Open-Meteo cửa sổ ngắn hạn 7 ngày trước tuần báo cáo (`om_7ngay_*`, 6 cột):* Phản ánh yếu tố thời tiết kích hoạt cấp tính (như giông gió mạnh gây rách lá phát bệnh Bạc lá).
   * *4B. Open-Meteo cửa sổ ủ bệnh 14 ngày trước tuần báo cáo (`om_14ngay_*`, 15 cột):* Nhóm đặc trưng dự báo sớm chủ lực (nhiệt độ, biên độ nhiệt ngày đêm, độ ẩm, điểm sương, tổng giờ ướt lá ban đêm, lượng mưa, số ngày mưa, bức xạ, giờ nắng, nhiệt độ và độ ẩm đất).
   * *4C. Open-Meteo trong tuần báo cáo hiện tại (`om_tuan_*`, 8 cột):* Phản ánh thời tiết hiện hành.
   * *4D. Vệ tinh NASA POWER đối chứng (`nasa_14ngay_*` & `nasa_tuan_*`, 9 cột):* Dữ liệu vệ tinh độc lập giữ nguyên để kiểm định chéo và thực hành xử lý đa cộng tuyến.
5. **Khối 5 – Dữ liệu Cùng kỳ Năm trước / YoY Lag (9 cột, STT 61–69):** Các chỉ số nền năm ngoái, độ chênh lệch dị thường (`chenh_lech_*_cung_ky`) và `nhan_benh_cung_ky_nam_truoc_tho` (nguồn mầm bệnh lưu tồn).
6. **Khối 6 – Đặc trưng Mẫn cảm Bộ Giống lúa Chủ lực Vùng (8 cột, STT 70–77):** Thống kê cấp độ nhiễm bệnh chuẩn IRRI (thang 1–9) của các giống lúa trồng phổ biến tại vùng đó.
7. **Khối 7 – Nhãn Dịch hại & Siêu dữ liệu Văn bản Gốc (9 cột, STT 78–86):** `co_bung_phat_benh_tho`, `nhan_benh_chinh_tho`, `tat_ca_benh_ghi_nhan_tho`, `du_bao_benh_tuan_toi_vung_tho`, `sau_hai_di_kem_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `ten_mien_nguon`, `tieu_de_hoac_trich_doan_nguon`, `duong_dan_nguon`.

---

## 3. Checklist 7 Vấn đề Dữ liệu Thô Tự nhiên (Dành cho Code Làm sạch Giữa kỳ)

1. **Lọc các bản ghi năm cũ rời rạc trước 2021 (`15 dòng` giai đoạn `2010–2020`):** Trong đó `11` dòng từ báo chí trước năm 2019 bị rỗng (`NaN`) toàn bộ cột thời tiết do API kéo từ `01/01/2019`, và các năm trước 2021 chỉ có tin báo chí lẻ tẻ không có nhãn `Khong_benh` $\rightarrow$ Viết code giữ khung chuẩn `nam >= 2021` (`1.031` dòng liên tục).
2. **Điền khuyết thông minh (`Imputation`):** Điền khuyết `74` ô trống ở `giai_doan_lua_ghi_nhan_tho` bằng giá trị từ `giai_doan_mua_vu_tham_chieu`; điền `"Khong_goi_vu"` cho `851` ô trống ở `mua_vu_goi_dau`; và điền `"Chua_ro"` cho các ô trống đầu chuỗi của `nhan_benh_cung_ky_nam_truoc_tho`.
3. **Khử trùng lặp đa nguồn (`23 cặp trùng` `(ma_tinh, nam, tuan_trong_nam)`):** Hợp nhất các tuần vừa có bản tin định kỳ VFA vừa có bài báo Nông nghiệp đưa tin tại cùng một tỉnh.
4. **Lọc bỏ tuần không trồng lúa (`88 dòng` `mua_vu_chinh == 'Nghi_dong'`):** Loại bỏ giai đoạn nghỉ đông không có lúa trên đồng tại miền Bắc để tránh làm phồng giả tạo độ chính xác lớp `Khong_benh`.
5. **Quy đổi đơn vị đo & Lọc đa cộng tuyến (`Feature Selection`):** Quy đổi đơn vị gió NASA từ **`m/s`** sang **`km/h`** ($\times 3.6$ để khớp Open-Meteo), vẽ ma trận tương quan giữa các nhóm `om_7ngay_*`, `om_14ngay_*`, `om_tuan_*`, `nasa_*` và giữ lại tập đặc trưng tối ưu không bị đa cộng tuyến.
6. **Chuẩn hóa Nhãn mục tiêu 5 lớp:** Gộp `Dao_on_la` (`107`) và `Dao_on_co_bong` (`176`) thành lớp `Dao_on` (**`283` mẫu**) — vì cùng tác nhân nấm và phân biệt tự nhiên qua giai đoạn lúa — đồng thời loại bỏ lớp cực hiếm `Vang_lun` (chỉ có `2` mẫu) để thu được **5 lớp huấn luyện chuẩn mực**: `Dao_on`, `Bac_la`, `Lem_lep_hat`, `Kho_van`, `Khong_benh`.
7. **Tách bỏ tuyệt đối cột hậu nghiệm chống rò rỉ nhãn (`Anti-Leakage`):** Loại bỏ toàn bộ các cột `co_bung_phat_benh_tho`, `tat_ca_benh_ghi_nhan_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `tieu_de_hoac_trich_doan_nguon`, `duong_dan_nguon` (và cả `om_tuan_*` / `nasa_tuan_*` nếu dự báo hoàn toàn trước đầu tuần) ra khỏi ma trận đầu vào `X`.
