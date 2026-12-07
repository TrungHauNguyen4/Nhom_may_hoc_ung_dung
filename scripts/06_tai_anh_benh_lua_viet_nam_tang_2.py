# -*- coding: utf-8 -*-
"""
Script 06: Tải bộ dữ liệu Ảnh bệnh lúa thực địa tại Việt Nam cho Tầng 2 (Computer Vision)
từ kho mở Apache-2.0 (minhhungg/rice-disease-dataset - thu thập tại ĐBSCL & Việt Nam),
phân tách rõ ràng theo 7 thư mục lớp bệnh tiếng Việt không dấu tại data/08_anh_benh_lua_tang_2/.

Mặc định tải bộ chuẩn cân bằng 560 ảnh thực địa (80 ảnh/lớp × 7 lớp) để lưu trữ gọn nhẹ
trong dự án & Git; có thể truyền tham số --so-anh-moi-lop N (hoặc dùng HuggingFace datasets
tải toàn bộ 37.978 ảnh khi huấn luyện quy mô lớn trên GPU).
"""
import argparse
import csv
import json
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests

OUT_DIR = Path(r"d:\Nhóm_máy_học_ứng_dụng\data\08_anh_benh_lua_tang_2")
DATASET_ID = "minhhungg/rice-disease-dataset"

# Ánh xạ nhãn gốc của bộ dữ liệu -> (thư mục tiếng Việt không dấu, mã lớp hệ thống chung nối với Tầng 1)
LABEL_TO_TARGET = {
    "Bệnh Đạo ôn lá và cổ bông (Rice leaf and neck blast)": ("dao_on", "Dao_on"),
    "Bệnh Bạc lá (Bacterial leaf blight)": ("bac_la", "Bac_la"),
    "Bệnh Đốm Vằn ( Khô vằn ) ( Sheath Blight )": ("kho_van", "Kho_van"),
    "Bệnh Đốm Nâu ( Brown spot )": ("dom_nau", "Dom_nau_Lem_lep"),
    "Tungro virus": ("vang_lun_virus", "Vang_lun_Virus"),
    "N": ("thieu_dinh_duong_npk", "Thieu_dinh_duong"),
    "P": ("thieu_dinh_duong_npk", "Thieu_dinh_duong"),
    "K": ("thieu_dinh_duong_npk", "Thieu_dinh_duong"),
    "Healthy": ("la_khoe", "Khong_benh"),
}


def collect_candidates(per_class: int) -> dict:
    buckets = defaultdict(list)
    session = requests.Session()

    for split in ("test", "validation", "train"):
        offset = 0
        while True:
            if all(len(buckets[fld]) >= per_class for fld in {v[0] for v in LABEL_TO_TARGET.values()}):
                return buckets

            resp = None
            for attempt in range(3):
                try:
                    r = session.get(
                        "https://datasets-server.huggingface.co/rows",
                        params={
                            "dataset": DATASET_ID,
                            "config": "default",
                            "split": split,
                            "offset": offset,
                            "length": 100,
                        },
                        timeout=20,
                    )
                    if r.status_code == 200:
                        resp = r.json()
                        break
                    time.sleep(1.5 * (attempt + 1))
                except Exception:
                    time.sleep(1.5)

            if not resp or not resp.get("rows"):
                break

            for item in resp["rows"]:
                rd = item["row"]
                lbl = rd.get("label", "")
                if lbl in LABEL_TO_TARGET:
                    folder, sys_code = LABEL_TO_TARGET[lbl]
                    if len(buckets[folder]) < per_class:
                        img_obj = rd.get("image") or {}
                        src_url = img_obj.get("src")
                        if src_url:
                            buckets[folder].append({
                                "split_origin": split,
                                "row_idx": item["row_idx"],
                                "orig_label": lbl,
                                "folder": folder,
                                "sys_code": sys_code,
                                "src_url": src_url,
                                "width": img_obj.get("width", ""),
                                "height": img_obj.get("height", ""),
                            })
            offset += 100
            if offset >= 5600 and split != "train":
                break
            time.sleep(0.12)
    return buckets


