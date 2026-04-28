# 🔥🌳 SumselFire ETL Pipeline
### Climate, Fire & Deforestation Data — Sumatera Selatan (2019–2024)

> An end-to-end ETL Pipeline integrating multi-source satellite and environmental data to monitor climate conditions, fire hotspots, and deforestation patterns in South Sumatra, Indonesia.

---

## 📌 Background

South Sumatra (Sumatera Selatan) is one of Indonesia's most fire-prone provinces, particularly due to its vast peatland areas. Prolonged dry seasons, combined with human activities such as land clearing, have led to recurring large-scale wildfires — most notably the catastrophic 2019 fire season, which blanketed the region in dense haze for months.

This pipeline integrates **climate data**, **satellite fire detection**, and **deforestation records** from three credible sources to build a comprehensive environmental dataset — serving as the foundation for future analysis and machine learning models such as **Fire Risk Prediction** and **Deforestation Monitoring**.

---

## 🎯 Project Objectives

1. Build a modular, reproducible ETL pipeline for environmental monitoring
2. Integrate multi-source data (NASA POWER + NASA FIRMS + Global Forest Watch)
3. Produce a clean, analysis-ready dataset for South Sumatra (2019–2024)
4. Provide a scalable foundation for future ML/DL modeling

---

## 📂 Project Structure

```
sumselfire-etl-pipeline/
│
├── utils/
│   ├── extract_nasa_power.py   # Climate data extraction (NASA POWER API)
│   ├── extract_firms.py        # Fire hotspot extraction (NASA FIRMS API)
│   ├── extract_gfw.py          # Deforestation data extraction (GFW)
│   ├── transform.py            # Data cleaning & transformation
│   └── load.py                 # Data loading to CSV & Google Sheets
│
├── tests/
│   ├── test_extract.py         # Unit tests for extract functions
│   ├── test_transform.py       # Unit tests for transform functions
│   └── test_load.py            # Unit tests for load functions
│
├── data/                       # Raw input data (not tracked in git)
│   └── IDN.xlsx                # GFW Indonesia dataset
│
├── output/                     # Pipeline output CSVs (not tracked in git)
│   ├── nasa_power.csv
│   ├── firms_hotspot.csv
│   ├── firms_monthly.csv
│   ├── gfw_province.csv
│   ├── gfw_carbon.csv
│   └── gfw_kabupaten.csv
│
├── main.py                     # Pipeline orchestrator
├── requirements.txt            # Python dependencies
├── .env                        # API keys (not tracked in git)
├── .gitignore
└── README.md
```

---

## 🗂️ Data Sources

| Source | Data | Coverage | Access |
|---|---|---|---|
| **NASA POWER API** | Daily climate (temp, rain, humidity, wind, solar) | 15 kabupaten/kota in Sumsel | Free, no key required |
| **NASA FIRMS API** | Fire hotspot detection (VIIRS SNPP SP) | Entire South Sumatra bbox | Free MAP KEY required |
| **Global Forest Watch** | Tree cover loss & carbon emissions | 15 kabupaten/kota in Sumsel | Free download |

---

## ⚙️ ETL Pipeline

### 🔵 Extract

**NASA POWER** — Daily climate data for all 15 kabupaten/kota in South Sumatra:
- Palembang, OKI, Musi Banyuasin, Banyuasin, Ogan Ilir, Muara Enim, Musi Rawas, Lahat, OKU, OKU Timur, OKU Selatan, Empat Lawang, Prabumulih, Pagar Alam, Lubuklinggau

**NASA FIRMS** — Fire hotspot data using bounding box Sumsel:
- `102.0, -4.5, 106.5, -1.5` (lon_min, lat_min, lon_max, lat_max)
- Source: `VIIRS_SNPP_SP` (Standard Processing — historical data)
- Batch processing: 5 days per request (API limit)

**GFW** — Tree cover loss & carbon emissions:
- Province level (Sumatera Selatan)
- Kabupaten level (15 kabupaten/kota)
- Threshold: 30% canopy cover

### 🟡 Transform

