import sys
import os
from datetime import datetime

sys.path.append(".")

from utils.extract_nasa_power import extract_nasa_power
from utils.extract_firms import extract_firms
from utils.extract_gfw import extract_gfw
from utils.transform import transform_all
from utils.load import load_all

# ─────────────────────────────────────────────
# KONFIGURASI PIPELINE
# ─────────────────────────────────────────────

# Rentang data final
NASA_POWER_START = "20190101"
NASA_POWER_END   = "20241231"

FIRMS_START = "2019-01-01"
FIRMS_END   = "2024-12-31"

GFW_START_YEAR = 2019
GFW_END_YEAR   = 2024

# Nama Google Spreadsheet
SPREADSHEET_NAME = "sumselfire_etl_data"


def run_pipeline():
    """
    Menjalankan ETL Pipeline lengkap:
    Extract → Transform → Load

    Sumber data:
    - NASA POWER API  : Data iklim harian (suhu, hujan, kelembapan, angin)
    - NASA FIRMS API  : Data hotspot/titik api (VIIRS_SNPP_SP)
    - GFW IDN.xlsx    : Data deforestasi & emisi karbon tahunan

    Output:
    - CSV  : folder output/
    - Google Sheets: sumselfire_etl_data
    """
    start_time = datetime.now()
    print("=" * 60)
    print("  SUMSELFIRE ETL PIPELINE")
    print("  Climate, Fire & Deforestation — Sumatera Selatan")
    print(f"  Rentang data: {NASA_POWER_START[:4]}–{NASA_POWER_END[:4]}")
    print(f"  Dijalankan  : {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # ─────────────────────────────────────────────
    # EXTRACT
    # ─────────────────────────────────────────────
    print("\n[1/3] EXTRACT")
    print("-" * 40)

    print("\n📡 NASA POWER — Climate Data")
    df_nasa = extract_nasa_power(NASA_POWER_START, NASA_POWER_END)

    print("\n🔥 NASA FIRMS — Fire Hotspot Data")
    df_firms = extract_firms(FIRMS_START, FIRMS_END)

    print("\n🌳 GFW — Deforestation & Carbon Data")
    gfw_dict = extract_gfw(start_year=GFW_START_YEAR, end_year=GFW_END_YEAR)

    # Validasi hasil extract
    if df_nasa.empty:
        print("\n✗ Pipeline berhenti: NASA POWER gagal diambil!")
        return
    if df_firms.empty:
        print("\n⚠ Peringatan: Data FIRMS kosong, pipeline tetap dilanjutkan")

    # ─────────────────────────────────────────────
    # TRANSFORM
    # ─────────────────────────────────────────────
    print("\n[2/3] TRANSFORM")
    print("-" * 40)

    transformed = transform_all(df_nasa, df_firms, gfw_dict)

    # ─────────────────────────────────────────────
    # LOAD
    # ─────────────────────────────────────────────
    print("\n[3/3] LOAD")
    print("-" * 40)

    load_all(transformed, spreadsheet_name=SPREADSHEET_NAME)

    # ─────────────────────────────────────────────
    # SUMMARY
    # ─────────────────────────────────────────────
    end_time = datetime.now()
    duration = end_time - start_time
    minutes  = int(duration.total_seconds() // 60)
    seconds  = int(duration.total_seconds() % 60)

    print("\n" + "=" * 60)
    print("  ✓ PIPELINE SELESAI!")
    print(f"  Durasi     : {minutes} menit {seconds} detik")
    print(f"  Selesai    : {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n  Output CSV (folder output/):")
    output_files = [
        "nasa_power.csv",
        "firms_hotspot.csv",
        "firms_monthly.csv",
        "gfw_province.csv",
        "gfw_carbon.csv",
        "gfw_kabupaten.csv"
    ]
    for f in output_files:
        filepath = os.path.join("output", f)
        if os.path.exists(filepath):
            size = os.path.getsize(filepath)
            print(f"    ✓ {f} ({size:,} bytes)")
        else:
            print(f"    ✗ {f} (tidak ditemukan)")

    print("\n  Output Google Sheets:")
    print(f"    ✓ {SPREADSHEET_NAME} (6 sheets)")
    print("=" * 60)


if __name__ == "__main__":
    run_pipeline()