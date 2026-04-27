import pandas as pd
import numpy as np
from datetime import datetime


# ─────────────────────────────────────────────
# NASA POWER
# ─────────────────────────────────────────────

def transform_nasa_power(df: pd.DataFrame) -> pd.DataFrame:
    """
    Membersihkan dan mentransformasi data NASA POWER.

    - Konversi format tanggal YYYYMMDD → datetime
    - Tambah kolom year, month, day
    - Ganti nilai -999 (missing NASA) dengan NaN
    - Hapus baris duplikat dan null
    - Rename kolom ke nama yang lebih deskriptif
    """
    try:
        if df.empty:
            print("  ✗ DataFrame NASA POWER kosong")
            return pd.DataFrame()

        df = df.copy()

        # Konversi tanggal YYYYMMDD → datetime
        df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
        df["year"]  = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["day"]   = df["date"].dt.day

        # NASA POWER menggunakan -999 sebagai nilai missing
        nasa_params = ["T2M", "T2M_MAX", "T2M_MIN", "PRECTOTCORR", "RH2M", "WS2M", "ALLSKY_SFC_SW_DWN"]
        for col in nasa_params:
            if col in df.columns:
                df[col] = df[col].replace(-999, np.nan)
                df[col] = df[col].replace(-999.0, np.nan)

        # Rename kolom ke nama deskriptif
        df = df.rename(columns={
            "T2M":              "temp_avg_c",
            "T2M_MAX":          "temp_max_c",
            "T2M_MIN":          "temp_min_c",
            "PRECTOTCORR":      "precipitation_mm",
            "RH2M":             "humidity_pct",
            "WS2M":             "wind_speed_ms",
            "ALLSKY_SFC_SW_DWN": "solar_radiation_MJm2"
        })

        # Hapus duplikat
        df = df.drop_duplicates(subset=["location", "date"]).reset_index(drop=True)

        # Hapus baris yang semua parameter cuacanya null
        weather_cols = ["temp_avg_c", "temp_max_c", "temp_min_c", "precipitation_mm", "humidity_pct", "wind_speed_ms"]
        df = df.dropna(subset=weather_cols, how="all").reset_index(drop=True)

        # Update timestamp
        df["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"  ✓ NASA POWER: {len(df)} baris setelah transformasi")
        return df

    except Exception as e:
        print(f"  ✗ Gagal transformasi NASA POWER: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────
# NASA FIRMS
# ─────────────────────────────────────────────

def transform_firms(df: pd.DataFrame) -> pd.DataFrame:
    """
    Membersihkan dan mentransformasi data NASA FIRMS (hotspot).

    - Konversi acq_date ke datetime
    - Tambah kolom year, month
    - Filter confidence rendah (< 30%)
    - Hapus duplikat dan null
    - Rename kolom ke nama deskriptif
    """
    try:
        if df.empty:
            print("  ✗ DataFrame FIRMS kosong")
            return pd.DataFrame()

        df = df.copy()

        # Konversi tanggal
        df["acq_date"] = pd.to_datetime(df["acq_date"])
        df["year"]  = df["acq_date"].dt.year
        df["month"] = df["acq_date"].dt.month
        df["day"]   = df["acq_date"].dt.day

        # Filter hanya hotspot dengan confidence tidak rendah
        # VIIRS confidence: 'l' (low), 'n' (nominal), 'h' (high)
        if "confidence" in df.columns:
            df = df[df["confidence"] != "l"].reset_index(drop=True)

        # Rename kolom
        df = df.rename(columns={
            "acq_date":   "date",
            "acq_time":   "time_utc",
            "bright_ti4": "brightness_ti4_k",
            "bright_ti5": "brightness_ti5_k",
            "frp":        "fire_radiative_power_mw",
            "daynight":   "day_night"
        })

        # Hapus duplikat berdasarkan koordinat dan tanggal
        df = df.drop_duplicates(subset=["latitude", "longitude", "date"]).reset_index(drop=True)

        # Hapus null pada kolom penting
        df = df.dropna(subset=["latitude", "longitude", "date"]).reset_index(drop=True)

        # Update timestamp
        df["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"  ✓ FIRMS: {len(df)} hotspot setelah transformasi")
        return df

    except Exception as e:
        print(f"  ✗ Gagal transformasi FIRMS: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────
# GFW
# ─────────────────────────────────────────────

def transform_gfw(gfw_dict: dict) -> dict:
    """
    Membersihkan dan mentransformasi data GFW.

    - Hapus duplikat dan null
    - Tambah kolom deforestation_rate (% loss per tahun)
    - Standarisasi tipe data
    """
    try:
        result = {}

        # --- Province level ---
        df_prov = gfw_dict.get("province", pd.DataFrame()).copy()
        if not df_prov.empty:
            df_prov = df_prov.drop_duplicates(subset=["province", "year"]).reset_index(drop=True)
            df_prov = df_prov.dropna(subset=["tc_loss_ha"]).reset_index(drop=True)

            # Tambah deforestation rate (% dari extent_2000)
            df_prov["deforestation_rate_pct"] = (
                df_prov["tc_loss_ha"] / df_prov["extent_2000_ha"] * 100
            ).round(4)

            df_prov["year"] = df_prov["year"].astype(int)
            df_prov["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"  ✓ GFW Province: {len(df_prov)} baris setelah transformasi")
        result["province"] = df_prov

        # --- Carbon data ---
        df_carbon = gfw_dict.get("carbon", pd.DataFrame()).copy()
        if not df_carbon.empty:
            df_carbon = df_carbon.drop_duplicates(subset=["province", "year"]).reset_index(drop=True)
            df_carbon = df_carbon.dropna(subset=["carbon_emissions_MgCO2e"]).reset_index(drop=True)
            df_carbon["year"] = df_carbon["year"].astype(int)
            df_carbon["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"  ✓ GFW Carbon: {len(df_carbon)} baris setelah transformasi")
        result["carbon"] = df_carbon

        # --- Kabupaten level ---
        df_kab = gfw_dict.get("kabupaten", pd.DataFrame()).copy()
        if not df_kab.empty:
            df_kab = df_kab.drop_duplicates(subset=["kabupaten", "year"]).reset_index(drop=True)
            df_kab = df_kab.dropna(subset=["tc_loss_ha"]).reset_index(drop=True)

            # Tambah deforestation rate per kabupaten
            df_kab["deforestation_rate_pct"] = (
                df_kab["tc_loss_ha"] / df_kab["area_ha"] * 100
            ).round(4)

            df_kab["year"] = df_kab["year"].astype(int)
            df_kab["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"  ✓ GFW Kabupaten: {len(df_kab)} baris setelah transformasi")
        result["kabupaten"] = df_kab

        return result

    except Exception as e:
        print(f"  ✗ Gagal transformasi GFW: {e}")
        return {}


# ─────────────────────────────────────────────
# AGREGASI FIRMS per BULAN (untuk join dengan NASA POWER)
# ─────────────────────────────────────────────

def aggregate_firms_monthly(df_firms: pd.DataFrame) -> pd.DataFrame:
    """
    Agregasi data hotspot FIRMS dari harian ke bulanan.
    Menghasilkan: jumlah hotspot, total FRP, rata-rata brightness per bulan.
    """
    try:
        if df_firms.empty:
            return pd.DataFrame()

        df = df_firms.copy()

        agg = df.groupby(["year", "month"]).agg(
            hotspot_count=("fire_radiative_power_mw", "count"),
            total_frp_mw=("fire_radiative_power_mw", "sum"),
            avg_brightness_k=("brightness_ti4_k", "mean")
        ).reset_index()

        agg["avg_brightness_k"] = agg["avg_brightness_k"].round(2)
        agg["total_frp_mw"] = agg["total_frp_mw"].round(2)
        agg["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"  ✓ FIRMS Monthly Aggregate: {len(agg)} baris")
        return agg

    except Exception as e:
        print(f"  ✗ Gagal agregasi FIRMS bulanan: {e}")
        return pd.DataFrame()


# ─────────────────────────────────────────────
# FUNGSI UTAMA
# ─────────────────────────────────────────────

def transform_all(
    df_nasa: pd.DataFrame,
    df_firms: pd.DataFrame,
    gfw_dict: dict
) -> dict:
    """
    Fungsi utama transformasi semua sumber data.

    Returns:
        dict: {
            'nasa_power': DataFrame,
            'firms': DataFrame,
            'firms_monthly': DataFrame,
            'gfw_province': DataFrame,
            'gfw_carbon': DataFrame,
            'gfw_kabupaten': DataFrame
        }
    """
    print("\n--- Memulai Transformasi Data ---")

    df_nasa_clean   = transform_nasa_power(df_nasa)
    df_firms_clean  = transform_firms(df_firms)
    gfw_clean       = transform_gfw(gfw_dict)
    df_firms_monthly = aggregate_firms_monthly(df_firms_clean)

    print("\n✓ Transformasi selesai!")
    print(f"   NASA POWER  : {len(df_nasa_clean)} baris")
    print(f"   FIRMS       : {len(df_firms_clean)} hotspot")
    print(f"   FIRMS monthly: {len(df_firms_monthly)} baris")
    print(f"   GFW Province: {len(gfw_clean.get('province', pd.DataFrame()))} baris")
    print(f"   GFW Carbon  : {len(gfw_clean.get('carbon', pd.DataFrame()))} baris")
    print(f"   GFW Kabupaten: {len(gfw_clean.get('kabupaten', pd.DataFrame()))} baris")

    return {
        "nasa_power":     df_nasa_clean,
        "firms":          df_firms_clean,
        "firms_monthly":  df_firms_monthly,
        "gfw_province":   gfw_clean.get("province", pd.DataFrame()),
        "gfw_carbon":     gfw_clean.get("carbon", pd.DataFrame()),
        "gfw_kabupaten":  gfw_clean.get("kabupaten", pd.DataFrame())
    }


if __name__ == "__main__":
    import sys
    sys.path.append(".")
    from utils.extract_nasa_power import extract_nasa_power
    from utils.extract_firms import extract_firms
    from utils.extract_gfw import extract_gfw

    print("Mengambil data untuk test transformasi...")
    df_nasa  = extract_nasa_power("20190901", "20190910")
    df_firms = extract_firms("2019-09-01", "2019-09-05")
    gfw_dict = extract_gfw(start_year=2019, end_year=2023)

    result = transform_all(df_nasa, df_firms, gfw_dict)

    print("\n--- Preview NASA POWER ---")
    print(result["nasa_power"][["location", "date", "temp_avg_c", "precipitation_mm", "humidity_pct"]].head())

    print("\n--- Preview FIRMS Monthly ---")
    print(result["firms_monthly"].head())

    print("\n--- Preview GFW Province ---")
    print(result["gfw_province"].head())