| Dataset | Transformations Applied |
|---|---|
| NASA POWER | Date parsing, replace NASA missing value (-999 → NaN), column renaming, deduplication |
| FIRMS | Date parsing, filter low-confidence hotspots, column renaming, deduplication |
| FIRMS Monthly | Aggregate daily → monthly (hotspot count, total FRP, avg brightness) |
| GFW | Deduplication, null handling, add deforestation rate (%), type casting |

### 🟢 Load

Data saved to **2 destinations**:
- **CSV** → `output/` folder (6 files)
- **Google Sheets** → `sumselfire_etl_data` (6 sheets)

---

## 📊 Dataset Summary

| Output File | Rows | Description |
|---|---|---|
| `nasa_power.csv` | **32,880** | Daily climate data (15 locations × 6 years) |
| `firms_hotspot.csv` | **128,054** | Fire hotspot detections (2019–2024) |
| `firms_monthly.csv` | **72** | Monthly fire aggregates (12 months × 6 years) |
| `gfw_province.csv` | **6** | Annual tree cover loss — Sumsel province |
| `gfw_carbon.csv` | **6** | Annual carbon emissions — Sumsel province |
| `gfw_kabupaten.csv` | **90** | Annual tree cover loss — 15 kabupaten/kota |

**Coverage:** 2019–2024 | **Region:** Sumatera Selatan, Indonesia

**15 Kabupaten/Kota covered:**
Banyuasin, Empat Lawang, Lahat, Lubuklinggau, Muara Enim, Musi Banyuasin, Musi Rawas, OKI, OKU, OKU Selatan, OKU Timur, Ogan Ilir, Pagar Alam, Palembang, Prabumulih

---

## 🔭 Future Development

This ETL pipeline is designed as **Phase 1** of a larger data science project:

```
Phase 1 (Current): ETL Pipeline
         ↓
Phase 2: Exploratory Data Analysis (EDA)
         ↓
Phase 3: ML Modeling
       ├── Fire Risk Prediction
       │   (Climate + FIRMS → predict fire risk by location/month)
       └── Deforestation Analysis
           (GFW + FIRMS → trend analysis & anomaly detection)
```

---

## 🛠️ Tech Stack

| Library | Usage |
|---|---|
| `requests` | HTTP requests to NASA APIs |
| `pandas` | Data manipulation & transformation |
| `numpy` | Numerical operations |
| `gspread` + `gspread_dataframe` | Google Sheets integration |
| `google-auth` | Google API authentication |
| `python-dotenv` | Environment variable management |
| `openpyxl` | Reading GFW Excel files |
| `pytest` + `pytest-cov` | Unit testing & coverage |

---

## 🚀 How to Run

### 1. Clone the repository
```bash
git clone https://github.com/nabilanabila19/sumselfire-etl-pipeline.git
cd sumselfire-etl-pipeline
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Setup environment variables
Create a `.env` file in the root directory:
```
FIRMS_MAP_KEY=your_nasa_firms_map_key
GFW_API_KEY=your_gfw_api_key
```

Get your free NASA FIRMS MAP KEY at: https://firms.modaps.eosdis.nasa.gov/api/map_key/

### 4. Prepare data files
- Place `IDN.xlsx` (downloaded from GFW) in the `data/` folder
- Place `credentials.json` (Google Sheets API service account) in the root folder
- Share your Google Spreadsheet (`sumselfire_etl_data`) with the service account email as Editor

### 5. Run the pipeline
```bash
python main.py
```

> ⚠️ **Note:** Full pipeline (2019–2024) takes approximately **18–20 minutes** to complete due to NASA FIRMS batch processing limits (5 days/request).

### 6. Run unit tests
```bash
# Run all tests
python -m pytest tests/

# Run with coverage
python -m pytest --cov=utils tests/
```

---

## 📊 Output — Google Sheets

Access the pipeline output:
🔗 [sumselfire_etl_data — Google Sheets](https://docs.google.com/spreadsheets/d/1yFx6pGB5GVtQz1HE81eBdZ_cVR-hLm0MnPHMR8aQc50/edit?usp=sharing)

---

## 🔒 Security Notes

The following files contain sensitive credentials and are **excluded from this repository**:
- `.env` — API keys (FIRMS MAP KEY, GFW API KEY)
- `credentials.json` — Google Sheets service account private key
- `output/` — Pipeline output (large files)
- `data/` — Raw input data

---
