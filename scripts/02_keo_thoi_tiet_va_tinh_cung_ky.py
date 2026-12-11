# -*- coding: utf-8 -*-
"""
Script 02: Kéo dữ liệu Thời tiết & Chỉ số môi trường thực tế giai đoạn 2019 - 2026
cho 6 vựa lúa từ 2 nguồn độc lập:
  1. Open-Meteo Historical Weather API (daily + hourly Leaf Wetness proxy)
  2. NASA POWER Agroclimatology API (daily satellite agro-meteorology)
Và tính toán dữ liệu Nhóm 4 (Chuỗi tuần + Cùng kỳ năm trước cửa sổ trượt W±1 tuần)
lưu hoàn toàn tách biệt theo từng thư mục và từng tỉnh.
"""
import csv
import datetime as dt
import json
import statistics
import time
from collections import defaultdict
from pathlib import Path
import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BASE_DIR = PROJECT_ROOT / "data"
META_PATH = BASE_DIR / "01_vi_tri_dia_ly" / "thong_tin_6_tinh_trong_lua.csv"

START_DATE = "2019-01-01"
END_DATE = "2026-11-30"


def load_provinces():
    with META_PATH.open("r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, fieldnames: list, rows: list):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    print(f"[OK] {len(rows):>6} rows -> {path}")


def safe_round(val, ndigits=3):
    if val is None:
        return ""
    return round(float(val), ndigits)


def fetch_nguon_open_meteo_for_province(prov: dict) -> list:
    daily_vars = [
        "temperature_2m_mean",
        "temperature_2m_max",
        "temperature_2m_min",
        "relative_humidity_2m_mean",
        "dew_point_2m_mean",
        "precipitation_sum",
        "rain_sum",
        "wind_speed_10m_max",
        "shortwave_radiation_sum",
        "sunshine_duration",
        "soil_temperature_0_to_7cm_mean",
        "soil_moisture_0_to_7cm_mean",
    ]
    params = {
        "latitude": prov["vi_do"],
        "longitude": prov["kinh_do"],
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": ",".join(daily_vars),
        "hourly": "relative_humidity_2m",
        "timezone": "Asia/Ho_Chi_Minh",
    }
    url = "https://archive-api.open-meteo.com/v1/archive"
    for attempt in range(3):
        resp = requests.get(url, params=params, timeout=45)
        if resp.status_code == 200:
            break
        time.sleep(2 * (attempt + 1))
    resp.raise_for_status()
    payload = resp.json()

    # Tính số giờ độ ẩm >= 90% trong 24h và khung đêm/sáng sớm (20h-08h) từ hourly
    hourly_times = payload["hourly"]["time"]
    hourly_rh = payload["hourly"]["relative_humidity_2m"]

    rh90_24h = defaultdict(int)
    rh90_night = defaultdict(int)
    for t_str, rh in zip(hourly_times, hourly_rh):
        if rh is None:
            continue
        date_part = t_str[:10]
        hour_part = int(t_str[11:13])
        if rh >= 90:
            rh90_24h[date_part] += 1
            if hour_part >= 20 or hour_part <= 8:
                rh90_night[date_part] += 1

    daily = payload["daily"]
    dates = daily["time"]
    rows = []
    for i, d_str in enumerate(dates):
        t_max = daily["temperature_2m_max"][i]
        t_min = daily["temperature_2m_min"][i]
        dtr = (t_max - t_min) if (t_max is not None and t_min is not None) else None
        sun_s = daily["sunshine_duration"][i]
        sun_h = (sun_s / 3600.0) if sun_s is not None else None

        rows.append({
            "date": d_str,
            "ma_tinh": prov["ma_tinh"],
            "ten_tinh": prov["ten_tinh"],
            "ma_vung": prov["ma_vung"],
            "vi_do": prov["vi_do"],
            "kinh_do": prov["kinh_do"],
            "temperature_2m_mean": safe_round(daily["temperature_2m_mean"][i], 2),
            "temperature_2m_max": safe_round(t_max, 2),
            "temperature_2m_min": safe_round(t_min, 2),
            "diurnal_temp_range": safe_round(dtr, 2),
            "relative_humidity_2m_mean": safe_round(daily["relative_humidity_2m_mean"][i], 2),
            "dew_point_2m_mean": safe_round(daily["dew_point_2m_mean"][i], 2),
            "high_humidity_hours_24h": rh90_24h[d_str],
            "night_wetness_hours_20h_08h": rh90_night[d_str],
            "precipitation_sum_mm": safe_round(daily["precipitation_sum"][i], 2),
            "rain_sum_mm": safe_round(daily["rain_sum"][i], 2),
            "wind_speed_10m_max_kmh": safe_round(daily["wind_speed_10m_max"][i], 2),
            "shortwave_radiation_sum_mjm2": safe_round(daily["shortwave_radiation_sum"][i], 2),
            "sunshine_hours": safe_round(sun_h, 2),
            "soil_temperature_0_to_7cm_mean": safe_round(daily["soil_temperature_0_to_7cm_mean"][i], 2),
            "soil_moisture_0_to_7cm_mean": safe_round(daily["soil_moisture_0_to_7cm_mean"][i], 4),
        })
    return rows


def fetch_nguon_nasa_power_for_province(prov: dict) -> list:
    nasa_vars = [
        "T2M", "T2M_MAX", "T2M_MIN", "T2MDEW", "RH2M",
        "PRECTOTCORR", "WS10M_MAX", "ALLSKY_SFC_SW_DWN", "GWETTOP"
    ]
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"
    params = {
        "parameters": ",".join(nasa_vars),
        "community": "AG",
        "longitude": prov["kinh_do"],
        "latitude": prov["vi_do"],
        "start": START_DATE.replace("-", ""),
        "end": END_DATE.replace("-", ""),
        "format": "JSON",
    }
    for attempt in range(3):
        resp = requests.get(url, params=params, timeout=60)
        if resp.status_code == 200:
            break
        time.sleep(2 * (attempt + 1))
    resp.raise_for_status()
    param_data = resp.json()["properties"]["parameter"]

    all_dates = sorted(param_data["T2M"].keys())
    rows = []
    for d_raw in all_dates:
        d_iso = f"{d_raw[:4]}-{d_raw[4:6]}-{d_raw[6:8]}"
        row = {
            "date": d_iso,
            "ma_tinh": prov["ma_tinh"],
            "ten_tinh": prov["ten_tinh"],
            "ma_vung": prov["ma_vung"],
            "vi_do": prov["vi_do"],
            "kinh_do": prov["kinh_do"],
        }
        for v in nasa_vars:
            val = param_data.get(v, {}).get(d_raw, -999)
            # NASA POWER dùng -999 cho giá trị khuyết (missing value)
            row[v] = "" if (val is None or float(val) <= -900) else round(float(val), 3)
        rows.append(row)
    return rows


def build_weekly_and_yoy_lag(prov: dict, daily_rows: list):
    # Gom theo (iso_year, iso_week)
    buckets = defaultdict(list)
    for r in daily_rows:
        if r["temperature_2m_mean"] == "":
            continue
        d_obj = dt.date.fromisoformat(r["date"])
        iso_y, iso_w, _ = d_obj.isocalendar()
        if iso_w == 53:
            iso_w = 52
        buckets[(iso_y, iso_w)].append(r)

    weekly_rows = []
    by_yw = {}
    for (y, w) in sorted(buckets.keys()):
        grp = buckets[(y, w)]
        rec = {
            "ma_tinh": prov["ma_tinh"],
            "ten_tinh": prov["ten_tinh"],
            "ma_vung": prov["ma_vung"],
            "year": y,
            "week_of_year": w,
            "week_start_date": grp[0]["date"],
            "week_end_date": grp[-1]["date"],
            "days_counted": len(grp),
            "temp_mean_c": round(statistics.mean(float(x["temperature_2m_mean"]) for x in grp), 2),
            "temp_max_mean_c": round(statistics.mean(float(x["temperature_2m_max"]) for x in grp), 2),
            "temp_min_mean_c": round(statistics.mean(float(x["temperature_2m_min"]) for x in grp), 2),
            "diurnal_range_mean_c": round(statistics.mean(float(x["diurnal_temp_range"]) for x in grp), 2),
            "rh_mean_pct": round(statistics.mean(float(x["relative_humidity_2m_mean"]) for x in grp), 2),
            "night_wetness_hours_sum": sum(int(x["night_wetness_hours_20h_08h"]) for x in grp),
            "precip_sum_mm": round(sum(float(x["precipitation_sum_mm"]) for x in grp), 2),
            "wind_max_peak_kmh": round(max(float(x["wind_speed_10m_max_kmh"]) for x in grp), 2),
            "sunshine_hours_sum": round(sum(float(x["sunshine_hours"]) for x in grp), 2),
            "soil_moisture_mean": round(statistics.mean(float(x["soil_moisture_0_to_7cm_mean"]) for x in grp), 4),
        }
        weekly_rows.append(rec)
        by_yw[(y, w)] = rec

    write_csv(
        BASE_DIR / "04_du_lieu_cung_ky_nam_truoc" / "weekly_theo_tinh" / f"{prov['ma_tinh']}_thoi_tiet_tuan_2019_2026.csv",
        list(weekly_rows[0].keys()),
        weekly_rows,
    )

    # Tính YoY Lag cửa sổ 3 tuần [W-1, W, W+1] của năm T-1 cho các năm từ 2020 trở đi
    lag_rows = []
    for rec in weekly_rows:
        y = rec["year"]
        w = rec["week_of_year"]
        if y < 2020:
            continue
        prev_candidates = []
        for dw in (-1, 0, 1):
            pw = w + dw
            py = y - 1
            if pw < 1:
                pw = 52
            elif pw > 52:
                pw = 1
            if (py, pw) in by_yw:
                prev_candidates.append(by_yw[(py, pw)])

        if not prev_candidates:
            continue

        prev_temp = round(statistics.mean(c["temp_mean_c"] for c in prev_candidates), 2)
        prev_rh = round(statistics.mean(c["rh_mean_pct"] for c in prev_candidates), 2)
        prev_rain = round(statistics.mean(c["precip_sum_mm"] for c in prev_candidates), 2)
        prev_wet_hrs = round(statistics.mean(c["night_wetness_hours_sum"] for c in prev_candidates), 1)
        prev_soil_m = round(statistics.mean(c["soil_moisture_mean"] for c in prev_candidates), 4)

        lag_rows.append({
            "ma_tinh": prov["ma_tinh"],
            "ten_tinh": prov["ten_tinh"],
            "ma_vung": prov["ma_vung"],
            "year": y,
            "week_of_year": w,
            "week_start_date": rec["week_start_date"],
            "curr_temp_mean_c": rec["temp_mean_c"],
            "prev_year_3w_temp_mean_c": prev_temp,
            "temp_diff_yoy_c": round(rec["temp_mean_c"] - prev_temp, 2),
            "curr_rh_mean_pct": rec["rh_mean_pct"],
            "prev_year_3w_rh_mean_pct": prev_rh,
            "rh_diff_yoy_pct": round(rec["rh_mean_pct"] - prev_rh, 2),
            "curr_precip_sum_mm": rec["precip_sum_mm"],
            "prev_year_3w_precip_mean_mm": prev_rain,
            "precip_diff_yoy_mm": round(rec["precip_sum_mm"] - prev_rain, 2),
            "curr_night_wetness_hours": rec["night_wetness_hours_sum"],
            "prev_year_3w_night_wetness_hours": prev_wet_hrs,
            "curr_soil_moisture": rec["soil_moisture_mean"],
            "prev_year_3w_soil_moisture": prev_soil_m,
        })

    write_csv(
        BASE_DIR / "04_du_lieu_cung_ky_nam_truoc" / "yoy_lag_theo_tinh" / f"{prov['ma_tinh']}_cung_ky_nam_truoc_2020_2026.csv",
        list(lag_rows[0].keys()),
        lag_rows,
    )


def main():
    provinces = load_provinces()
    manifest = {"start_date": START_DATE, "end_date": END_DATE, "provinces": {}}

    for prov in provinces:
        pid = prov["ma_tinh"]
        print(f"\n=== Fetching Open-Meteo & NASA POWER for {prov['ten_tinh']} ({prov['lat']}, {prov['lon']}) ===")
        om_rows = fetch_nguon_open_meteo_for_province(prov)
        om_path = BASE_DIR / "02_thoi_tiet_moi_truong" / "nguon_open_meteo" / "theo_tinh" / f"{pid}_thoi_tiet_ngay_2019_2026.csv"
        write_csv(om_path, list(om_rows[0].keys()), om_rows)

        build_weekly_and_yoy_lag(prov, om_rows)

        nasa_rows = fetch_nguon_nasa_power_for_province(prov)
        nasa_path = BASE_DIR / "02_thoi_tiet_moi_truong" / "nguon_nasa_power" / "theo_tinh" / f"{pid}_ve_tinh_nasa_ngay_2019_2026.csv"
        write_csv(nasa_path, list(nasa_rows[0].keys()), nasa_rows)

        manifest["provinces"][pid] = {
            "nguon_open_meteo_rows": len(om_rows),
            "nguon_nasa_power_rows": len(nasa_rows),
        }
        time.sleep(0.5)

    manifest_path = BASE_DIR / "02_thoi_tiet_moi_truong" / "thong_ke_thu_thap_thoi_tiet.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n[DONE] Saved manifest -> {manifest_path}")


if __name__ == "__main__":
    main()
