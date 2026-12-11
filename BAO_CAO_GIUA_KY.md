# BÁO CÁO GIỮA KỲ: HỆ THỐNG HỌC MÁY DỰ BÁO SỚM NGUY CƠ PHÁT SINH BỆNH HẠI LÚA TẠI ĐỒNG BẰNG SÔNG CỬU LONG VÀ ĐỒNG BẰNG SÔNG HỒNG

---

## 1. Lên Ý tưởng & Xác định Phạm vi Bài toán

### 1.1. Tên đề tài & Định hướng bài toán
* **Tên đề tài:** *"Xây dựng hệ thống Học máy dự báo sớm nguy cơ phát sinh bệnh hại lúa dựa trên dữ liệu khí tượng – mùa vụ và đặc tính thửa ruộng tại Việt Nam (Tập trung vào Đồng bằng sông Cửu Long và Đồng bằng sông Hồng)"*.
* **Loại bài toán Học máy:** **Phân lớp Đa nhãn kết hợp dự báo xác suất (Multi-label Classification + Probability Estimation)** trên dữ liệu bảng chuỗi thời gian – không gian (*Tabular Spatio-Temporal Data*).
* **Ý tưởng & Đầu ra cốt lõi:** Thay vì đợi cây lúa xuất hiện triệu chứng rõ trên lá mới nhận diện, hệ thống hướng tới **dự báo sớm (Early Warning) nguy cơ cấp tỉnh trong tuần**. Khi đầu vào gồm **vị trí tỉnh, thời điểm mùa vụ (mã hóa chu kỳ), giai đoạn sinh trưởng chuẩn của lúa, chuỗi thời tiết – môi trường 7 đến 14 ngày trước đó và dữ liệu cùng kỳ năm trước**, mô hình dự báo đồng thời **4 xác suất nguy cơ độc lập** tương ứng với 4 cột nhãn nhị phân (`0 / 1`):
  1. **`co_dao_on`**: Bệnh Đạo ôn (*gộp Đạo ôn lá & Đạo ôn cổ bông – nấm Pyricularia oryzae*).
  2. **`co_bac_la`**: Bệnh Bạc lá / Cháy bìa lá (*vi khuẩn Xanthomonas oryzae pv. oryzae*).
  3. **`co_kho_van`**: Bệnh Khô vằn (*nấm Rhizoctonia solani*).
  4. **`co_lem_lep`**: Bệnh Lem lép hạt / Đen lép hạt (*tổ hợp nấm & vi khuẩn hại hạt*).
  *(Một tuần tại một tỉnh có thể đồng nhiễm nhiều bệnh cùng lúc; dòng có cả 4 cờ bằng `0` đại diện cho trạng thái không phát sinh dịch bệnh. Các thông tin giống lúa và ngày gieo sạ `DAS` của nông dân được tích hợp ở **tầng hậu xử lý quy tắc nông học**, tách bạch rõ với xác suất nền cấp tỉnh của mô hình Học máy).*

### 1.2. Phạm vi địa lý (2 vùng lúa trọng điểm – 6 tỉnh đại diện)
* **Đồng bằng sông Cửu Long (`DBSCL`):** Kiên Giang, An Giang, Đồng Tháp *(khí hậu nhiệt đới gió mùa cận xích đạo, thâm canh 3 vụ lúa/năm)*.
* **Đồng bằng sông Hồng (`DBSH`):** Thái Bình, Nam Định, Hải Dương *(khí hậu nhiệt đới gió mùa có mùa đông lạnh và mưa phùn nồm ẩm đầu xuân, canh tác 2 vụ lúa/năm)*.

---

## 2. Quá trình Thu thập Dữ liệu Đa nguồn, Thẩm định & Tạo các Bộ Dữ liệu Thô

