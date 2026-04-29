import pytest
import pandas as pd
import numpy as np
from utils.transform import (
    transform_nasa_power,
    transform_firms,
    transform_gfw,
    aggregate_firms_monthly,
    transform_all
)


# ─────────────────────────────────────────────
# FIXTURES
# ─────────────────────────────────────────────

@pytest.fixture
def sample_nasa_df():
    return pd.DataFrame({
        "location":          ["Palembang", "Palembang", "OKI", "OKI"],
        "latitude":          [-2.9761, -2.9761, -3.5161, -3.5161],
        "longitude":         [104.7458, 104.7458, 105.7336, 105.7336],
        "date":              ["20190901", "20190902", "20190901", "20190902"],
        "T2M":               [26.5, 27.0, 25.8, -999],
        "T2M_MAX":           [31.0, 31.5, 30.5, 30.0],
        "T2M_MIN":           [23.0, 23.5, 22.5, 22.0],
        "PRECTOTCORR":       [0.0, 2.5, 0.0, 0.0],
        "RH2M":              [85.0, 87.0, 83.0, 84.0],
        "WS2M":              [1.2, 1.5, 1.0, 1.1],
        "ALLSKY_SFC_SW_DWN": [16.5, 15.0, 17.0, 16.0],
        "timestamp":         ["2026-04-28 07:00:00"] * 4
    })


@pytest.fixture
def sample_firms_df():
    return pd.DataFrame({
        "latitude":    [-2.976, -3.516, -2.527, -2.976],
        "longitude":   [104.745, 105.733, 103.758, 104.745],
        "bright_ti4":  [340.2, 335.1, 330.5, 340.2],
        "scan":        [0.43, 0.42, 0.40, 0.43],
        "track":       [0.38, 0.37, 0.36, 0.38],
        "acq_date":    ["2019-09-01", "2019-09-01", "2019-09-02", "2019-09-01"],
        "acq_time":    [612, 612, 615, 612],
        "satellite":   ["N", "N", "N", "N"],
        "confidence":  ["n", "h", "l", "n"],
        "version":     [2, 2, 2, 2],
        "bright_ti5":  [295.8, 290.1, 285.0, 295.8],
        "frp":         [6.49, 4.20, 3.01, 6.49],
        "daynight":    ["D", "D", "D", "D"],
        "timestamp":   ["2026-04-28 07:00:00"] * 4
    })


@pytest.fixture
def sample_gfw_dict():
    df_province = pd.DataFrame({
        "province":         ["Sumatera Selatan"] * 3,
        "year":             [2019, 2020, 2021],
        "tc_loss_ha":       [102590, 108366, 77866],
        "area_ha":          [9162770] * 3,
        "extent_2000_ha":   [7031027] * 3,
        "extent_2010_ha":   [6740751] * 3,
        "gain_2000_2012_ha":[649459] * 3,
        "timestamp":        ["2026-04-28 07:00:00"] * 3
    })
    df_carbon = pd.DataFrame({
        "province":                 ["Sumatera Selatan"] * 3,
        "year":                     [2019, 2020, 2021],
        "carbon_emissions_MgCO2e":  [64381568, 67795114, 49699965],
        "carbon_stocks_2000_MgC":   [551168979] * 3,
        "timestamp":                ["2026-04-28 07:00:00"] * 3
    })
    df_kab = pd.DataFrame({
        "province":  ["Sumatera Selatan"] * 4,
        "kabupaten": ["Banyu Asin", "Banyu Asin", "Ogan Ilir", "Ogan Ilir"],
        "year":      [2019, 2020, 2019, 2020],
        "tc_loss_ha":[13967, 9969, 5000, 4000],
        "area_ha":   [1113178, 1113178, 292874, 292874],
        "timestamp": ["2026-04-28 07:00:00"] * 4
    })
    return {"province": df_province, "carbon": df_carbon, "kabupaten": df_kab}


# ─────────────────────────────────────────────
# TEST TRANSFORM NASA POWER
# ─────────────────────────────────────────────

