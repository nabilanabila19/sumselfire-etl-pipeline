import requests
import pandas as pd
from datetime import datetime


# Koordinat bounding box Sumatera Selatan
SUMSEL_BBOX = {
    "lat_min": -4.5,
    "lat_max": -1.5,
    "lon_min": 102.0,
    "lon_max": 106.5
}

# Titik koordinat kota/kabupaten representatif di Sumsel
SUMSEL_LOCATIONS = [
    {"name": "Palembang",               "lat": -2.9761, "lon": 104.7458},
    {"name": "OKI",                     "lat": -3.5161, "lon": 105.7336},
    {"name": "Musi Banyuasin",          "lat": -2.5272, "lon": 103.7583},
    {"name": "Banyuasin",               "lat": -2.8833, "lon": 104.7667},
    {"name": "Ogan Ilir",               "lat": -3.5000, "lon": 104.8333},
    {"name": "Muara Enim",              "lat": -3.6558, "lon": 103.7559},
    {"name": "Musi Rawas",              "lat": -2.8833, "lon": 103.1000},
    {"name": "Lahat",                   "lat": -3.7897, "lon": 103.5322},
    {"name": "OKU",                     "lat": -4.0167, "lon": 104.3333},
    {"name": "OKU Timur",               "lat": -4.1000, "lon": 104.9167},
    {"name": "OKU Selatan",             "lat": -4.5000, "lon": 103.9000},
    {"name": "Empat Lawang",            "lat": -3.9833, "lon": 103.0833},
    {"name": "Prabumulih",              "lat": -3.4333, "lon": 104.2333},
    {"name": "Pagar Alam",              "lat": -4.0167, "lon": 103.2500},
    {"name": "Lubuklinggau",            "lat": -3.3000, "lon": 102.8667},
]

# Parameter iklim yang diambil
PARAMETERS = "T2M,T2M_MAX,T2M_MIN,PRECTOTCORR,RH2M,WS2M,ALLSKY_SFC_SW_DWN"


def extract_nasa_power(start_date: str, end_date: str) -> pd.DataFrame:
    """
    Mengambil data iklim harian dari NASA POWER API
    untuk titik-titik lokasi representatif di Sumatera Selatan.

    Args:
        start_date (str): Tanggal mulai format YYYYMMDD, contoh: "20190101"
        end_date   (str): Tanggal akhir format YYYYMMDD, contoh: "20231231"

    Returns:
        pd.DataFrame: Data iklim harian semua lokasi
    """
    all_data = []

    for location in SUMSEL_LOCATIONS:
        print(f"  Mengambil data NASA POWER: {location['name']}...")

        url = (
            f"https://power.larc.nasa.gov/api/temporal/daily/point"
            f"?parameters={PARAMETERS}"
            f"&community=AG"
            f"&longitude={location['lon']}"
            f"&latitude={location['lat']}"
            f"&start={start_date}"
            f"&end={end_date}"
            f"&format=JSON"
        )

        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()

            parameters = data["properties"]["parameter"]
            dates = list(parameters["T2M"].keys())

            for date in dates:
                row = {
                    "location":     location["name"],
                    "latitude":     location["lat"],
                    "longitude":    location["lon"],
                    "date":         date,
                    "T2M":          parameters["T2M"].get(date),
                    "T2M_MAX":      parameters["T2M_MAX"].get(date),
                    "T2M_MIN":      parameters["T2M_MIN"].get(date),
                    "PRECTOTCORR":  parameters["PRECTOTCORR"].get(date),
                    "RH2M":         parameters["RH2M"].get(date),
                    "WS2M":         parameters["WS2M"].get(date),
                    "ALLSKY_SFC_SW_DWN": parameters["ALLSKY_SFC_SW_DWN"].get(date),
                    "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                all_data.append(row)

            print(f"    ✓ {len(dates)} hari data berhasil diambil")

        except Exception as e:
            print(f"    ✗ Gagal mengambil data {location['name']}: {e}")
            continue

    df = pd.DataFrame(all_data)
    print(f"\n✓ Total NASA POWER: {len(df)} baris dari {len(SUMSEL_LOCATIONS)} lokasi")
    return df


if __name__ == "__main__":
    # Test ekstraksi untuk rentang pendek
    df = extract_nasa_power("20230101", "20230107")
    print(df.head())
    print("Kolom:", df.columns.tolist())
    print("Shape:", df.shape)