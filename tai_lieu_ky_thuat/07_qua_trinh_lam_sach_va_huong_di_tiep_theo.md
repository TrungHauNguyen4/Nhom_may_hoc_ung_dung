# TÀI LIỆU KỸ THUẬT 07: QUÁ TRÌNH LÀM SẠCH, XUẤT DỮ LIỆU & HƯỚNG ĐI TIẾP THEO

Tài liệu này ghi lại chi tiết toàn bộ quá trình **chuẩn bị, khám phá, làm sạch và xuất dữ liệu sạch** đã thực hiện bằng ngôn ngữ **tiếng Việt dễ hiểu**, giúp tất cả thành viên trong nhóm nắm rõ: **code nằm ở đâu, từng bước làm gì, ý nghĩa các file dữ liệu sạch đầu ra và bước tiếp theo cần làm gì**.

---

## 1. Giải thích Các Thuật ngữ Kỹ thuật Sang Tiếng Việt Dễ hiểu

| Thuật ngữ trong code / báo cáo | Hiểu đơn giản bằng Tiếng Việt |
| :--- | :--- |
| **EDA (Exploratory Data Analysis)** | **Phân tích khám phá dữ liệu:** Dùng bảng thống kê và biểu đồ (hộp, cột, nhiệt) để "nhìn" xem dữ liệu có bị lỗi, rỗng hay có quy luật gì trước khi đưa vào máy học. |
| **Giá trị khuyết (`NaN` / `Null`)** | **Ô bị trống:** Những ô chưa có số liệu (ví dụ bài báo cũ không ghi giai đoạn lúa). |
| **Điền khuyết (`Imputation`)** | **Lấp ô trống có căn cứ:** Thay vì xóa bỏ dòng bị thiếu một vài ô, ta lấy giá trị hợp lý từ bảng tham chiếu điền vào. |
| **Trùng lặp (`Duplicates`)** | **Dữ liệu bị lặp:** Một tỉnh trong cùng một tuần bị ghi nhận 2 lần (vừa từ bản tin tuần, vừa từ bài báo thời sự). |
| **Đa cộng tuyến (`Multicollinearity`)** | **Các cột nói cùng một thông tin:** Ví dụ nhiệt độ của Open-Meteo và nhiệt độ của vệ tinh NASA giống nhau tới 95%. Giữ cả hai sẽ làm mô hình bị rối và dư thừa. |
| **Rò rỉ dữ liệu (`Data Leakage`)** | **Cho mô hình "nhìn trộm đáp án":** Nếu giữ lại cột `diện tích nhiễm (ha)` hoặc `thời tiết trong tuần đang phát bệnh` để dự báo sớm thì máy sẽ học vẹt, khi ra thực tế chưa có số liệu đó sẽ bị sai. |
| **Ngoại lai (`Outliers`)** | **Giá trị quá cao hoặc quá thấp bất thường** so với phần còn lại (ví dụ một trận bão có lượng mưa rất lớn). |
| **Mã hóa (`One-Hot Encoding` & `LabelEncoder`)** | **Đổi chữ sang số:** Máy tính không hiểu chữ `"Dong_Xuan"` hay `"Dao_on"`, nên phải đổi tên bệnh sang số `0, 1, 2, 3, 4` (`LabelEncoder`) và tách các cột chữ thành các cột `0 / 1` (`One-Hot Encoding`). |
| **Chuẩn hóa thang đo (`StandardScaler`)** | **Đưa mọi con số về cùng một mặt bằng:** Ví dụ `lượng mưa` lên tới `300 mm` còn `độ ẩm đất` chỉ là `0.3`. Chuẩn hóa giúp các cột đều có trung bình `0` và độ lệch chuẩn `1` để thuật toán không bị thiên vị cột có số lớn. |
| **Chia tập theo thời gian (`Temporal Split`)** | **Lấy quá khứ để dạy, lấy tương lai để thi:** Dùng ~80% dữ liệu các năm trước (`2021–2024`) để dạy mô hình (`Train`), rồi dùng ~20% dữ liệu mới nhất (`2024–2026`) để kiểm tra (`Test`). |