### 2.1. Kiểm định Tọa độ Không gian & Biến động Địa giới Hành chính 2025
Trước khi kéo dữ liệu khí tượng, nhóm đã kiểm tra chéo 6 tọa độ ban đầu trên OpenStreetMap và lưới **ERA5-Land (~9 km)** của Open-Meteo, phát hiện và hiệu chỉnh **3 nhóm sai số không gian**:
1. **Lỗi hiệu ứng đô thị (Cao Lãnh – Đồng Tháp, TP. Hải Dương):** Độ ẩm đất thấp giả tạo (`0.203–0.214 m³/m³` so với `0.348 m³/m³` ở vùng ruộng) $\rightarrow$ dời về tâm vựa lúa **Tháp Mười – Tam Nông** và **Tứ Kỳ – Ninh Giang**.
2. **Lỗi sát mép biển / bán sơn địa (Rạch Giá – Kiên Giang, Tịnh Biên – An Giang):** Dời về **Tân Hiệp – Giồng Riềng** và **Thoại Sơn – Châu Thành**.
3. **Lỗi trùng vĩ độ lưới khí tượng (TP. Nam Định vs. TP. Thái Bình):** Hai thành phố chỉ cách ~18 km nên bị quy chiếu gần trùng ô lưới $\rightarrow$ dời Nam Định về vùng lúa ven biển **Hải Hậu – Xuân Trường**, Thái Bình về **Đông Hưng – Kiến Xương**.
4. **Thẩm định sáp nhập hành chính 07/2025:** Xây dựng bảng ánh xạ **64 huyện trồng lúa** tại [`data/01_vi_tri_dia_ly/anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/01_vi_tri_dia_ly/anh_xa_64_huyen_truoc_sau_sap_nhap_2025.csv) (loại trừ các tên huyện trùng liên tỉnh như *Châu Thành, Tam Nông, Phú Tân* khi khớp đơn lẻ) để ánh xạ chính xác các văn bản từ tỉnh mới (*Hưng Yên mới, Ninh Bình mới, TP. Hải Phòng mới, An Giang mới*) về đúng 6 tỉnh định danh gốc xuyên suốt `2019–2026`.

### 2.2. Các nguồn dữ liệu thực tế đã thu thập & Tổ chức phân tách (`01` $\rightarrow$ `07`)

| Phân hệ dữ liệu (`data/`) | Nguồn thu thập thực tế | Script tạo dữ liệu | Kết quả dữ liệu thô tạo được |
| :--- | :--- | :--- | :--- |
| **`01_vi_tri_dia_ly/`** | OpenStreetMap + Lưới ERA5-Land + Địa giới hành chính VN | [`scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py) | 2 file CSV: tọa độ chuẩn 6 vựa lúa (`6 dòng`) + ánh xạ 64 huyện trước/sau 2025 (`64 dòng`). |
| **`02_thoi_tiet_moi_truong/`** | **Open-Meteo Archive API** (`daily` + `hourly`) & **NASA POWER API** (`Agroclimatology`) + Ngưỡng sinh học (VAAS) | [`scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py) | **17.346 dòng ngày** Open-Meteo (`2.891 ngày × 6 tỉnh`, 21 cột, tính sẵn `so_gio_uot_la_ban_dem_20h_08h` từ chuỗi độ ẩm giờ $\ge 90\%$ khung 20h–08h) + **17.346 dòng ngày** NASA POWER + bảng ngưỡng 5 bệnh (`5 dòng`). |
| **`03_lich_mua_vu/`** | Quy chuẩn Bộ NN&MT + Báo cáo tiến độ VFA (`cat=39`) | [`scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py) | Bảng quy tắc 52 tuần × 2 vùng (`104 dòng`, chuẩn hóa trực tiếp cột **`giai_doan_chuan`** về đúng 5 giai đoạn `Ma, De_nhanh, Lam_dong, Tro, Chin` + `Nghi_dong`) + 10 dòng mô tả sinh học + 18 báo cáo tiến độ VFA. |
| **`04_du_lieu_cung_ky_nam_truoc/`** | Phái sinh từ chuỗi Open-Meteo `2019–2026` | [`scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py) | **2.478 dòng tuần** (`413 tuần × 6 tỉnh`) + **2.166 dòng so sánh thời tiết cùng kỳ năm trước** trên cửa sổ trượt 3 tuần `[W-1, W, W+1]` (`2020–2026`, dùng năm `2019` làm năm đệm). |
| **`05_nhan_dich_hai_lua/`** | **168 bản tin tuần SVGH VFA (`vietfood.org.vn`)** + **Cục TT&BVTV (`ppd.gov.vn`)** + **Báo Nông nghiệp** + **Khuyến nông QG** + **89 văn bản bổ sung ĐBSH** (Chi cục TT&BVTV Hải Phòng mới, Sở NN&MT Hưng Yên/Ninh Bình mới, cổng huyện Đông Hưng/Nam Trực/Nghĩa Hưng, Báo Hải Dương/Hải Phòng) | [`scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py) | Lưu trữ toàn văn tách biệt 5 nguồn gốc $\rightarrow$ Bóc tách Đa nhãn 4 cờ bệnh thành **1.008 dòng bản tin tuần** (`co_dao_on`: 288, `co_bac_la`: 401, `co_kho_van`: 89, `co_lem_lep`: 425) và **52 bản ghi sự kiện/thông báo Chi cục tỉnh & báo chí** (trong đó 36 bản ghi bổ sung cho 3 tỉnh ĐBSH, gồm cả 5 thông báo âm tính xác thực từ Chi cục tỉnh). |
| **`06_du_lieu_quoc_te_doi_chieu/`** | **Zenodo REST API** (`Records 21972083, 10399258, 7000146`) | [`scripts/03_tai_du_lieu_quoc_te_zenodo.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/03_tai_du_lieu_quoc_te_zenodo.py) | 366 tuần giám sát dịch hại lúa + khí tượng NASA POWER tại Philippines (dùng đối chiếu phương pháp luận). |
| **`07_giong_lua_va_canh_tac/`** | Viện Lúa ĐBSCL (CLRRI), FCRI, VAAS | [`scripts/05_tao_du_lieu_giong_lua_va_canh_tac.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/05_tao_du_lieu_giong_lua_va_canh_tac.py) | Cấp nhiễm chuẩn IRRI 1–9 của **22 giống lúa chủ lực** + 15 mốc nội suy ngày gieo sạ (`DAS`, đồng bộ đúng 5 mã giai đoạn chuẩn) + 11 hệ số canh tác phục vụ tầng hậu xử lý. |

