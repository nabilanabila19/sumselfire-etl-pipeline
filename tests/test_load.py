import pytest
import pandas as pd
import os
from unittest.mock import patch, MagicMock
from utils.load import save_to_csv, save_to_google_sheets


# ─────────────────────────────────────────────
# FIXTURES
# ─────────────────────────────────────────────

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "location":       ["Palembang", "OKI", "Musi Banyuasin"],
        "year":           [2019, 2020, 2021],
        "temp_avg_c":     [26.5, 27.0, 25.8],
        "precipitation_mm": [0.0, 2.5, 5.0],
        "timestamp":      ["2026-04-28 07:00:00"] * 3
    })


# ─────────────────────────────────────────────
# TEST SAVE TO CSV
# ─────────────────────────────────────────────

class TestSaveToCsv:

    def test_save_to_csv_success(self, sample_df, tmp_path):
        """Test menyimpan DataFrame ke CSV berhasil"""
        with patch('utils.load.OUTPUT_DIR', str(tmp_path)):
            result = save_to_csv(sample_df, "test_output.csv")
        assert result is True

    def test_save_to_csv_file_exists(self, sample_df, tmp_path):
        """Test file CSV benar-benar terbuat"""
        with patch('utils.load.OUTPUT_DIR', str(tmp_path)):
            save_to_csv(sample_df, "test_output.csv")
            assert os.path.exists(os.path.join(str(tmp_path), "test_output.csv"))

    def test_save_to_csv_correct_content(self, sample_df, tmp_path):
        """Test isi file CSV sesuai dengan DataFrame"""
        with patch('utils.load.OUTPUT_DIR', str(tmp_path)):
            save_to_csv(sample_df, "test_output.csv")
            df_loaded = pd.read_csv(os.path.join(str(tmp_path), "test_output.csv"))
            assert len(df_loaded) == len(sample_df)
            assert list(df_loaded.columns) == list(sample_df.columns)

    def test_save_to_csv_empty_dataframe(self, tmp_path):
        """Test menyimpan DataFrame kosong mengembalikan False"""
        with patch('utils.load.OUTPUT_DIR', str(tmp_path)):
            result = save_to_csv(pd.DataFrame(), "empty.csv")
        assert result is False

    def test_save_to_csv_none_dataframe(self, tmp_path):
        """Test menyimpan None mengembalikan False"""
        with patch('utils.load.OUTPUT_DIR', str(tmp_path)):
            result = save_to_csv(None, "none.csv")
        assert result is False

    def test_save_to_csv_creates_output_dir(self, sample_df, tmp_path):
        """Test folder output dibuat otomatis jika belum ada"""
        new_dir = os.path.join(str(tmp_path), "new_output")
        with patch('utils.load.OUTPUT_DIR', new_dir):
            save_to_csv(sample_df, "test.csv")
        assert os.path.exists(new_dir)


# ─────────────────────────────────────────────
# TEST SAVE TO GOOGLE SHEETS
# ─────────────────────────────────────────────

class TestSaveToGoogleSheets:

    @patch('utils.load.set_with_dataframe')
    @patch('utils.load.gspread.authorize')
    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_success(self, mock_exists, mock_creds, mock_auth, mock_set, sample_df):
        """Test menyimpan ke Google Sheets berhasil"""
        mock_exists.return_value = True
        mock_client = MagicMock()
        mock_auth.return_value = mock_client

        mock_sheet = MagicMock()
        mock_worksheet = MagicMock()
        mock_client.open.return_value = mock_sheet
        mock_sheet.worksheet.return_value = mock_worksheet
        mock_set.return_value = None

        result = save_to_google_sheets(sample_df, "sumselfire_etl_data", "NASA POWER Climate")
        assert result is True

    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_no_credentials(self, mock_exists, sample_df):
        """Test gagal jika credentials.json tidak ada"""
        mock_exists.return_value = False

        result = save_to_google_sheets(sample_df, "sumselfire_etl_data", "Test Sheet")
        assert result is False

    def test_save_to_google_sheets_empty_dataframe(self):
        """Test menyimpan DataFrame kosong mengembalikan False"""
        result = save_to_google_sheets(pd.DataFrame(), "sumselfire_etl_data", "Test Sheet")
        assert result is False

    def test_save_to_google_sheets_none_dataframe(self):
        """Test menyimpan None mengembalikan False"""
        result = save_to_google_sheets(None, "sumselfire_etl_data", "Test Sheet")
        assert result is False

    @patch('utils.load.gspread.authorize')
    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_connection_error(self, mock_exists, mock_creds, mock_auth, sample_df):
        """Test error handling saat koneksi Google Sheets gagal"""
        mock_exists.return_value = True
        mock_auth.side_effect = Exception("Connection failed")

        result = save_to_google_sheets(sample_df, "sumselfire_etl_data", "Test Sheet")
        assert result is False

    @patch('utils.load.set_with_dataframe')
    @patch('utils.load.gspread.authorize')
    @patch('utils.load.Credentials.from_service_account_file')
    @patch('utils.load.os.path.exists')
    def test_save_to_google_sheets_new_sheet(self, mock_exists, mock_creds, mock_auth, mock_set, sample_df):
        """Test membuat sheet baru jika belum ada"""
        mock_exists.return_value = True
        mock_client = MagicMock()
        mock_auth.return_value = mock_client

        mock_sheet = MagicMock()
        mock_client.open.return_value = mock_sheet
        import gspread
        mock_sheet.worksheet.side_effect = gspread.exceptions.WorksheetNotFound
        mock_sheet.add_worksheet.return_value = MagicMock()
        mock_set.return_value = None

        result = save_to_google_sheets(sample_df, "sumselfire_etl_data", "New Sheet")
        assert result is True

class TestLoadAll:

    @patch('utils.load.save_to_google_sheets')
    @patch('utils.load.save_to_csv')
    def test_load_all_calls_save_csv(self, mock_csv, mock_sheets, sample_df):
        """Test load_all memanggil save_to_csv untuk semua dataset"""
        from utils.load import load_all
        mock_csv.return_value = True
        mock_sheets.return_value = True

        transformed = {
            "nasa_power":    sample_df,
            "firms":         sample_df,
            "firms_monthly": sample_df,
            "gfw_province":  sample_df,
            "gfw_carbon":    sample_df,
            "gfw_kabupaten": sample_df,
        }
        load_all(transformed)
        assert mock_csv.call_count == 6

    @patch('utils.load.save_to_google_sheets')
    @patch('utils.load.save_to_csv')
    def test_load_all_calls_save_sheets(self, mock_csv, mock_sheets, sample_df):
        """Test load_all memanggil save_to_google_sheets untuk semua dataset"""
        from utils.load import load_all
        mock_csv.return_value = True
        mock_sheets.return_value = True

        transformed = {
            "nasa_power":    sample_df,
            "firms":         sample_df,
            "firms_monthly": sample_df,
            "gfw_province":  sample_df,
            "gfw_carbon":    sample_df,
            "gfw_kabupaten": sample_df,
        }
        load_all(transformed)
        assert mock_sheets.call_count == 6