---

## 2. Cấu trúc Thư mục & Vị trí Code Đã Tạo

### 2.1. Các tệp và thư mục mới được bổ sung
```text
Nhóm_máy_học_ứng_dụng/
├── requirements.txt                                        # Danh sách các gói thư viện Python cần cài để cả nhóm chạy chung
├── notebooks/
│   └── P1_Chuanbi_dulieu_benh_lua.ipynb                    # Toàn bộ code Khám phá (EDA), Làm sạch & Xuất dữ liệu sạch
└── data/
    ├── 01_vi_tri_dia_ly/ ... 07_giong_lua_va_canh_tac/     # 7 thư mục dữ liệu nguồn gốc (giữ nguyên làm bằng chứng)
    ├── 08_bo_du_lieu_tong_hop_giua_ky/                     # File tổng hợp thô đầu vào (1.046 dòng × 86 cột)
    └── 09_du_lieu_sach_huan_luyen/                         # THƯ MỤC DỮ LIỆU SẠCH ĐẦU RA (7 file CSV)
        ├── du_lieu_sach_day_du.csv                         # Bảng sạch đầy đủ (921 dòng × 48 cột, chưa mã hóa chữ)
        ├── X_train.csv                                     # Dữ liệu đầu vào tập Huấn luyện (743 dòng × 82 cột số)
        ├── X_test.csv                                      # Dữ liệu đầu vào tập Kiểm tra (178 dòng × 82 cột số)
        ├── X_train_scaled.csv                              # Bản X_train đã chuẩn hóa thang đo (StandardScaler)
        ├── X_test_scaled.csv                               # Bản X_test đã chuẩn hóa thang đo (StandardScaler)
        ├── y_train.csv                                     # Đáp án (nhãn bệnh) của tập Huấn luyện (743 dòng)
        └── y_test.csv                                      # Đáp án (nhãn bệnh) của tập Kiểm tra (178 dòng)
```

---

## 3. Giải thích Chi tiết Từng Dòng Code trong `notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb`