def download_one(idx_in_class: int, meta: dict) -> dict | None:
    folder = meta["folder"]
    img_id = f"{folder}_{idx_in_class:04d}"
    rel_path = f"anh_thuc_dia_theo_lop/{folder}/{img_id}.jpg"
    dst_path = OUT_DIR / rel_path
    dst_path.parent.mkdir(parents=True, exist_ok=True)

    # Chia tập gợi ý 70% huan_luyen / 15% kiem_dinh / 15% kiem_thu đều trong mỗi lớp
    mod = idx_in_class % 20
    if mod in (0, 1, 2):
        split_tag = "kiem_thu"
    elif mod in (3, 4, 5):
        split_tag = "kiem_dinh"
    else:
        split_tag = "huan_luyen"

    for attempt in range(3):
        try:
            r = requests.get(meta["src_url"], timeout=25)
            if r.status_code == 200 and len(r.content) > 1000:
                dst_path.write_bytes(r.content)
                return {
                    "ma_anh": img_id,
                    "duong_dan_tuong_doi": rel_path,
                    "thu_muc_lop_anh": folder,
                    "ma_lop_he_thong_chung": meta["sys_code"],
                    "nhan_goc_dataset": meta["orig_label"],
                    "chieu_rong_px": meta["width"],
                    "chieu_cao_px": meta["height"],
                    "dung_luong_byte": len(r.content),
                    "tap_chia_goi_y": split_tag,
                    "nguon_goc_anh": f"HuggingFace:{DATASET_ID} ({meta['split_origin']}#{meta['row_idx']})",
                }
        except Exception:
            time.sleep(1.0 * (attempt + 1))
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--so-anh-moi-lop", type=int, default=80)
    args = parser.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"=== Dang quet danh sach anh thuc dia Viet Nam ({args.so_anh_moi_lop} anh/lop x 7 lop) ===")
    buckets = collect_candidates(args.so_anh_moi_lop)
    for k, v in sorted(buckets.items()):
        print(f"  Lop {k:24s}: tim thay {len(v)} anh")

    tasks = []
    for folder, items in sorted(buckets.items()):
        for idx, m in enumerate(items, start=1):
            tasks.append((idx, m))

    print(f"=== Dang tai song song {len(tasks)} anh ve data/08_anh_benh_lua_tang_2/ ===")
    catalog_rows = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(download_one, idx, m) for idx, m in tasks]
        for fut in as_completed(futs):
            res = fut.result()
            if res:
                catalog_rows.append(res)

    catalog_rows.sort(key=lambda x: x["ma_anh"])
    csv_path = OUT_DIR / "danh_muc_anh_benh_lua_tang_2.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(catalog_rows[0].keys()))
        writer.writeheader()
        writer.writerows(catalog_rows)

    summary = {
        "ten_bo_du_lieu_goc": DATASET_ID,
        "giay_phep": "Apache-2.0",
        "pham_vi_thu_thap": "Ruong lua thuc dia tai Viet Nam (DBSCL va vung phu can)",
        "tong_so_anh_da_tai_cuc_bo": len(catalog_rows),
        "tong_dung_luong_mb": round(sum(r["dung_luong_byte"] for r in catalog_rows) / 1024 / 1024, 2),
        "tong_so_anh_ tren_kho_goc_co_the_mo_rong": 37978,
        "phan_bo_theo_lop": {
            fld: sum(1 for r in catalog_rows if r["thu_muc_lop_anh"] == fld)
            for fld in sorted({r["thu_muc_lop_anh"] for r in catalog_rows})
        },
    }
    (OUT_DIR / "thong_tin_bo_anh_tang_2.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[DONE] Da luu {len(catalog_rows)} anh ({summary['tong_dung_luong_mb']} MB) -> {OUT_DIR}")


if __name__ == "__main__":
    main()
