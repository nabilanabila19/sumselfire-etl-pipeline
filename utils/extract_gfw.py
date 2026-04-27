import pandas as pd
from datetime import datetime
import os


# Path ke file GFW yang didownload
GFW_FILE = "data/IDN.xlsx"

# Filter hanya Sumatera Selatan
PROVINCE = "Sumatera Selatan"

# Threshold tutupan pohon yang digunakan (30% = standar umum)
THRESHOLD = 30


def extract_gfw_tree_cover_loss() -> pd.DataFrame:
    """
    Mengambil data tree cover loss tahunan Sumatera Selatan
    dari file GFW (Subnational 1 - tingkat provinsi).

    Returns:
        pd.DataFrame: Data tree cover loss per tahun di Sumsel
    """
    try:
        print("  Membaca data GFW Tree Cover Loss (Provinsi)...")
        df = pd.read_excel(GFW_FILE, sheet_name="Subnational 1 tree cover loss")

        # Filter Sumatera Selatan & threshold 30%
        df_sumsel = df[
            (df["subnational1"] == PROVINCE) &
            (df["threshold"] == THRESHOLD)
        ].copy()

        if df_sumsel.empty:
            print(f"    ✗ Data '{PROVINCE}' tidak ditemukan!")
            return pd.DataFrame()

        # Ambil kolom loss per tahun (format: tc_loss_ha_YYYY)
        loss_cols = [c for c in df.columns if c.startswith("tc_loss_ha_")]
        years = [int(c.split("_")[-1]) for c in loss_cols]

        # Reshape dari wide ke long format
        records = []
        for col, year in zip(loss_cols, years):
            records.append({
                "province":         PROVINCE,
                "year":             year,
                "tc_loss_ha":       df_sumsel[col].values[0],
                "area_ha":          df_sumsel["area_ha"].values[0],
                "extent_2000_ha":   df_sumsel["extent_2000_ha"].values[0],
                "extent_2010_ha":   df_sumsel["extent_2010_ha"].values[0],
                "gain_2000_2012_ha": df_sumsel["gain_2000-2012_ha"].values[0],
                "timestamp":        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        result = pd.DataFrame(records)
        print(f"    ✓ {len(result)} tahun data tree cover loss berhasil diambil ({years[0]}–{years[-1]})")
        return result

    except Exception as e:
        print(f"    ✗ Gagal membaca GFW tree cover loss: {e}")
        return pd.DataFrame()


def extract_gfw_carbon() -> pd.DataFrame:
    """
    Mengambil data emisi karbon tahunan Sumatera Selatan
    dari file GFW (Subnational 1 - tingkat provinsi).

    Returns:
        pd.DataFrame: Data emisi karbon per tahun di Sumsel
    """
    try:
        print("  Membaca data GFW Carbon Emissions (Provinsi)...")
        df = pd.read_excel(GFW_FILE, sheet_name="Subnational 1 carbon data")

        # Filter Sumatera Selatan & threshold 30%
        df_sumsel = df[
            (df["subnational1"] == PROVINCE) &
            (df["umd_tree_cover_density_2000__threshold"] == THRESHOLD)
        ].copy()

        if df_sumsel.empty:
            print(f"    ✗ Data karbon '{PROVINCE}' tidak ditemukan!")
            return pd.DataFrame()

        # Ambil kolom emisi per tahun
        emission_cols = [c for c in df.columns if "gross_emissions" in c and "__Mg_CO2e" in c and "yr" not in c]
        years = [int(c.split("_")[5]) for c in emission_cols]

        records = []
        for col, year in zip(emission_cols, years):
            records.append({
                "province":             PROVINCE,
                "year":                 year,
                "carbon_emissions_MgCO2e": df_sumsel[col].values[0],
                "carbon_stocks_2000_MgC": df_sumsel["gfw_aboveground_carbon_stocks_2000__Mg_C"].values[0],
                "timestamp":            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        result = pd.DataFrame(records)
        print(f"    ✓ {len(result)} tahun data karbon berhasil diambil ({years[0]}–{years[-1]})")
        return result

    except Exception as e:
        print(f"    ✗ Gagal membaca GFW carbon data: {e}")
        return pd.DataFrame()


def extract_gfw_kabupaten() -> pd.DataFrame:
    """
    Mengambil data tree cover loss per kabupaten/kota di Sumatera Selatan
    dari file GFW (Subnational 2 - tingkat kabupaten).

    Returns:
        pd.DataFrame: Data tree cover loss per kabupaten per tahun
    """
    try:
        print("  Membaca data GFW Tree Cover Loss (Kabupaten)...")
        df = pd.read_excel(GFW_FILE, sheet_name="Subnational 2 tree cover loss")

        # Filter Sumatera Selatan & threshold 30%
        df_sumsel = df[
            (df["subnational1"] == PROVINCE) &
            (df["threshold"] == THRESHOLD)
        ].copy()

        if df_sumsel.empty:
            print(f"    ✗ Data kabupaten '{PROVINCE}' tidak ditemukan!")
            return pd.DataFrame()

        loss_cols = [c for c in df.columns if c.startswith("tc_loss_ha_")]
        years = [int(c.split("_")[-1]) for c in loss_cols]

        records = []
        for _, row in df_sumsel.iterrows():
            for col, year in zip(loss_cols, years):
                records.append({
                    "province":     PROVINCE,
                    "kabupaten":    row["subnational2"],
                    "year":         year,
                    "tc_loss_ha":   row[col],
                    "area_ha":      row["area_ha"],
                    "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })

        result = pd.DataFrame(records)
        kabupatens = df_sumsel["subnational2"].nunique()
        print(f"    ✓ {len(result)} baris data dari {kabupatens} kabupaten/kota berhasil diambil")
        return result

    except Exception as e:
        print(f"    ✗ Gagal membaca GFW kabupaten data: {e}")
        return pd.DataFrame()


def extract_gfw(start_year: int = 2001, end_year: int = 2024) -> dict:
    """
    Fungsi utama ekstraksi data GFW untuk Sumatera Selatan.

    Args:
        start_year (int): Tahun mulai filter data
        end_year   (int): Tahun akhir filter data

    Returns:
        dict: Dictionary berisi 3 DataFrame (province, carbon, kabupaten)
    """
    print(f"\n  Mengambil data GFW Sumatera Selatan ({start_year}–{end_year})...")

    df_province = extract_gfw_tree_cover_loss()
    df_carbon = extract_gfw_carbon()
    df_kabupaten = extract_gfw_kabupaten()

    # Filter rentang tahun
    if not df_province.empty:
        df_province = df_province[
            (df_province["year"] >= start_year) &
            (df_province["year"] <= end_year)
        ].reset_index(drop=True)

    if not df_carbon.empty:
        df_carbon = df_carbon[
            (df_carbon["year"] >= start_year) &
            (df_carbon["year"] <= end_year)
        ].reset_index(drop=True)

    if not df_kabupaten.empty:
        df_kabupaten = df_kabupaten[
            (df_kabupaten["year"] >= start_year) &
            (df_kabupaten["year"] <= end_year)
        ].reset_index(drop=True)

    print(f"\n✓ Total GFW:")
    print(f"   - Province level : {len(df_province)} baris")
    print(f"   - Carbon data    : {len(df_carbon)} baris")
    print(f"   - Kabupaten level: {len(df_kabupaten)} baris")

    return {
        "province": df_province,
        "carbon": df_carbon,
        "kabupaten": df_kabupaten
    }


if __name__ == "__main__":
    # Pastikan folder data ada dan file IDN.xlsx ada di dalamnya
    if not os.path.exists(GFW_FILE):
        print(f"✗ File tidak ditemukan: {GFW_FILE}")
        print("  Pastikan file IDN.xlsx ada di folder 'data/'")
    else:
        result = extract_gfw(start_year=2019, end_year=2023)

        print("\n--- Preview Province Level ---")
        print(result["province"].head())

        print("\n--- Preview Carbon Data ---")
        print(result["carbon"].head())

        print("\n--- Preview Kabupaten Level ---")
        print(result["kabupaten"].head(10))