# MÔ TẢ BỘ DỮ LIỆU BẢNG TỔNG HỢP DẠNG THÔ (CHƯA LÀM SẠCH) — PHIÊN BẢN THẨM ĐỊNH ĐA NHÃN

Thư mục `data/08_bo_du_lieu_tong_hop_giua_ky/` chứa **1 tệp dữ liệu bảng thống nhất duy nhất dạng thô (Raw Unified Multi-label Tabular Dataset)**: `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv` (**`1.060 dòng × 98 cột`**), được tổng hợp nguyên trạng từ các phân hệ dữ liệu gốc (`01` $\rightarrow$ `07`) thông qua script [`scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py) và module dùng chung [`src/tinh_dac_trung.py`](file:///d:/Nhóm_máy_học_ứng_dụng/src/tinh_dac_trung.py).

> [!IMPORTANT]
> **Nguyên tắc thiết kế cho Báo cáo Giữa kỳ:** Bộ dữ liệu này giữ nguyên trạng thái thô tự nhiên sau khi ghép nối đa nguồn (chưa xóa `19` dòng lịch sử rời rạc trước 2021, chưa gộp `26` dòng trùng khóa đa nguồn, chưa lọc `88` dòng tuần nghỉ đông không trồng lúa, chưa điền khuyết `263` dòng trống lịch sử bệnh năm trước và chưa cắt bỏ các cột đa cộng tuyến/hậu nghiệm) để toàn bộ quy trình **Làm sạch & Đóng gói `sklearn.Pipeline`** được thực hiện minh bạch bằng code Python trong [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](file:///d:/Nhóm_máy_học_ứng_dụng/notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb).

---

## 1. Thông số Tổng quan Tệp Dữ liệu Thống nhất

* **Tên tệp:** `bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`
* **Quy mô:** **`1.060 dòng × 98 cột`** (gộp từ `1.008` dòng bản tin định kỳ hàng tuần VFA và `52` dòng sự kiện/thông báo dịch hại từ Chi cục TT&BVTV tỉnh & Báo chí nông nghiệp, trong đó đã bổ sung chuyên sâu `36` bản ghi cho 3 tỉnh ĐBSH).
* **Phạm vi không gian:** 6 tỉnh đại diện cho 2 vùng sinh thái lúa trọng điểm (`DBSCL`: Kiên Giang, An Giang, Đồng Tháp; `DBSH`: Thái Bình, Nam Định, Hải Dương).
* **Định hướng bài toán (Q1 – Đa nhãn):** Dự báo đồng thời xác suất nguy cơ phát sinh của **4 bệnh hại lúa chủ lực** qua 4 cột nhãn nhị phân độc lập: `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep` (dòng có cả 4 cột `= 0` đại diện cho trạng thái không phát sinh bệnh).

---

## 2. Cấu trúc 7 Khối Cột trong File Tổng hợp (98 cột)

1. **Khối 1 – Định danh & Mốc thời gian (7 cột, STT 1–7):** `ma_dong_tong_hop`, `loai_nguon_ban_ghi`, `ma_tham_chieu_goc`, `nam`, `tuan_trong_nam`, `ngay_bat_dau_tuan`, `ngay_ket_thuc_tuan`.
2. **Khối 2 – Vị trí Địa lý & Hành chính (9 cột, STT 8–16):** `ma_tinh`, `ten_tinh`, `ma_vung`, `huyen_trong_lua_dai_dien`, `vi_do`, `kinh_do`, `tinh_hanh_chinh_sau_2025`, `so_vu_lua_moi_nam`, `tu_khoa_dia_diem_bao_chi`.
3. **Khối 3 – Lịch Mùa vụ & 5 Giai đoạn Sinh trưởng chuẩn (7 cột, STT 17–23):** `thang_uoc_tinh`, `mua_vu_chinh`, `mua_vu_goi_dau`, `la_giai_doan_chuyen_vu`, `giai_doan_mua_vu_tham_chieu`, **`giai_doan_chuan`** (5 giai đoạn chuẩn hóa từ lịch mùa vụ: `Ma, De_nhanh, Lam_dong, Tro, Chin` + `Nghi_dong`), `giai_doan_lua_ghi_nhan_tho` (giai đoạn diện tích lớn nhất trích từ bản tin, chỉ dùng kiểm chứng tỉ lệ khớp R6).
4. **Khối 4 – Thời tiết & Chỉ số Môi trường Đa cửa sổ / Đa nguồn (38 cột, STT 24–61):**
   * *4A. Open-Meteo cửa sổ ngắn hạn 7 ngày trước tuần báo cáo (`om_7ngay_*`, 6 cột).*
   * *4B. Open-Meteo cửa sổ ủ bệnh 14 ngày trước tuần báo cáo (`om_14ngay_*`, 15 cột).*
   * *4C. Open-Meteo trong tuần báo cáo hiện tại (`om_tuan_*`, 8 cột — sẽ loại ở P1 để chống rò rỉ tương lai).*
   * *4D. Vệ tinh NASA POWER đối chứng (`nasa_14ngay_*` & `nasa_tuan_*`, 9 cột — dùng vẽ Heatmap kiểm chứng đa cộng tuyến ở P1).*
5. **Khối 5 – Dữ liệu Cùng kỳ Năm trước / YoY Lag cửa sổ `[W-1, W, W+1]` (13 cột, STT 62–74):** 8 cột thời tiết cùng kỳ năm trước + **4 cờ bệnh cùng kỳ năm trước** (`cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep`) + cờ chỉ báo đầu chuỗi **`cung_ky_khong_co_du_lieu`**.
6. **Khối 6 – Đặc trưng Mẫn cảm Bộ Giống lúa Chủ lực Vùng (8 cột, STT 75–82):** Thống kê cấp nhiễm IRRI 1–9 trung bình/cực đại của vùng (giữ ở file thô để chứng minh loại bỏ hằng số vùng L5 ở P1).
7. **Khối 7 – Nhãn Bệnh hại Đa nhãn & Siêu dữ liệu Truy vết Nguồn (16 cột, STT 83–98):** **4 nhãn mục tiêu nhị phân** (`co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep`), **`nguon_nhan`** (`vfa`, `chi_cuc_tinh`, `bao_chi`), **`do_tin_cay_nhan`** (`cao`, `thap`), `phien_ban_regex` và 9 cột văn bản tham khảo/hậu nghiệm gốc.

---

## 3. Checklist 7 Bước Làm sạch & Chuẩn hóa Thực hiện trong `Notebook P1`

1. **Lọc chuỗi giám sát liên tục `nam >= 2021` (`1.060` $\rightarrow$ `1.041` dòng):** Loại `19` bản ghi báo chí lịch sử rời rạc `2010–2020` (trong đó `15` dòng trước 2019 thiếu thời tiết).
2. **Lọc bỏ tuần nghỉ đông không trồng lúa `mua_vu_chinh != 'Nghi_dong'` (`1.041` $\rightarrow$ `954` dòng):** Loại `87` dòng nghỉ đông tại ĐBSH.
3. **Hợp nhất dòng trùng khóa `(ma_tinh, nam, tuan_trong_nam)` bằng phép hợp logic `OR` (`954` $\rightarrow$ `931` dòng):** Lấy phép `OR` trên 4 cờ bệnh, gộp danh sách nguồn vào `nguon_nhan` và nâng `do_tin_cay_nhan = 'cao'` khi có nguồn xác thực.
4. **Chuẩn hóa đúng 5 giai đoạn lúa từ `giai_doan_chuan` & Kiểm chứng tỉ lệ khớp R6:** Khẳng định bằng `assert` chỉ còn đúng 5 giá trị `{'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}` và đo tỉ lệ khớp thực nghiệm với giai đoạn bản tin (`93,3%` tại ĐBSH, `71,6%` tại ĐBSCL trong $\pm 1$ pha liền kề).
5. **Điền khuyết có kiểm soát theo quy tắc R5:** Điền `'Khong_goi_vu'` cho `mua_vu_goi_dau` và điền `0` cho 4 cờ `cung_ky_co_*` ở đầu chuỗi kèm cờ `cung_ky_khong_co_du_lieu = 1` (`0%` ô trống).
6. **Mã hóa chu kỳ thời gian `sin/cos` & Cắt bỏ cột rò rỉ / đa cộng tuyến / hằng số vùng:** Tạo `tuan_sin, tuan_cos, thang_sin, thang_cos`; loại bỏ `om_tuan_*`, `nasa_*`, `cap_nhiem_*`, `vi_do`, `kinh_do`, `ma_vung` và toàn bộ cột văn bản hậu nghiệm $\rightarrow$ còn `43` đặc trưng gốc sạch.
7. **Chia tập theo thời gian (`Temporal Split`) trên tập `do_tin_cay_nhan == 'cao'` (`601` dòng $\rightarrow$ `479` Train / `122` Test) & Đóng gói `sklearn.Pipeline`:** Chỉ `fit` `OneHotEncoder(handle_unknown='ignore')` + `StandardScaler` + `VarianceThreshold(0.0)` trên `X_train`, sinh `60` cột đặc trưng số và lưu ra `bo_tien_xu_ly_pipeline.joblib`.