### 2.3. Các cải tiến kỹ thuật quan trọng sau thẩm định ở khâu thu thập & bóc tách nhãn
1. **Chuyển từ đơn nhãn thứ tự cố định sang Đa nhãn 4 cờ nhị phân:** Khắc phục triệt để hiện tượng bệnh đứng đầu danh sách Regex (`Dao_on`) che khuất các bệnh đồng nhiễm phía sau (`Lem_lep_hat` tăng từ `51` lên **`425`** bản ghi dương tính trong VFA; `Kho_van` tăng từ `39` lên **`108`** bản ghi toàn tập thô).
2. **Sửa lỗi cắt đoạn nháp & bóc tách diện tích đứng ruộng lớn nhất trong VFA:** Sử dụng `re.finditer` quét toàn bộ các khối mô tả bệnh trong Phần II, bổ sung kiểm định tự động **168/168 bản tin tuần VFA đều phát hiện $\ge 1$ khối SVGH** (`0` bản tin lỗi định dạng); đồng thời bóc tách giai đoạn sinh trưởng theo **diện tích đứng ruộng lớn nhất (`ha`)** ở mục `2.1. Bắc Bộ` và `2.4. Nam Bộ` làm cột tham khảo kiểm chứng lịch mùa vụ.
3. **Kiểm soát độ lệch đưa tin vùng ĐBSH (`Reporting Bias`):** Thu thập bổ sung 89 văn bản miền Bắc, bóc tách cô lập vùng nội dung chính (cắt bỏ danh sách *"Tin khác / Tin liên quan"* ở thanh bên để không khớp nhầm tên bệnh) và gắn cặp thuộc tính truy vết **`nguon_nhan`** (`vfa`, `chi_cuc_tinh`, `bao_chi`) cùng **`do_tin_cay_nhan`** (`cao` cho toàn bộ tuần giám sát trọng tâm ĐBSCL, các tuần ĐBSH có ghi nhận bệnh hoặc có thông báo định kỳ của Chi cục tỉnh; `thap` cho các tuần ĐBSH chỉ có bản tin quốc gia VFA không nhắc tên tỉnh).

---

## 3. Tổng hợp Thành Một File Dữ liệu Thô Thống nhất (`08_bo_du_lieu_tong_hop_giua_ky/`)

Script [`scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py) ghép nối nguyên trạng các phân hệ bảng (`01, 02, 03, 04, 05, 07`) thành **1 tệp CSV thô duy nhất**:
* **Đường dẫn:** [`data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv)
* **Kích thước:** **`1.060 dòng × 98 cột`** (gộp `1.008` dòng bản tin định kỳ hàng tuần VFA + `52` dòng sự kiện/thông báo từ Chi cục TT&BVTV tỉnh và báo chí).

