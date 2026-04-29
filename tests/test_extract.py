import pytest
import pandas as pd
from unittest.mock import patch, MagicMock
from io import StringIO


# ─────────────────────────────────────────────
# TEST EXTRACT NASA POWER
# ─────────────────────────────────────────────

class TestExtractNasaPower:

    @patch('utils.extract_nasa_power.requests.get')
    def test_extract_nasa_power_success(self, mock_get):
        """Test ekstraksi NASA POWER berhasil mengembalikan DataFrame"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "properties": {
                "parameter": {
                    "T2M":              {"20230101": 26.5, "20230102": 27.0},
                    "T2M_MAX":          {"20230101": 31.0, "20230102": 31.5},
                    "T2M_MIN":          {"20230101": 23.0, "20230102": 23.5},
                    "PRECTOTCORR":      {"20230101": 0.0,  "20230102": 2.5},
                    "RH2M":             {"20230101": 85.0, "20230102": 87.0},
                    "WS2M":             {"20230101": 1.2,  "20230102": 1.5},
                    "ALLSKY_SFC_SW_DWN":{"20230101": 16.5, "20230102": 15.0},
                }
            }
        }
        mock_get.return_value = mock_response

        from utils.extract_nasa_power import extract_nasa_power
        df = extract_nasa_power("20230101", "20230102")

        assert not df.empty
        assert "location" in df.columns
        assert "date" in df.columns
        assert "T2M" in df.columns
        assert "timestamp" in df.columns
        assert len(df) > 0

    @patch('utils.extract_nasa_power.requests.get')
    def test_extract_nasa_power_error_handling(self, mock_get):
        """Test error handling saat API gagal"""
        mock_get.side_effect = Exception("Connection timeout")

        from utils.extract_nasa_power import extract_nasa_power
        df = extract_nasa_power("20230101", "20230102")

        assert isinstance(df, pd.DataFrame)

    @patch('utils.extract_nasa_power.requests.get')
    def test_extract_nasa_power_returns_dataframe(self, mock_get):
        """Test return type selalu DataFrame"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "properties": {
                "parameter": {
                    "T2M":              {"20230101": 26.5},
                    "T2M_MAX":          {"20230101": 31.0},
                    "T2M_MIN":          {"20230101": 23.0},
                    "PRECTOTCORR":      {"20230101": 0.0},
                    "RH2M":             {"20230101": 85.0},
                    "WS2M":             {"20230101": 1.2},
                    "ALLSKY_SFC_SW_DWN":{"20230101": 16.5},
                }
            }
        }
        mock_get.return_value = mock_response

        from utils.extract_nasa_power import extract_nasa_power
        df = extract_nasa_power("20230101", "20230101")

        assert isinstance(df, pd.DataFrame)

    @patch('utils.extract_nasa_power.requests.get')
    def test_extract_nasa_power_missing_value(self, mock_get):
        """Test nilai -999 NASA ada di raw data"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "properties": {
                "parameter": {
                    "T2M":              {"20230101": -999},
                    "T2M_MAX":          {"20230101": -999},
                    "T2M_MIN":          {"20230101": -999},
                    "PRECTOTCORR":      {"20230101": -999},
                    "RH2M":             {"20230101": -999},
                    "WS2M":             {"20230101": -999},
                    "ALLSKY_SFC_SW_DWN":{"20230101": -999},
                }
            }
        }
        mock_get.return_value = mock_response

        from utils.extract_nasa_power import extract_nasa_power
        df = extract_nasa_power("20230101", "20230101")

        # Raw extract masih menyimpan -999, transform yang akan menggantinya
        assert isinstance(df, pd.DataFrame)
        assert not df.empty


# ─────────────────────────────────────────────
# TEST EXTRACT FIRMS
# ─────────────────────────────────────────────

class TestExtractFirms:

    @patch('utils.extract_firms.requests.get')
    def test_extract_firms_success(self, mock_get):
        """Test ekstraksi FIRMS berhasil mengembalikan DataFrame"""
        csv_data = (
            "latitude,longitude,bright_ti4,scan,track,acq_date,acq_time,"
            "satellite,confidence,version,bright_ti5,frp,daynight\n"
            "-2.976,104.745,340.2,0.43,0.38,2019-09-01,0612,N,n,2,295.8,6.49,D\n"
            "-3.516,105.733,335.1,0.42,0.37,2019-09-01,0612,N,h,2,290.1,4.20,D\n"
        )
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = csv_data
        mock_get.return_value = mock_response

        from utils.extract_firms import extract_firms
        df = extract_firms("2019-09-01", "2019-09-05")

        assert not df.empty
        assert "latitude" in df.columns
        assert "longitude" in df.columns
        assert "acq_date" in df.columns
        assert "frp" in df.columns

    @patch('utils.extract_firms.requests.get')
    def test_extract_firms_error_handling(self, mock_get):
        """Test error handling saat API FIRMS gagal"""
        mock_get.side_effect = Exception("API Error")

        from utils.extract_firms import extract_firms
        df = extract_firms("2019-09-01", "2019-09-05")

        assert isinstance(df, pd.DataFrame)

    @patch('utils.extract_firms.requests.get')
    def test_extract_firms_no_hotspot(self, mock_get):
        """Test saat tidak ada hotspot ditemukan"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "no data found"
        mock_get.return_value = mock_response

        from utils.extract_firms import extract_firms
        df = extract_firms("2023-01-01", "2023-01-05")

        assert isinstance(df, pd.DataFrame)

    @patch('utils.extract_firms.requests.get')
    def test_extract_firms_returns_dataframe(self, mock_get):
        """Test return type selalu DataFrame"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "no data"
        mock_get.return_value = mock_response

        from utils.extract_firms import extract_firms
        result = extract_firms("2019-09-01", "2019-09-01")

        assert isinstance(result, pd.DataFrame)


# ─────────────────────────────────────────────
# TEST EXTRACT GFW
# ─────────────────────────────────────────────

class TestExtractGfw:

    @patch('utils.extract_gfw.pd.read_excel')
    def test_extract_gfw_success(self, mock_read_excel):
        """Test ekstraksi GFW berhasil"""
        # Mock sheet tree cover loss
        mock_df_loss = pd.DataFrame({
            "subnational1": ["Sumatera Selatan"],
            "threshold": [30],
            "area_ha": [9162770],
            "extent_2000_ha": [7031027],
            "extent_2010_ha": [6740751],
            "gain_2000-2012_ha": [649459],
            "tc_loss_ha_2019": [102590],
            "tc_loss_ha_2020": [108366],
            "tc_loss_ha_2021": [77866],
            "tc_loss_ha_2022": [87810],
            "tc_loss_ha_2023": [139240],
            "tc_loss_ha_2024": [3800],
        })

        # Mock sheet carbon
        mock_df_carbon = pd.DataFrame({
            "subnational1": ["Sumatera Selatan"],
            "umd_tree_cover_density_2000__threshold": [30],
            "gfw_aboveground_carbon_stocks_2000__Mg_C": [551168979],
            "gfw_forest_carbon_gross_emissions_2019__Mg_CO2e": [64381568],
            "gfw_forest_carbon_gross_emissions_2020__Mg_CO2e": [67795114],
            "gfw_forest_carbon_gross_emissions_2021__Mg_CO2e": [49699965],
            "gfw_forest_carbon_gross_emissions_2022__Mg_CO2e": [53559197],
            "gfw_forest_carbon_gross_emissions_2023__Mg_CO2e": [82593587],
            "gfw_forest_carbon_gross_emissions_2024__Mg_CO2e": [10000000],
        })

        # Mock sheet kabupaten
        mock_df_kab = pd.DataFrame({
            "subnational1": ["Sumatera Selatan", "Sumatera Selatan"],
            "subnational2": ["Banyu Asin", "Ogan Ilir"],
            "threshold": [30, 30],
            "area_ha": [1113178, 292874],
            "tc_loss_ha_2019": [13967, 5000],
            "tc_loss_ha_2020": [9969, 4000],
        })

        def side_effect(filepath, sheet_name):
            if "tree cover loss" in sheet_name and "2" not in sheet_name:
                return mock_df_loss
            elif "carbon" in sheet_name:
                return mock_df_carbon
            elif "2" in sheet_name:
                return mock_df_kab
            return pd.DataFrame()

        mock_read_excel.side_effect = side_effect

        from utils.extract_gfw import extract_gfw
        result = extract_gfw(start_year=2019, end_year=2023)

        assert isinstance(result, dict)
        assert "province" in result
        assert "carbon" in result
        assert "kabupaten" in result

    @patch('utils.extract_gfw.pd.read_excel')
    def test_extract_gfw_error_handling(self, mock_read_excel):
        """Test error handling saat file GFW tidak bisa dibaca"""
        mock_read_excel.side_effect = Exception("File not found")

        from utils.extract_gfw import extract_gfw
        result = extract_gfw(start_year=2019, end_year=2023)

        assert isinstance(result, dict)

    @patch('utils.extract_gfw.pd.read_excel')
    def test_extract_gfw_returns_dict(self, mock_read_excel):
        """Test return type selalu dict"""
        mock_read_excel.side_effect = Exception("Error")

        from utils.extract_gfw import extract_gfw
        result = extract_gfw(start_year=2019, end_year=2020)

        assert isinstance(result, dict)