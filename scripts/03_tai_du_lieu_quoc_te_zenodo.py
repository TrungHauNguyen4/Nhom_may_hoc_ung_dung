# -*- coding: utf-8 -*-
"""
Script 03: Tải các bộ dữ liệu mở quốc tế đã xác thực từ Zenodo API
lưu tách biệt hoàn toàn trong data/06_du_lieu_quoc_te_doi_chieu/ (không trộn với dữ liệu Việt Nam).
"""
import json
from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_DIR = PROJECT_ROOT / "data" / "06_du_lieu_quoc_te_doi_chieu"

ZENODO_RECORDS = [
    (21972083, "zenodo_21972083_philippines_weekly"),
    (10399258, "zenodo_10399258_pest_surveillance"),
    (7000146, "zenodo_7000146_bangladesh_weather_pest"),
]


def download_zenodo_record(record_id: int, folder_name: str):
    out_dir = BASE_DIR / folder_name
    out_dir.mkdir(parents=True, exist_ok=True)

    meta_resp = requests.get(f"https://zenodo.org/api/records/{record_id}", timeout=30)
    meta_resp.raise_for_status()
    record = meta_resp.json()

    # Lưu metadata gốc của bản ghi Zenodo
    meta_summary = {
        "id": record.get("id"),
        "doi": record.get("doi"),
        "title": record.get("metadata", {}).get("title"),
        "publication_date": record.get("metadata", {}).get("publication_date"),
        "creators": record.get("metadata", {}).get("creators", []),
        "license": record.get("metadata", {}).get("license", {}),
        "files_count": len(record.get("files", [])),
    }
    (out_dir / "_zenodo_record_metadata.json").write_text(
        json.dumps(meta_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    for f_info in record.get("files", []):
        fname = f_info["key"]
        dl_url = f_info["links"]["self"]
        target = out_dir / fname
        r = requests.get(dl_url, timeout=60)
        r.raise_for_status()
        target.write_bytes(r.content)
        print(f"[OK] Zenodo {record_id}: {fname} ({len(r.content):,} bytes)")


if __name__ == "__main__":
    for rid, folder in ZENODO_RECORDS:
        download_zenodo_record(rid, folder)