### Logic code tổng hợp & Chống lệch Huấn luyện – Triển khai (`Train–Serve Skew`)
* **Module tính đặc trưng dùng chung [`src/tinh_dac_trung.py`](file:///d:/Nhóm_máy_học_ứng_dụng/src/tinh_dac_trung.py):** Toàn bộ công thức tính số giờ ướt lá ban đêm (`20h–08h, RH >= 90%`), tổng hợp 21 biến khí tượng cửa sổ trượt **7 ngày** (`[t0 - 7 .. t0 - 1]`, kích hoạt cấp tính) & **14 ngày** (`[t0 - 14 .. t0 - 1]`, chu kỳ ủ bệnh), mã hóa lượng giác `sin/cos` và nội suy `DAS` sang 5 giai đoạn chuẩn được đóng gói vào một module Python duy nhất dùng chung cho cả script tổng hợp, Notebook và ứng dụng dự báo sau này.
* **4 cờ bệnh cùng kỳ năm trước (`YoY Disease Lag`):** Thay thế cột chuỗi đơn nhãn cũ bằng 4 cờ nhị phân `cung_ky_co_dao_on`, `cung_ky_co_bac_la`, `cung_ky_co_kho_van`, `cung_ky_co_lem_lep` tính theo phép hợp `OR` trên cửa sổ 3 tuần `[W-1, W, W+1]` của năm `T-1` (cách hiện tại 51–53 tuần về quá khứ), đi kèm cờ **`cung_ky_khong_co_du_lieu`** (`1` nếu năm trước chưa có bản ghi lịch sử, để trống `NaN` ở file thô nhằm thực hiện điền khuyết minh bạch bằng code trong Notebook P1).

```python
# Trích đoạn dùng chung module src/tinh_dac_trung.py và tính 4 cờ bệnh cùng kỳ năm trước [W-1, W, W+1]
om_feats = tinh_dac_trung_thoi_tiet_7_14_ngay(om_daily[pid], base_r["ngay_bat_dau_tuan"], empty_value="")

cand_keys = get_prev_year_3week_keys(pid, yr_int, wk_int)
found_prev = [hist_multilabel[ck] for ck in cand_keys if ck in hist_multilabel]
if found_prev:
    yoy_missing = 0
    yoy_do = int(any(x["co_dao_on"] for x in found_prev))
    yoy_bl = int(any(x["co_bac_la"] for x in found_prev))
    yoy_kv = int(any(x["co_kho_van"] for x in found_prev))
    yoy_ll = int(any(x["co_lem_lep"] for x in found_prev))
```

---

## 4. Quá trình Đọc, Khám phá (EDA) & Làm sạch Dữ liệu Thô Đa nhãn

Toàn bộ mã nguồn đọc, trực quan hóa, làm sạch và đóng gói `Pipeline` được viết và chạy thực tế trong Notebook [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](file:///d:/Nhóm_máy_học_ứng_dụng/notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb) (`23` ô Markdown & Code).

### 4.1. Kết quả đọc và chẩn đoán dữ liệu thô (`1.060 dòng × 98 cột`)
* **Phân bố theo năm:** Gồm **`19` dòng lịch sử rời rạc trước 2021** (`2010`: 4, `2014`: 2, `2015`: 2, `2017`: 1, `2018`: 6, `2019`: 2, `2020`: 2) và **`1.041` dòng liên tục giai đoạn `2021–2026`** (`2021`: 172, `2022`: 248, `2023`: 275, `2024`: 251, `2025`: 72, `2026`: 23).
* **Giá trị rỗng (`NaN`) tự nhiên:** `15` dòng báo chí trước năm 2019 bị rỗng toàn bộ các cột thời tiết (do chuỗi ERA5/NASA kéo từ `01/01/2019`); **`263` dòng đầu chuỗi** bị trống 4 cột `cung_ky_co_*` (đã đánh dấu `cung_ky_khong_co_du_lieu = 1`); `mua_vu_goi_dau` trống `866` ô ở các tuần không gối vụ; `giai_doan_lua_ghi_nhan_tho` trống `45` ô.
* **Trùng lặp khóa đa nguồn:** `0` dòng trùng hoàn toàn, nhưng có **`26` dòng trùng khóa `(ma_tinh, nam, tuan_trong_nam)`** trên toàn bảng (`23` dòng trong giai đoạn canh tác `2021+`) khi bản tin tuần VFA và thông báo Chi cục tỉnh/báo chí cùng phản ánh một tỉnh trong cùng tuần.
* **Tuần không trồng lúa & Đồng nhiễm đa bệnh:** Có **`88` dòng thuộc `Nghi_dong`** (`87` dòng ở giai đoạn `2021+`). Đặc biệt, trong `575` dòng có phát sinh bệnh của file thô, có tới **`455` dòng (`79,1%`) ghi nhận từ 2 đến 4 bệnh xuất hiện đồng thời** (`1 bệnh`: 120, `2 bệnh`: 201, `3 bệnh`: 244, `4 bệnh`: 10) — chứng minh thiết kế Đa nhãn là bắt buộc về mặt sinh học.

### 4.2. Pipeline 7 Bước Làm sạch & Chuẩn hóa Dữ liệu bằng Code

```python
# Tóm tắt logic làm sạch cốt lõi trong Phần C của Notebook P1
# Bước 1 & 2: Lọc chuỗi liên tục >= 2021 (1.060 -> 1.041) và bỏ tuần Nghi_dong ĐBSH (1.041 -> 954)
df_step1 = df_raw[df_raw['nam'] >= 2021].copy()
df_step2 = df_step1[df_step1['mua_vu_chinh'] != 'Nghi_dong'].copy()

# Bước 3: Hợp nhất dòng trùng khóa (ma_tinh, nam, tuan_trong_nam) bằng phép hợp logic OR (max) trên 4 cờ bệnh (954 -> 931)
# Gộp danh sách nguồn vào `nguon_nhan` và nâng `do_tin_cay_nhan = 'cao'` nếu có ít nhất 1 nguồn xác thực cao
df_clean = df_step2.groupby(['ma_tinh', 'nam', 'tuan_trong_nam'], as_index=False).agg(agg_rules)

# Bước 4: Chuẩn hóa đúng 5 giai đoạn sinh trưởng từ lịch mùa vụ chuẩn (không trộn chữ tiếng Việt từ bản tin)
df_clean['giai_doan_lua'] = df_clean['giai_doan_chuan'].astype(str).str.strip()
assert set(df_clean['giai_doan_lua']) <= {'Ma', 'De_nhanh', 'Lam_dong', 'Tro', 'Chin'}

# Bước 5: Điền khuyết có kiểm soát - điền 0 cho 4 cờ bệnh năm trước ở đầu chuỗi kèm cờ cung_ky_khong_co_du_lieu = 1
df_clean['mua_vu_goi_dau'] = df_clean['mua_vu_goi_dau'].replace('', 'Khong_goi_vu')
for col in ['cung_ky_co_dao_on', 'cung_ky_co_bac_la', 'cung_ky_co_kho_van', 'cung_ky_co_lem_lep']:
    df_clean[col] = df_clean[col].fillna(0).astype(int)

# Bước 6: Mã hóa chu kỳ tuần (1-52) & tháng (1-12) bằng lượng giác sin/cos từ module dùng chung
cyc_df = pd.DataFrame([ma_hoa_chu_ky_thoi_gian(w, m) for w, m in zip(df_clean['tuan_trong_nam'], df_clean['thang_uoc_tinh'])])
```

* **Cách điền khuyết & Lọc bỏ cột rò rỉ / trùng lặp (Bước 5 – Bước 7):**
  * **Không nội suy nhân tạo bất kỳ biến khí tượng nào:** Sau khi lọc `nam >= 2021`, toàn bộ **29 biến khí tượng liên tục** (`6` biến 7 ngày + `15` biến 14 ngày + `8` biến cùng kỳ năm trước) đầy đủ `100%` từ chuỗi tái phân tích ERA5.
  * **Xử lý năm đầu chuỗi không có lịch sử bệnh năm trước:** Điền `0` cho 4 cột `cung_ky_co_*` và giữ cột chỉ báo **`cung_ky_khong_co_du_lieu`** (`1` cho `221` dòng đầu chuỗi, `0` cho `710` dòng đã có lịch sử) để mô hình không đánh đồng *"chưa có dữ liệu năm trước"* với *"năm trước xác thực không bệnh"*.
  * **Cắt bỏ triệt để các nhóm cột gây sai lệch:** Loại bỏ toàn bộ cột văn bản hậu nghiệm (`tat_ca_benh_ghi_nhan_tho`, `dien_tich_nhiem_ghi_nhan_ha_tho`, `giai_doan_lua_ghi_nhan_tho`...), 8 cột thời tiết trong tuần hiện tại (`om_tuan_*`), 9 cột vệ tinh đối chứng (`nasa_*`), **8 cột cấp nhiễm giống trung bình vùng** (`cap_nhiem_*` — do chỉ mang 1 hằng số cho mỗi vùng) và các cột vị trí trùng lặp 100% với mã tỉnh (`vi_do`, `kinh_do`, `ma_vung`, `so_vu_lua_moi_nam`). Tập đặc trưng gốc còn lại đúng **`43` cột sạch** (`4` phân loại + `6` cờ nhị phân + `4` chu kỳ `sin/cos` + `29` khí tượng).

---

## 5. Chứng minh Quy trình Làm sạch là Đúng đắn & Hợp lý

Quá trình làm sạch được chứng minh bằng **5 bằng chứng định lượng và kiểm chứng tự động** trong Notebook P1:

1. **Bằng chứng 1 — Kiểm chứng tự động bằng `assert` (`0` ô khuyết, `0` trùng khóa, đúng `5` giai đoạn, `0` cột hằng số):**
   * Trên toàn bộ `931` dòng sạch (`du_lieu_sach_day_du.csv`): `0` ô `NaN`, `0` cặp trùng `(ma_tinh, nam, tuan_trong_nam)`, và cột `giai_doan_lua` chỉ nhận đúng 5 giá trị chuẩn (`De_nhanh`: 227, `Lam_dong`: 206, `Tro`: 201, `Chin`: 171, `Ma`: 126) — triệt tiêu hoàn toàn lỗi 18 cách viết hoa/thường gây rò rỉ nhãn trước đây.
2. **Bằng chứng 2 — Kiểm định thực nghiệm tỉ lệ khớp lịch mùa vụ chuẩn với giai đoạn thực tế trong bản tin:**
   * Đối chiếu cột `giai_doan_lua` (từ bảng quy tắc 52 tuần) với giai đoạn có diện tích đứng ruộng lớn nhất bóc tách từ Phần I.2 bản tin VFA trên `916` tuần-tỉnh có số liệu:
     * **Tại ĐBSH (`419` dòng):** Tỉ lệ khớp chính xác tuyệt đối đạt **`55,8%`**, và khớp trong phạm vi **$\pm 1$ giai đoạn sinh trưởng liền kề đạt `93,3%`** (do lịch thời vụ 2 vụ Chiêm Xuân – Vụ Mùa tại miền Bắc gieo cấy tập trung, đồng nhất cao).
     * **Tại ĐBSCL (`497` dòng):** Tỉ lệ khớp chính xác đạt **`36,2%`**, và khớp trong **$\pm 1$ giai đoạn liền kề đạt `71,6%`** (phản ánh đúng thực tế mục `2.4. Các tỉnh Nam Bộ` của VFA gộp chung 13 tỉnh từ vùng đầu nguồn *An Giang, Đồng Tháp* xuống giống sớm hơn vùng ven biển *Sóc Trăng, Bạc Liêu* từ 3–4 tuần).
3. **Bằng chứng 3 — Heatmap Ma trận Tương quan chứng minh loại bỏ đa cộng tuyến `nasa_*`:**
   * Biểu đồ **B1 (Heatmap Pearson)** cho thấy tương quan tuyến tính giữa `om_14ngay_*` và `nasa_14ngay_*` trên nhiệt độ, độ ẩm, bức xạ đạt **`r = 0.87 – 0.99`**, khẳng định hai nguồn khí tượng độc lập đo đạc nhất quán nhưng gây đa cộng tuyến mạnh nếu giữ đồng thời.
4. **Bằng chứng 4 — Biểu đồ Box Plot, Histogram/KDE & Pairplot khớp cơ chế bệnh học 14 ngày:**
   * Các biểu đồ **B2–B5** trên tập nhãn tin cậy cao (`601` dòng, trong đó **`80,7%` số dòng có bệnh là đồng nhiễm $\ge 2$ bệnh**) xác nhận sự phân hóa rõ rệt giữa nhóm dương tính (`1`) và âm tính (`0`) theo tổng giờ ướt lá ban đêm (`co_dao_on`), tổng lượng mưa & gió giật (`co_bac_la`), nền nhiệt độ cao (`co_kho_van`) và độ ẩm kéo dài (`co_lem_lep`).
5. **Bằng chứng 5 — Chia tập theo Ranh giới Tuần Thời gian (`Temporal Split`) & Đóng gói `sklearn.Pipeline` chỉ `fit` trên `X_train`:**
   * Trên tập huấn luyện/kiểm thử chính **`do_tin_cay_nhan == 'cao'` (`601` dòng: `500` ĐBSCL + `101` ĐBSH)**, dữ liệu được cắt theo ranh giới thời gian tại **`(Năm 2024, Tuần 26)`**:
     * **Tập Train:** **`479 dòng` (`79,7%`)** — từ `(2021, W1)` đến `(2024, W25)`. Số mẫu dương tính: `co_dao_on = 219`, `co_bac_la = 342`, `co_kho_van = 96`, `co_lem_lep = 352`.
     * **Tập Test:** **`122 dòng` (`20,3%`)** — từ `(2024, W26)` đến `(2026, W40)`. **Cả 4 bệnh đều có mẫu dương tính để đánh giá:** `co_dao_on = 83`, `co_lem_lep = 72`, `co_bac_la = 67`, `co_kho_van = 7` *(khắc phục hoàn toàn lỗi `0` mẫu Khô vằn và chỉ `6` mẫu Bạc lá ở phiên bản đơn nhãn cũ)*.
   * Bộ tiền xử lý `Pipeline` (`ColumnTransformer` gồm `StandardScaler` + `OneHotEncoder(handle_unknown='ignore')` nối tiếp `VarianceThreshold(0.0)`) **chỉ `fit` trên `X_train_raw`**, sinh ra đúng **`60` cột đặc trưng số** (`0` cột phương sai bằng 0) và đã vượt qua bài kiểm thử truyền hạng mục lạ khi dự báo thực tế mà không lệch số cột.

---

## 6. Tổng hợp Tất cả Các Tệp Mã nguồn Đã Chạy Thực tế

| STT | Tên tệp mã nguồn | Mục đích & Kết quả thực thi đã xác nhận |
| :-: | :--- | :--- |
| 1 | [`src/tinh_dac_trung.py`](file:///d:/Nhóm_máy_học_ứng_dụng/src/tinh_dac_trung.py) | Module dùng chung cho cả quá trình tạo dữ liệu/huấn luyện và App dự báo: tính giờ ướt lá ban đêm, cửa sổ 7 & 14 ngày, lượng giác `sin/cos`, nội suy `DAS` sang 5 giai đoạn chuẩn. |
| 2 | [`scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/01_tao_vi_tri_dia_ly_va_lich_mua_vu.py) | Tạo tọa độ 6 vựa lúa, 64 huyện ánh xạ sáp nhập 2025, ngưỡng 5 bệnh và chuẩn hóa cột `giai_doan_chuan` (5 giai đoạn) trên lịch mùa vụ 104 dòng. |
| 3 | [`scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/02_keo_thoi_tiet_va_tinh_cung_ky.py) | Kéo `17.346` dòng Open-Meteo, `17.346` dòng NASA POWER (`2019–2026`) và tính `2.166` dòng thời tiết cùng kỳ năm trước `[W-1, W, W+1]`. |
| 4 | [`scripts/03_tai_du_lieu_quoc_te_zenodo.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/03_tai_du_lieu_quoc_te_zenodo.py) | Tải 3 bộ dữ liệu đối chiếu quốc tế từ Zenodo API (`21972083`, `10399258`, `7000146`). |
| 5 | [`scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/04_thu_thap_ban_tin_dich_hai_viet_nam.py) | Bóc tách đa nhãn 168 bản tin VFA (`1.008` dòng, pass 100% kiểm định khối bệnh), thu thập bổ sung `89` văn bản ĐBSH và trích xuất `52` bản ghi Chi cục tỉnh & báo chí kèm `nguon_nhan`, `do_tin_cay_nhan`. |
| 6 | [`scripts/05_tao_du_lieu_giong_lua_va_canh_tac.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/05_tao_du_lieu_giong_lua_va_canh_tac.py) | Tạo bảng 22 giống lúa IRRI 1–9, 15 mốc ngày gieo sạ (`DAS` đồng bộ 5 giai đoạn chuẩn) & 11 hệ số canh tác. |
| 7 | [`scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py`](file:///d:/Nhóm_máy_học_ứng_dụng/scripts/06_tong_hop_bo_du_lieu_tho_giua_ky.py) | Tổng hợp file thô [`bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/08_bo_du_lieu_tong_hop_giua_ky/bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv) (`1.060 × 98`), tính 4 cờ bệnh cùng kỳ năm trước `cung_ky_co_*` và `cung_ky_khong_co_du_lieu`. |
| 8 | [`notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`](file:///d:/Nhóm_máy_học_ứng_dụng/notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb) | Thực thi trọn vẹn 23 ô (EDA đa nhãn, 5 biểu đồ, 7 bước làm sạch + kiểm chứng R6, Temporal Split, `sklearn.Pipeline`) và xuất bộ tệp sạch vào `09_du_lieu_sach_huan_luyen/`. |

---

## 7. Bộ Dữ liệu Sạch Đa nhãn Hoàn thành (`data/09_du_lieu_sach_huan_luyen/`)

Thư mục [`data/09_du_lieu_sach_huan_luyen/`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/) đã sẵn sàng cho giai đoạn huấn luyện mô hình với **9 tệp chuẩn hóa** (`0` ô trống, `0` cột hằng số):

| Tên tệp đầu ra | Kích thước | Mục đích sử dụng ở Giai đoạn Huấn luyện Mô hình (`Notebook P2`) |
| :--- | :---: | :--- |
| [`du_lieu_sach_day_du.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/du_lieu_sach_day_du.csv) | `931 dòng × 54 cột` | Bảng sạch tổng thể (gồm `601` dòng `do_tin_cay_nhan = 'cao'` và `330` dòng `'thap'`, kèm `7` cột quản lý + `43` đặc trưng gốc + `4` nhãn bệnh), dùng chạy kiểm định chéo `TimeSeriesSplit`, đánh giá tách vùng và thử nghiệm so sánh độ tin cậy nhãn. |
| [`X_train.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/X_train.csv) & [`X_test.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/X_test.csv) | `479 × 60` & `122 × 60` | Ma trận đặc trưng tập nhãn tin cậy cao đã `OneHotEncoder` (chưa scale, chỉ `fit` trên Train), dành cho các mô hình cây (`Random Forest`, `XGBoost`, `LightGBM`, `CatBoost`). |
| [`X_train_scaled.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/X_train_scaled.csv) & [`X_test_scaled.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/X_test_scaled.csv) | `479 × 60` & `122 × 60` | Ma trận đặc trưng đã qua `StandardScaler` + `OneHotEncoder` + `VarianceThreshold(0.0)` (chỉ `fit` trên Train), dành cho `Logistic Regression`, `SVM`, `MLP`. |
| [`y_train.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/y_train.csv) & [`y_test.csv`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/y_test.csv) | `479 × 4` & `122 × 4` | Ma trận **4 nhãn mục tiêu nhị phân đa nhãn**: `co_dao_on`, `co_bac_la`, `co_kho_van`, `co_lem_lep`. |
| [`bo_tien_xu_ly_pipeline.joblib`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/bo_tien_xu_ly_pipeline.joblib) | Đối tượng `joblib` | Đóng gói nguyên khối `pipeline_scaled` và `pipeline_unscaled` đã `fit` trên `X_train` để nạp trực tiếp khi huấn luyện và triển khai App. |
| [`cau_hinh_dac_trung_va_chia_tap.json`](file:///d:/Nhóm_máy_học_ứng_dụng/data/09_du_lieu_sach_huan_luyen/cau_hinh_dac_trung_va_chia_tap.json) | Cấu hình `JSON` | Lưu danh sách cột chuẩn cho 3 cấu hình thực nghiệm Ablation (`C0`, `C1`, `C2`) và mốc cắt thời gian `(2024, Tuần 26)`. |

---

## 8. Hạn chế Dữ liệu Hiện tại & Hướng Xử lý ở Giai đoạn Huấn luyện Tiếp theo (`Notebook P2`)

Để đảm bảo tính trung thực khoa học và độ tin cậy thực tế của mô hình ở giai đoạn tiếp theo, nhóm ghi nhận rõ **4 hạn chế khách quan của dữ liệu** cùng thiết kế thực nghiệm khắc phục tương ứng:

1. **Độ lệch nguồn bản tin tại vùng ĐBSH (`Reporting Bias`):** Do các cổng thông tin Sở NN&PTNT cũ tại Thái Bình, Nam Định, Hải Dương ngừng hoạt động sau sáp nhập 07/2025 và các cổng mới chỉ công bố văn bản PDF/công văn rời rạc (chưa đủ $\ge 1$ năm bản tin tuần liên tục cho từng tỉnh), vùng ĐBSH hiện có `101` dòng nhãn tin cậy cao (`nam_dinh`: 45, `thai_binh`: 43, `hai_duong`: 13) và `330` dòng tuần VFA không nhắc tên tỉnh (`do_tin_cay_nhan = 'thap'`).
   * *Hướng xử lý ở P2:* Giữ 2 vùng trong mô hình nhưng **huấn luyện chính trên `601` dòng `do_tin_cay_nhan = 'cao'`**, báo cáo kết quả tách riêng từng vùng (`ĐBSCL` vs. `ĐBSH`), và chạy thêm **thử nghiệm phụ trên toàn bộ `931` dòng (`cao + thap`)** để đối chứng định lượng.
2. **Chống hiện tượng mô hình "học nhớ mã tỉnh" thay vì học từ thời tiết (`Location Ablation`):**
   * *Hướng xử lý ở P2:* Chạy so sánh bắt buộc 3 cấu hình đặc trưng trên cùng thiết kế kiểm định chéo thời gian: **C0** (*Baseline chỉ có `ma_tinh` + mùa vụ + chu kỳ tuần, không có thời tiết*), **C1** (*Đầy đủ thời tiết + mùa vụ + cùng kỳ + `ma_tinh`*) và **C2** (*Bỏ hoàn toàn `ma_tinh`, chỉ học thuần túy từ khí tượng – sinh học*). Chọn cấu hình theo **PR-AUC trung bình 4 bệnh (Macro PR-AUC)**; nếu C1 và C2 chênh lệch `< 0,02` thì ưu tiên chọn **C2** để mô hình tổng quát hóa tốt nhất theo thời tiết.
3. **Quy mô tập Test cố định ở các năm cuối (`2025–2026`) còn gọn (`122` dòng, riêng `co_kho_van` có `7` mẫu dương tính trên Test):**
   * *Hướng xử lý ở P2:* Sử dụng **kiểm định chéo theo chuỗi thời gian (`TimeSeriesSplit` theo tuần / `Leave-One-Year-Out`)** làm kết quả đánh giá chính thức (đo `PR-AUC`, `F1-Score`, `Recall` từng bệnh, `Macro-F1` và `Hamming Loss`, kết hợp `class_weight='balanced'` và tối ưu ngưỡng xác suất riêng cho từng bệnh); tập Test cố định `(2024-W26 .. 2026)` đóng vai trò kiểm chứng bổ trợ.
4. **Khác biệt độ phân giải không gian (Nhãn cấp tỉnh / Lưới ERA5 ~9 km vs. Thửa ruộng cụ thể):**
   * *Hướng xử lý khi triển khai:* Giao diện cảnh báo sẽ nêu rõ xác suất của mô hình ML là **"Nguy cơ dịch bệnh nền cấp tỉnh trong tuần"**; phần điều chỉnh theo giống lúa (thang IRRI 1–9), ngày gieo sạ (`DAS`) và chế độ phân đạm/mực nước được trình bày minh bạch là **tầng hiệu chỉnh quy tắc chuyên gia nông học**.
