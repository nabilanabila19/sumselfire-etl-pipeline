import pandas as pd
import os
import gspread
from datetime import datetime
from gspread_dataframe import set_with_dataframe
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

load_dotenv()

# Path output CSV
OUTPUT_DIR = "output"

# Google Sheets config
CREDENTIALS_FILE = "credentials.json"
SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]


# ─────────────────────────────────────────────
# CSV
# ─────────────────────────────────────────────

def save_to_csv(df: pd.DataFrame, filename: str) -> bool:
    """
    Menyimpan DataFrame ke file CSV di folder output/.

    Args:
        df       : DataFrame yang akan disimpan
        filename : Nama file (tanpa path), contoh: 'nasa_power.csv'

    Returns:
        bool: True jika berhasil, False jika gagal
    """
    try:
        if df is None or df.empty:
            print(f"  ✗ Gagal simpan {filename}: DataFrame kosong")
            return False

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(OUTPUT_DIR, filename)
        df.to_csv(filepath, index=False)
        print(f"  ✓ Tersimpan: {filepath} ({len(df)} baris)")
        return True

    except Exception as e:
        print(f"  ✗ Gagal simpan CSV {filename}: {e}")
        return False


# ─────────────────────────────────────────────
# GOOGLE SHEETS
# ─────────────────────────────────────────────

def get_google_sheets_client():
    """
    Membuat Google Sheets client dari credentials.json.

    Returns:
        gspread.Client atau None jika gagal
    """
    try:
        if not os.path.exists(CREDENTIALS_FILE):
            print(f"  ✗ File credentials tidak ditemukan: {CREDENTIALS_FILE}")
            return None

        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        client = gspread.authorize(creds)
        return client

    except Exception as e:
        print(f"  ✗ Gagal membuat Google Sheets client: {e}")
        return None


def save_to_google_sheets(df: pd.DataFrame, spreadsheet_name: str, sheet_name: str) -> bool:
    """
    Menyimpan DataFrame ke Google Sheets.

    Args:
        df               : DataFrame yang akan disimpan
        spreadsheet_name : Nama spreadsheet Google Sheets
        sheet_name       : Nama sheet/tab di dalam spreadsheet

    Returns:
        bool: True jika berhasil, False jika gagal
    """
    try:
        if df is None or df.empty:
            print(f"  ✗ Gagal simpan ke Sheets '{sheet_name}': DataFrame kosong")
            return False

        client = get_google_sheets_client()
        if client is None:
            return False

        spreadsheet = client.open(spreadsheet_name)

        # Cek apakah sheet sudah ada, kalau belum buat baru
        try:
            worksheet = spreadsheet.worksheet(sheet_name)
            worksheet.clear()
        except gspread.exceptions.WorksheetNotFound:
            worksheet = spreadsheet.add_worksheet(title=sheet_name, rows=5000, cols=50)

        # Konversi datetime ke string agar bisa disimpan ke Sheets
        df_copy = df.copy()
        for col in df_copy.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns:
            df_copy[col] = df_copy[col].astype(str)

        set_with_dataframe(worksheet, df_copy)
        print(f"  ✓ Tersimpan ke Google Sheets: '{spreadsheet_name}' → Sheet '{sheet_name}' ({len(df)} baris)")
        return True

    except Exception as e:
        print(f"  ✗ Gagal simpan ke Google Sheets '{sheet_name}': {e}")
        return False


# ─────────────────────────────────────────────
# FUNGSI UTAMA
# ─────────────────────────────────────────────

def load_all(transformed_data: dict, spreadsheet_name: str = "sumselfire_etl_data") -> None:
    """
    Fungsi utama load — menyimpan semua hasil transformasi
    ke CSV dan Google Sheets.

    Args:
        transformed_data : dict hasil dari transform_all()
        spreadsheet_name : Nama spreadsheet Google Sheets
    """
    print("\n--- Memulai Load Data ---")
    print("[ Menyimpan ke CSV ]")

    # Simpan ke CSV
    save_to_csv(transformed_data.get("nasa_power"),    "nasa_power.csv")
    save_to_csv(transformed_data.get("firms"),         "firms_hotspot.csv")
    save_to_csv(transformed_data.get("firms_monthly"), "firms_monthly.csv")
    save_to_csv(transformed_data.get("gfw_province"),  "gfw_province.csv")
    save_to_csv(transformed_data.get("gfw_carbon"),    "gfw_carbon.csv")
    save_to_csv(transformed_data.get("gfw_kabupaten"), "gfw_kabupaten.csv")

    print("\n[ Menyimpan ke Google Sheets ]")

    # Simpan ke Google Sheets
    save_to_google_sheets(transformed_data.get("nasa_power"),    spreadsheet_name, "NASA POWER Climate")
    save_to_google_sheets(transformed_data.get("firms"),         spreadsheet_name, "FIRMS Hotspot")
    save_to_google_sheets(transformed_data.get("firms_monthly"), spreadsheet_name, "FIRMS Monthly")
    save_to_google_sheets(transformed_data.get("gfw_province"),  spreadsheet_name, "GFW Province")
    save_to_google_sheets(transformed_data.get("gfw_carbon"),    spreadsheet_name, "GFW Carbon")
    save_to_google_sheets(transformed_data.get("gfw_kabupaten"), spreadsheet_name, "GFW Kabupaten")

    print("\n✓ Load selesai!")


if __name__ == "__main__":
    import sys
    sys.path.append(".")
    from utils.extract_nasa_power import extract_nasa_power
    from utils.extract_firms import extract_firms
    from utils.extract_gfw import extract_gfw
    from utils.transform import transform_all

    print("Menjalankan pipeline untuk test load...")
    df_nasa  = extract_nasa_power("20190901", "20190905")
    df_firms = extract_firms("2019-09-01", "2019-09-05")
    gfw_dict = extract_gfw(start_year=2019, end_year=2023)

    transformed = transform_all(df_nasa, df_firms, gfw_dict)
    load_all(transformed, spreadsheet_name="sumselfire_etl_data")