class TestTransformNasaPower:

    def test_transform_returns_dataframe(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        assert isinstance(result, pd.DataFrame)

    def test_transform_date_parsed(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        assert pd.api.types.is_datetime64_any_dtype(result["date"])

    def test_transform_columns_renamed(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        assert "temp_avg_c" in result.columns
        assert "precipitation_mm" in result.columns
        assert "humidity_pct" in result.columns
        assert "wind_speed_ms" in result.columns

    def test_transform_missing_value_replaced(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        # Nilai -999 harus diganti NaN
        assert not (result["temp_avg_c"] == -999).any()

    def test_transform_year_month_added(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        assert "year" in result.columns
        assert "month" in result.columns
        assert "day" in result.columns

    def test_transform_no_duplicates(self, sample_nasa_df):
        result = transform_nasa_power(sample_nasa_df)
        assert not result.duplicated(subset=["location", "date"]).any()

    def test_transform_empty_dataframe(self):
        result = transform_nasa_power(pd.DataFrame())
        assert isinstance(result, pd.DataFrame)
        assert result.empty


# ─────────────────────────────────────────────
# TEST TRANSFORM FIRMS
# ─────────────────────────────────────────────

class TestTransformFirms:

    def test_transform_returns_dataframe(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        assert isinstance(result, pd.DataFrame)

    def test_transform_filter_low_confidence(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        # Confidence 'l' (low) harus difilter
        assert "l" not in result["confidence"].values

    def test_transform_columns_renamed(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        assert "fire_radiative_power_mw" in result.columns
        assert "brightness_ti4_k" in result.columns
        assert "date" in result.columns

    def test_transform_date_parsed(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        assert pd.api.types.is_datetime64_any_dtype(result["date"])

    def test_transform_year_month_added(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        assert "year" in result.columns
        assert "month" in result.columns

    def test_transform_no_duplicates(self, sample_firms_df):
        result = transform_firms(sample_firms_df)
        assert not result.duplicated(subset=["latitude", "longitude", "date"]).any()

    def test_transform_empty_dataframe(self):
        result = transform_firms(pd.DataFrame())
        assert isinstance(result, pd.DataFrame)
        assert result.empty


# ─────────────────────────────────────────────
# TEST TRANSFORM GFW
# ─────────────────────────────────────────────

class TestTransformGfw:

    def test_transform_returns_dict(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        assert isinstance(result, dict)

    def test_transform_has_all_keys(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        assert "province" in result
        assert "carbon" in result
        assert "kabupaten" in result

    def test_transform_deforestation_rate_added(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        assert "deforestation_rate_pct" in result["province"].columns
        assert "deforestation_rate_pct" in result["kabupaten"].columns

    def test_transform_deforestation_rate_valid(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        # Rate harus antara 0-100%
        assert (result["province"]["deforestation_rate_pct"] >= 0).all()
        assert (result["province"]["deforestation_rate_pct"] <= 100).all()

    def test_transform_no_duplicates(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        assert not result["province"].duplicated(subset=["province", "year"]).any()
        assert not result["carbon"].duplicated(subset=["province", "year"]).any()

    def test_transform_year_is_int(self, sample_gfw_dict):
        result = transform_gfw(sample_gfw_dict)
        assert result["province"]["year"].dtype == int

    def test_transform_empty_dict(self):
        result = transform_gfw({})
        assert isinstance(result, dict)


# ─────────────────────────────────────────────
# TEST AGGREGATE FIRMS MONTHLY
# ─────────────────────────────────────────────

class TestAggregateFirmsMonthly:

    def test_aggregate_returns_dataframe(self, sample_firms_df):
        firms_clean = transform_firms(sample_firms_df)
        result = aggregate_firms_monthly(firms_clean)
        assert isinstance(result, pd.DataFrame)

    def test_aggregate_has_required_columns(self, sample_firms_df):
        firms_clean = transform_firms(sample_firms_df)
        result = aggregate_firms_monthly(firms_clean)
        assert "year" in result.columns
        assert "month" in result.columns
        assert "hotspot_count" in result.columns
        assert "total_frp_mw" in result.columns

    def test_aggregate_hotspot_count_positive(self, sample_firms_df):
        firms_clean = transform_firms(sample_firms_df)
        result = aggregate_firms_monthly(firms_clean)
        assert (result["hotspot_count"] > 0).all()

    def test_aggregate_empty_dataframe(self):
        result = aggregate_firms_monthly(pd.DataFrame())
        assert isinstance(result, pd.DataFrame)


# ─────────────────────────────────────────────
# TEST TRANSFORM ALL
# ─────────────────────────────────────────────

class TestTransformAll:

    def test_transform_all_returns_dict(self, sample_nasa_df, sample_firms_df, sample_gfw_dict):
        result = transform_all(sample_nasa_df, sample_firms_df, sample_gfw_dict)
        assert isinstance(result, dict)

    def test_transform_all_has_all_keys(self, sample_nasa_df, sample_firms_df, sample_gfw_dict):
        result = transform_all(sample_nasa_df, sample_firms_df, sample_gfw_dict)
        expected_keys = ["nasa_power", "firms", "firms_monthly", "gfw_province", "gfw_carbon", "gfw_kabupaten"]
        for key in expected_keys:
            assert key in result

    def test_transform_all_dataframes_not_none(self, sample_nasa_df, sample_firms_df, sample_gfw_dict):
        result = transform_all(sample_nasa_df, sample_firms_df, sample_gfw_dict)
        for key, df in result.items():
            assert isinstance(df, pd.DataFrame), f"{key} bukan DataFrame"