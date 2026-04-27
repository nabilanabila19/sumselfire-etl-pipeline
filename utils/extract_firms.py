import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import os

load_dotenv()

FIRMS_MAP_KEY = os.getenv("FIRMS_MAP_KEY")

# Bounding box Sumatera Selatan: lon_min,lat_min,lon_max,lat_max
SUMSEL_BBOX = "102.0,-4.5,106.5,-1.5"

# Sumber data satelit
SOURCE = "VIIRS_SNPP_SP"


def extract_firms(start_date: str, end_date: str) -> pd.DataFrame:
    """
    Mengambil data titik api (hotspot) dari NASA FIRMS API
    untuk wilayah Sumatera Selatan.

    Args:
        start_date (str): Tanggal mulai format YYYY-MM-DD, contoh: "2023-01-01"
        end_date   (str): Tanggal akhir format YYYY-MM-DD, contoh: "2023-12-31"

    Returns:
        pd.DataFrame: Data hotspot harian di wilayah Sumsel
    """
    if not FIRMS_MAP_KEY:
        print("✗ FIRMS_MAP_KEY tidak ditemukan di file .env")
        return pd.DataFrame()

    all_data = []

    # FIRMS API hanya bisa query max 10 hari per request
    # jadi kita loop per batch 10 hari
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    current = start

    print(f"  Mengambil data NASA FIRMS ({start_date} s/d {end_date})...")

    batch_count = 0
    while current <= end:
        batch_end = min(current + timedelta(days=4), end)
        day_range = (batch_end - current).days + 1
        date_str = current.strftime("%Y-%m-%d")

        url = (
            f"https://firms.modaps.eosdis.nasa.gov/api/area/csv/"
            f"{FIRMS_MAP_KEY}/{SOURCE}/{SUMSEL_BBOX}/{day_range}/{date_str}"
        )

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            # Cek apakah response berisi data (bukan error message)
            if "latitude" in response.text:
                from io import StringIO
                df_batch = pd.read_csv(StringIO(response.text))
                df_batch["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                all_data.append(df_batch)
                batch_count += 1
                print(f"    ✓ Batch {date_str}: {len(df_batch)} hotspot ditemukan")
            else:
                print(f"    - Batch {date_str}: tidak ada hotspot")

        except Exception as e:
            print(f"    ✗ Gagal batch {date_str}: {e}")

        current = batch_end + timedelta(days=1)

    if all_data:
        df = pd.concat(all_data, ignore_index=True)

        # Filter hanya kolom yang relevan
        relevant_cols = [
            "latitude", "longitude", "bright_ti4", "scan", "track",
            "acq_date", "acq_time", "satellite", "confidence",
            "version", "bright_ti5", "frp", "daynight", "timestamp"
        ]
        existing_cols = [c for c in relevant_cols if c in df.columns]
        df = df[existing_cols]

        print(f"\n✓ Total NASA FIRMS: {len(df)} hotspot dari {batch_count} batch")
        return df
    else:
        print("\n- Tidak ada data hotspot ditemukan untuk periode ini")
        return pd.DataFrame()


if __name__ == "__main__":
    # Test ekstraksi untuk rentang pendek
    df = extract_firms("2019-09-01", "2019-09-05")
    if not df.empty:
        print(df.head())
        print("Kolom:", df.columns.tolist())
        print("Shape:", df.shape)
    else:
        print("DataFrame kosong")