Toàn bộ mã nguồn làm sạch nằm trong tệp **[notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb](file:///d:/Nhóm_máy_học_ứng_dụng/notebooks/P1_Chuanbi_dulieu_benh_lua.ipynb)** (gồm 19 ô, trong đó có 14 ô code thực thi). Dưới đây là giải thích chi tiết tác dụng của từng dòng lệnh:

---

### Phần A: Khởi tạo Môi trường, Nạp Dữ liệu & Khám phá Sơ bộ

#### Ô Code 2 — Nhập thư viện & Tự động định vị thư mục dự án
```python
from pathlib import Path                        # Thư viện xử lý đường dẫn tệp tương thích mọi hệ điều hành (Windows/Mac/Linux)
import numpy as np                              # Thư viện tính toán mảng số học
import pandas as pd                             # Thư viện đọc, lọc và xử lý dữ liệu dạng bảng (DataFrame)
import matplotlib.pyplot as plt                 # Thư viện vẽ biểu đồ nền tảng
import seaborn as sns                           # Thư viện vẽ biểu đồ thống kê đẹp mắt (Boxplot, Heatmap, Pairplot)
from sklearn.preprocessing import StandardScaler, LabelEncoder  # Công cụ chuẩn hóa thang đo số & đổi nhãn chữ thành số

pd.set_option('display.max_columns', 50)        # Cho phép hiển thị tối đa 50 cột khi in bảng (không bị ẩn dấu ...)
pd.set_option('display.width', 140)             # Mở rộng chiều ngang hiển thị bảng trên màn hình
sns.set_theme(style='whitegrid')                # Cài đặt nền trắng có lưới mờ cho toàn bộ biểu đồ

cwd = Path.cwd().resolve()                      # Lấy đường dẫn tuyệt đối của thư mục đang mở Notebook
PROJECT_ROOT = next((p for p in [cwd, *cwd.parents] if (p / 'data').exists()), None)
# -> Tự động tìm ngược lên các thư mục cha để thấy thư mục chứa 'data/' (giúp chạy tốt dù mở từ gốc hay từ notebooks/)
if PROJECT_ROOT is None:
    raise FileNotFoundError("Không tìm thấy thư mục data/ trong cây thư mục hiện tại.") # Báo lỗi rõ nếu mở sai nơi

RAW_CSV_PATH = PROJECT_ROOT / 'data' / '08_bo_du_lieu_tong_hop_giua_ky' / 'bo_du_lieu_tong_hop_du_bao_benh_lua_tho.csv'
# -> Đường dẫn tới tệp dữ liệu thô đầu vào (1.046 dòng x 86 cột)
CLEAN_OUT_DIR = PROJECT_ROOT / 'data' / '09_du_lieu_sach_huan_luyen'
# -> Đường dẫn thư mục sẽ lưu 7 tệp dữ liệu sạch đầu ra
CLEAN_OUT_DIR.mkdir(parents=True, exist_ok=True) # Tự tạo thư mục 09_du_lieu_sach_huan_luyen nếu chưa có

print("Thư mục gốc dự án:", PROJECT_ROOT)       # In ra để kiểm tra đã nhận đúng thư mục gốc chưa
print("Đường dẫn dữ liệu thô:", RAW_CSV_PATH)   # In đường dẫn file thô
```

#### Ô Code 3, 4, 5 — Đọc bảng thô & Xem cấu trúc tổng quát
```python
# Ô Code 3:
df_raw = pd.read_csv(RAW_CSV_PATH, encoding='utf-8-sig') # Đọc file CSV thô, dùng utf-8-sig để không lỗi font tiếng Việt
print(f"Kích thước dữ liệu thô: {df_raw.shape[0]} dòng × {df_raw.shape[1]} cột") # In số dòng (1046) và số cột (86)
df_raw.head(5)                                  # Hiển thị 5 dòng đầu tiên để quan sát trực quan

# Ô Code 4:
df_raw.info()                                   # Liệt kê tên 86 cột, số lượng giá trị không rỗng và kiểu dữ liệu (int, float, str)

# Ô Code 5:
df_raw.describe().T.head(20)                    # Tính trung bình, độ lệch chuẩn, min, max, tứ phân vị rồi xoay ngang (.T) xem 20 cột đầu
```

#### Ô Code 6 — Chẩn đoán 5 vấn đề của dữ liệu thô
```python
null_counts = df_raw.isnull().sum()             # Đếm số ô bị trống (NaN) trong từng cột
print(null_counts[null_counts > 0])             # Chỉ in ra những cột thực sự có ô trống

print("Số dòng trùng lặp hoàn toàn:", df_raw.duplicated().sum()) # Kiểm tra 2 dòng có giống hệt nhau 100% không (kết quả: 0)
dup_key_cnt = df_raw.duplicated(subset=['ma_tinh', 'nam', 'tuan_trong_nam']).sum()
# -> Đếm số dòng bị trùng khóa nghiệp vụ (cùng 1 tỉnh, 1 năm, 1 tuần nhưng có 2 nguồn báo cáo -> kết quả: 23)
print("Số dòng trùng lặp theo khóa (ma_tinh, nam, tuan_trong_nam):", dup_key_cnt)

print(df_raw['nam'].value_counts().sort_index())               # Thống kê số dòng theo từng năm (phát hiện 15 dòng lẻ 2010–2020)
print(df_raw['mua_vu_chinh'].value_counts(dropna=False))       # Thống kê mùa vụ (phát hiện 88 dòng Nghi_dong)
print(df_raw['nhan_benh_chinh_tho'].value_counts(dropna=False))# Thống kê 7 nhãn bệnh thô ban đầu (có Vang_lun chỉ 2 mẫu)
```

---

### Phần B: Trực quan hóa EDA & Kiểm chứng Đa cộng tuyến (Trước khi Cắt Cột)

#### Ô Code 8 — Vẽ Biểu đồ nhiệt (Heatmap) so sánh Open-Meteo vs. NASA POWER
```python
df_corr_check = df_raw[df_raw['nam'] >= 2021].copy() # Tạm lấy giai đoạn từ 2021 (đủ 100% số liệu thời tiết) để tính tương quan
df_corr_check['nasa_14ngay_toc_do_gio_dinh_kmh'] = df_corr_check['nasa_14ngay_toc_do_gio_dinh_ms'] * 3.6
# -> Quy đổi đơn vị tốc độ gió của NASA từ m/s sang km/h (nhân 3.6) để so sánh công bằng với Open-Meteo

corr_cols = [ ... ]                             # Danh sách 14 cột đại diện nhiệt, ẩm, mưa, gió, bức xạ từ cả 2 nguồn và 3 cửa sổ
corr_matrix = df_corr_check[corr_cols].corr()   # Tính ma trận hệ số tương quan Pearson (từ -1 đến +1)
plt.figure(figsize=(13, 10))                    # Khởi tạo khung hình kích thước 13x10 inch
sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0, linewidths=0.4)
# -> Vẽ bản đồ nhiệt kèm con số (annot=True, lấy 2 số lẻ .2f), màu xanh-đỏ quanh mốc 0
plt.title('Ma trận Tương quan Đa nguồn: Open-Meteo (7d/14d/Tuần) vs NASA POWER', fontsize=13)
plt.xticks(rotation=45, ha='right')             # Xoay nghiêng nhãn trục X 45 độ cho khỏi đè chữ
plt.tight_layout()                              # Tự căn lề gọn gàng không bị cắt chữ
plt.show()                                      # Hiển thị biểu đồ
```

#### Ô Code 9, 10, 11 — Vẽ Box Plot, Histogram + KDE và Pairplot theo 5 lớp bệnh
```python
# Ô Code 9 (Chuẩn bị bản xem trước 5 lớp & vẽ Box Plot):
df_eda = df_raw[(df_raw['nam'] >= 2021) & (df_raw['mua_vu_chinh'] != 'Nghi_dong')].copy() # Lọc tạm để vẽ biểu đồ sạch
df_eda['nhan_benh_5_lop'] = df_eda['nhan_benh_chinh_tho'].replace({'Dao_on_la': 'Dao_on', 'Dao_on_co_bong': 'Dao_on'})
df_eda = df_eda[df_eda['nhan_benh_5_lop'] != 'Vang_lun'] # Bỏ 2 dòng Vàng lùn quá hiếm khi vẽ
cols_to_check = [ ... ]                         # Chọn 8 đặc trưng khí tượng sinh học quan trọng nhất

fig, axes = plt.subplots(4, 2, figsize=(15, 18))# Tạo lưới 4 hàng x 2 cột gồm 8 ô vẽ con
axes = axes.flatten()                           # Duỗi lưới 2D thành danh sách 1D từ 0..7 để dễ lặp
for i, col in enumerate(cols_to_check):
    sns.boxplot(x='nhan_benh_5_lop', y=col, data=df_eda, ax=axes[i]) # Vẽ biểu đồ hộp so sánh 5 bệnh tại ô thứ i
    axes[i].set_title(f'Box Plot: {col}')
    axes[i].set_xlabel('Nhãn bệnh (5 lớp)')
    axes[i].tick_params(axis='x', rotation=15)
plt.tight_layout(); plt.show()

# Ô Code 10 (Vẽ Histogram & KDE):
fig, axes = plt.subplots(len(cols_to_check), 2, figsize=(13, 4 * len(cols_to_check))) # Tạo lưới 8 hàng x 2 cột
for i, col in enumerate(cols_to_check):
    sns.histplot(data=df_eda, x=col, kde=False, ax=axes[i, 0], color='steelblue')   # Cột trái: biểu đồ tần suất Histogram
    sns.kdeplot(data=df_eda, x=col, fill=True, ax=axes[i, 1], color='darkorange')   # Cột phải: đường cong mật độ KDE
plt.tight_layout(); plt.show()

# Ô Code 11 (Vẽ Pairplot):
pairplot_cols = [ ... , 'nhan_benh_5_lop']      # Chọn 5 biến khí tượng cốt lõi + cột nhãn tô màu
sns.pairplot(df_eda[pairplot_cols], hue='nhan_benh_5_lop', kind='scatter', plot_kws={'alpha': 0.55, 's': 20})
# -> Vẽ đồ thị phân tán từng cặp biến, tô màu theo 5 lớp bệnh (độ mờ alpha=0.55, kích thước chấm s=20)
plt.show()
```

---

### Phần C: Pipeline 7 Bước Làm sạch Dữ liệu Bằng Code

#### Ô Code 13 — Thực hiện Bước 1 đến Bước 4 (Lọc dòng & Chuẩn hóa nhãn)
```python
df = df_raw.copy()                              # Tạo bản sao làm việc để không làm hỏng dữ liệu thô df_raw

# Bước 1: Lọc năm >= 2021 (1.046 -> 1.031 dòng)
df = df[df['nam'] >= 2021].copy()               # Giữ lại dữ liệu từ 2021, loại 15 dòng báo chí cũ 2010–2020

# Bước 2: Lọc bỏ tuần nghỉ đông (1.031 -> 943 dòng)
df = df[df['mua_vu_chinh'] != 'Nghi_dong'].copy() # Loại bỏ 88 dòng mùa đông không trồng lúa ở miền Bắc

# Bước 3: Khử trùng lặp theo (ma_tinh, nam, tuan_trong_nam) (943 -> 923 dòng)
df['_uu_tien_vfa'] = (df['loai_nguon_ban_ghi'] == 'ban_tin_dinh_ky_tuan_vfa').astype(int)
# -> Tạo cột phụ đánh dấu 1 nếu là bản tin chính quy VFA, 0 nếu là báo chí
df = df.sort_values(
    by=['ma_tinh', 'nam', 'tuan_trong_nam', 'co_bung_phat_benh_tho', '_uu_tien_vfa'],
    ascending=[True, True, True, False, False]
) # Sắp xếp để dòng có bệnh (1) và dòng từ VFA (1) luôn đứng trên cùng trong mỗi cặp trùng
df = df.drop_duplicates(subset=['ma_tinh', 'nam', 'tuan_trong_nam'], keep='first').drop(columns=['_uu_tien_vfa'])
# -> Giữ lại dòng đầu tiên tốt nhất cho mỗi (Tỉnh, Năm, Tuần), rồi xóa cột phụ _uu_tien_vfa

# Bước 4: Chuẩn hóa nhãn mục tiêu 5 lớp (923 -> 921 dòng)
df['nhan_benh_chinh'] = df['nhan_benh_chinh_tho'].replace({
    'Dao_on_la': 'Dao_on',                      # Gộp Đạo ôn lá...
    'Dao_on_co_bong': 'Dao_on',                 # ...và Đạo ôn cổ bông thành 1 lớp chung Dao_on
})
df = df[df['nhan_benh_chinh'] != 'Vang_lun'].copy() # Loại bỏ 2 mẫu Vang_lun quá hiếm không đủ chia Train/Test
```

#### Ô Code 14 — Thực hiện Bước 5 & Bước 6 (Điền khuyết & Lọc cột chống rò rỉ)
```python
# Bước 5: Điền khuyết (Imputation)
df['giai_doan_lua'] = df['giai_doan_lua_ghi_nhan_tho'].fillna(df['giai_doan_mua_vu_tham_chieu'])
# -> Ô nào thiếu giai đoạn lúa thực tế thì lấy giai đoạn chuẩn từ lịch mùa vụ điền vào
df['mua_vu_goi_dau'] = df['mua_vu_goi_dau'].fillna('Khong_goi_vu')
# -> Ô trống ở cột gối vụ nghĩa là không gối vụ -> điền chữ 'Khong_goi_vu'
df['nhan_benh_cung_ky_nam_truoc'] = df['nhan_benh_cung_ky_nam_truoc_tho'].replace({
    'Dao_on_la': 'Dao_on',
    'Dao_on_co_bong': 'Dao_on',
}).fillna('Chua_ro') # Gộp tên bệnh năm ngoái cho đồng bộ, ô trống đầu chuỗi điền 'Chua_ro'

# Bước 6: Chọn cột đặc trưng sạch (86 cột -> 48 cột sạch)
meta_split_cols = ['nam', 'ngay_bat_dau_tuan']  # Giữ tạm 2 cột thời gian này để chia Train/Test ở Phần D
feature_cols = [ ... ]                          # Danh sách 45 cột đầu vào sạch (om_7ngay, om_14ngay, YoY Lag, Vị trí, Mùa vụ, Giống)
# -> Tự động loại bỏ: cột định danh, cột hậu nghiệm rò rỉ nhãn, om_tuan_* (trong tuần) và nasa_* (trùng lặp)
df_clean = df[meta_split_cols + feature_cols + ['nhan_benh_chinh']].copy()

assert df_clean.isnull().sum().sum() == 0       # Kiểm tra khẳng định 100% không còn bất kỳ ô NaN nào
assert (df_clean['om_14ngay_do_am_tb_phan_tram'] <= 100).all() and (df_clean['om_14ngay_do_am_tb_phan_tram'] >= 0).all()
# -> Kiểm tra hợp lý vật lý: độ ẩm phải nằm trong khoảng 0% - 100%
```

---

### Phần D: Chia Tập Thời gian, Mã hóa Số & Xuất 7 File Sạch

#### Ô Code 16 — Chia tập Train / Test theo Thứ tự Thời gian (~80/20)
```python
df_clean = df_clean.sort_values(by=['nam', 'tuan_trong_nam', 'ma_tinh']).reset_index(drop=True)
# -> Sắp xếp toàn bộ bảng sạch từ tuần cũ nhất (2021) đến tuần mới nhất (2026)

unique_weeks = df_clean[['nam', 'tuan_trong_nam']].drop_duplicates().reset_index(drop=True)
# -> Lấy danh sách các tuần duy nhất theo dòng thời gian
cut_week_idx = int(len(unique_weeks) * 0.80)    # Tìm vị trí tuần ở mốc 80% chiều dài thời gian
cut_year = int(unique_weeks.loc[cut_week_idx, 'nam'])           # Năm cắt mốc (2024)
cut_week = int(unique_weeks.loc[cut_week_idx, 'tuan_trong_nam'])# Tuần cắt mốc (29)

is_train = (df_clean['nam'] < cut_year) | ((df_clean['nam'] == cut_year) & (df_clean['tuan_trong_nam'] < cut_week))
# -> Dòng nào trước (năm 2024, tuần 29) thì vào tập Train; từ tuần 29/2024 trở đi vào tập Test (không xé lẻ 6 tỉnh cùng tuần)
train_df = df_clean[is_train].copy()            # Tập Train: 743 dòng (80.7%)
test_df = df_clean[~is_train].copy()            # Tập Test: 178 dòng (19.3%)
```

#### Ô Code 17 — Mã hóa Chữ thành Số & Chuẩn hóa Thang đo (`StandardScaler`)
```python
le = LabelEncoder()                             # Bộ mã hóa biến tên 5 bệnh thành số nguyên 0..4
y_train = pd.Series(le.fit_transform(train_df['nhan_benh_chinh']), name='nhan_benh_ma_so')
# -> Học bảng ánh xạ trên tập Train và biến đổi y_train thành số (Bac_la:0, Dao_on:1, Kho_van:2, Khong_benh:3, Lem_lep_hat:4)
y_test = pd.Series(le.transform(test_df['nhan_benh_chinh']), name='nhan_benh_ma_so')
# -> Dùng đúng bảng ánh xạ đó biến đổi y_test

cat_cols = ['ma_tinh', 'ma_vung', 'mua_vu_chinh', 'mua_vu_goi_dau', 'giai_doan_lua', 'nhan_benh_cung_ky_nam_truoc']
num_cols = [c for c in feature_cols if c not in cat_cols] # Tách riêng 39 cột số và 6 cột chữ phân loại

X_all_encoded = pd.get_dummies(df_clean[feature_cols], columns=cat_cols, drop_first=False, dtype=int)
# -> One-Hot Encoding: tách 6 cột chữ thành các cột nhị phân 0/1 (tổng cộng thành 82 cột số)
# -> Lưu ý: chỉ truyền feature_cols nên cột 'nam' và 'ngay_bat_dau_tuan' đã tự động bị loại khỏi X
X_train = X_all_encoded.loc[train_df.index].reset_index(drop=True) # Tách phần X_train (743 x 82)
X_test = X_all_encoded.loc[test_df.index].reset_index(drop=True)   # Tách phần X_test (178 x 82)

scaler = StandardScaler()                       # Khởi tạo bộ chuẩn hóa về trung bình 0, độ lệch chuẩn 1
X_train_scaled = X_train.copy()
X_test_scaled = X_test.copy()
X_train_scaled[num_cols] = scaler.fit_transform(X_train[num_cols])
# -> Chỉ học trung bình & độ lệch chuẩn trên tập Train (fit_transform) để không rò rỉ thông tin tập Test
X_test_scaled[num_cols] = scaler.transform(X_test[num_cols])
# -> Áp dụng công thức của tập Train lên tập Test (transform)
```

#### Ô Code 18 — Xuất 7 File Dữ liệu Sạch ra Đĩa
```python
df_clean.to_csv(CLEAN_OUT_DIR / 'du_lieu_sach_day_du.csv', index=False, encoding='utf-8-sig')
X_train.to_csv(CLEAN_OUT_DIR / 'X_train.csv', index=False, encoding='utf-8-sig')
X_test.to_csv(CLEAN_OUT_DIR / 'X_test.csv', index=False, encoding='utf-8-sig')
X_train_scaled.to_csv(CLEAN_OUT_DIR / 'X_train_scaled.csv', index=False, encoding='utf-8-sig')
X_test_scaled.to_csv(CLEAN_OUT_DIR / 'X_test_scaled.csv', index=False, encoding='utf-8-sig')
# -> Lưu bảng sạch đầy đủ + 4 bảng X (bản gốc cho mô hình cây & bản scaled cho SVM/MLP), không lưu chỉ số dòng (index=False)

pd.DataFrame({'nhan_benh_ma_so': y_train, 'nhan_benh_chinh': train_df['nhan_benh_chinh'].values}).to_csv(...)
pd.DataFrame({'nhan_benh_ma_so': y_test, 'nhan_benh_chinh': test_df['nhan_benh_chinh'].values}).to_csv(...)
# -> Lưu cả mã số (0..4) lẫn tên bệnh tiếng Việt cho y_train và y_test để dễ kiểm tra
```

---

## 4. Hướng đi Tiếp theo Sau khi Đã có Bộ Dữ liệu Sạch (`09_du_lieu_sach_huan_luyen/`)

Sau khi đã có 7 file sạch hoàn chỉnh, nhóm có thể chia việc triển khai tiếp **4 bước cuối để hoàn thành đồ án**:

### Bước 1: Huấn luyện & So sánh các Mô hình Học máy (`P2_Huan_luyen_mo_hinh.ipynb`)
* **Nhóm mô hình cây quyết định (dùng `X_train.csv`, `X_test.csv`):** Thử nghiệm **`Random Forest`**, **`XGBoost`**, **`LightGBM`**, **`CatBoost`**. Đây là nhóm mô hình mạnh nhất cho dữ liệu bảng, dễ giải thích đặc trưng nào ảnh hưởng mạnh nhất (`Feature Importance`).
* **Nhóm mô hình nhạy cảm thang đo (dùng `X_train_scaled.csv`, `X_test_scaled.csv`):** Thử nghiệm **`Logistic Regression`**, **`SVM`**, hoặc **`MLP (Mạng nơ-ron)`** để làm bảng đối chứng so sánh độ chính xác với nhóm cây quyết định.
* **Xử lý mất cân bằng lớp:** Bật tham số `class_weight='balanced'` vì lớp `Khong_benh` (388) nhiều gấp ~8–10 lần lớp `Lem_lep_hat` (51) và `Kho_van` (39).

### Bước 2: Đánh giá Chuyên sâu & Khắc phục Lưu ý của Tập Test
* **Chỉ số đánh giá nên dùng:** Ngoài `Accuracy` (độ chính xác tổng thể), bắt buộc phải báo cáo **`Macro F1-Score`**, **`Recall` theo từng bệnh** và **Ma trận nhầm lẫn (`Confusion Matrix`)** để thấy rõ mô hình bắt đúng bệnh nào và hay nhầm bệnh nào.
* **Lưu ý quan trọng về bệnh `Kho_van`:** Trong tập Test (`từ tuần 29/2024 – 2026`) hiện không có mẫu `Kho_van` nào (cả 39 mẫu đều nằm ở `2021 – đầu 2024`). Vì vậy, ngoài kết quả trên `X_test`, nhóm cần chạy thêm **Kiểm định chéo chuỗi thời gian (`TimeSeriesSplit` 5 lần)** trên toàn bộ `du_lieu_sach_day_du.csv` để có điểm đánh giá đầy đủ cho cả 5 bệnh.

### Bước 3: Tích hợp Bộ Cá thể hóa Thửa ruộng (Giống lúa & Ngày gieo sạ)
* Khi mô hình đã xuất ra được xác suất dự báo nền $P_{\text{ML}}$ theo tỉnh và thời tiết, viết hàm Python kết nối với thư mục `data/07_giong_lua_va_canh_tac/` (theo công thức ở Tài liệu kỹ thuật `05`):
  1. Từ `ngày dự báo - ngày gieo sạ` $\rightarrow$ tự động suy ra đúng giai đoạn sinh trưởng (`Mạ`, `Đẻ nhánh`, `Làm đòng`, `Trỗ bông`, `Chín`).
  2. Nhân điều chỉnh xác suất nền theo **cấp nhiễm bệnh của giống lúa (thang IRRI 1–9)** và **chế độ canh tác** (mật độ sạ, lượng đạm) mà người dùng nhập vào.

### Bước 4: Đóng gói Giao diện Demo Trực quan (Streamlit Web App)
* Lưu mô hình tốt nhất (ví dụ `model_du_bao_benh_lua.joblib`).
* Dựng ứng dụng web đơn giản bằng `streamlit` cho phép giảng viên và người dùng thao tác trực tiếp khi bảo vệ đồ án:
  * Chọn **Tỉnh/Huyện**, **Ngày dự báo**, **Giống lúa**, **Ngày gieo sạ** $\rightarrow$ Hệ thống tự gọi Open-Meteo API kéo thời tiết 14 ngày gần nhất $\rightarrow$ Hiển thị **biểu đồ % nguy cơ từng loại bệnh** và **khuyến cáo phòng trừ sớm**.
