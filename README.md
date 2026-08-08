# Ethiopia Financial Inclusion Forecast

Week 11 — Financial Inclusion Forecasting Challenge.

Interactive analysis and forecasting of Ethiopia’s financial inclusion indicators, with an executive Streamlit dashboard for policymakers and analysts.

---

## 1. Project Overview

This project builds a reproducible pipeline to:

- Ingest and enrich Ethiopia’s financial inclusion dataset (observations, events, impact links)
- Explore Access, Usage, and infrastructure trends
- Model how national events relate to inclusion indicators
- Produce **2025–2027** baseline and event-augmented forecasts
- Compare **Optimistic / Base / Pessimistic** scenarios with uncertainty envelopes
- Present results in a clean, interactive **Streamlit dashboard**

**Primary forecast targets**

| Indicator | Description |
|---|---|
| Account Ownership Rate | Share of adults with an account (Access) |
| Digital Payment Usage | Mobile-money account rate (Usage proxy) |

The goal is to support data-driven decisions with transparent methods, clear limitations, and stakeholder-ready visuals.

**Stakeholder report**

Open [`reports/final_report.html`](reports/final_report.html) in a browser for the full Medium-style write-up (executive summary through references). Charts load from `reports/figures/` — no internet connection required.

**Portfolio website**

Open [`index.html`](index.html) at the repo root for a portfolio case-study landing page (problem → method → insights → interactive forecast toggle → scenarios → charts). Designed for GitHub Pages.

**Live site (after Pages is enabled)**

`https://mersy11dan.github.io/ethiopia-financial-inclusion-forecast/`

---

## 2. Dashboard Features

The Streamlit app (`dashboard/app.py`) currently provides:

- **Overview** — KPI metric cards, inclusion trend, pillar and event distributions
- **Historical Trends** — Interactive Plotly time series with year-range filters, multi-indicator comparison, zoom, and event markers
- **Forecasts** — Baseline vs event-augmented paths, confidence bands, summary cards, and forecast tables
- **Scenario Analysis** — Optimistic / Base / Pessimistic selector with dynamic charts, growth rates, and policy notes
- **Downloads** — CSV exports for the forecast table, enriched dataset, and key dashboard metrics
- **About** — Methodology, forecast targets, key artefacts, and limitations

Charts use **Plotly** (interactive zoom, hover, legends). Data is loaded with Streamlit caching for fast reruns.

---

## 3. Installation Instructions

### Prerequisites

- Git
- Python (see version requirement below)
- pip

### Clone the repository

```bash
git clone <repository-url>
cd ethiopia-financial-inclusion-forecast
```

---

## 4. Required Python Version

- **Recommended:** Python **3.10 – 3.13**
- The project is developed and tested on **Python 3.13**
- Use a 64-bit CPython build from [python.org](https://www.python.org/downloads/) or your OS package manager

Check your version:

```bash
python --version
```

---

## 5. Virtual Environment Setup

Always install dependencies inside a virtual environment.

### Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If script execution is blocked:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

Deactivate when finished:

```bash
deactivate
```

---

## 6. Dependency Installation

With the virtual environment activated:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

Core packages include: `pandas`, `numpy`, `matplotlib`, `plotly`, `streamlit`, `statsmodels`, `scikit-learn`, `openpyxl`, `jupyter`, and `pytest`.

---

## 7. How to Launch the Dashboard

From the **project root** (with `venv` activated):

```bash
streamlit run dashboard/app.py
```

Streamlit will print a local URL (typically `http://localhost:8501`). Open it in your browser.

**Optional flags**

```bash
streamlit run dashboard/app.py --server.port 8501
streamlit run dashboard/app.py --server.headless true
```

**Required data**

- Enriched workbook: `data/processed/ethiopia_fi_enriched.xlsx`
- Forecast / scenario CSVs under `reports/` (produced by `notebooks/04_forecasting.ipynb`)

If the enriched file is missing, regenerate it via the enrichment script / data notebooks before launching the app.

---

## 8. Dashboard Navigation Guide

Use the **sidebar** to switch pages.

### Overview

Executive snapshot for policymakers:

- Current Account Ownership, Digital Payment Usage, Mobile Money accounts
- Counts of recorded events and tracked indicators
- High-level inclusion trend and distributions by pillar / event category
- Short policy takeaway

### Trends (Historical Trends)

Explore how indicators evolved over time:

- Account Ownership, Digital Payment Usage, Mobile Money users
- Infrastructure (4G coverage, mobile penetration, Fayda enrollment)
- Controls: year range, indicator multi-select, event markers, normalize-for-comparison
- Zoom on any Plotly chart (scroll / box-select; double-click to reset)

### Forecasts

2025–2027 projections:

- **Baseline** (linear historical trend only)
- **Event-augmented** (adds residual Fayda / IMF impacts after documented lags)
- Historical + forecast lines with confidence / uncertainty bands
- Summary cards for 2025, 2026, 2027 and detailed forecast tables

### Scenario Analysis

Interactive planning scenarios:

- Select **Optimistic**, **Base**, or **Pessimistic**
- Charts, KPIs, growth rates, and confidence envelopes update with the selection
- Side-by-side comparison of all three scenarios
- Assumptions, expected outcomes, and policy implications

### About

Methodology snapshot, primary forecast targets, key artefacts, and limitations. Points to `reports/final_report.html` for the full stakeholder report.

---

## 9. How to Download Datasets

A **Downloads** section appears at the bottom of every dashboard page (above the footer).

| Button | File name | Contents |
|---|---|---|
| Download forecast table (CSV) | `ethiopia_fi_forecast_table.csv` | Baseline, event-augmented, and uncertainty-bound forecasts |
| Download enriched dataset (CSV) | `ethiopia_fi_enriched_dataset.csv` | Full enriched unified dataset (observations, events, impact links) |
| Download key metrics (CSV) | `ethiopia_fi_dashboard_metrics.csv` | Overview KPIs and key forecast endpoints |

- Column names are normalised for clean CSV use
- Numeric fields are rounded where appropriate
- A success message appears after you click a download button

---

## 10. Troubleshooting

| Issue | What to try |
|---|---|
| `FileNotFoundError` for enriched data | Ensure `data/processed/ethiopia_fi_enriched.xlsx` exists; re-run enrichment / notebooks |
| Forecast or scenario page errors / missing CSVs | Run `notebooks/04_forecasting.ipynb` to regenerate files under `reports/` |
| `ModuleNotFoundError: streamlit` / `plotly` / `openpyxl` | Activate `venv` and run `pip install -r requirements.txt` |
| Dashboard opens but data looks empty | Confirm you launched from the **project root**, not from inside `dashboard/` |
| Port already in use | `streamlit run dashboard/app.py --server.port 8502` |
| PowerShell cannot activate `venv` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| Charts do not zoom | Use the Plotly mode bar, scroll-zoom, or drag to box-zoom; double-click to reset |
| Download button does nothing | Allow browser downloads for `localhost`; try another browser |
| Excel read errors | Confirm `openpyxl` is installed; do not open the `.xlsx` file exclusively in Excel while the app reads it |

Run unit tests (including download export checks):

```bash
pytest
```

---

## 11. Project Folder Structure

```
ethiopia-financial-inclusion-forecast/
├── index.html               # Portfolio case-study site (GitHub Pages)
├── data/
│   ├── raw/                 # Original source workbooks (immutable)
│   ├── processed/           # Enriched dataset (ethiopia_fi_enriched.xlsx)
│   └── external/            # Optional third-party inputs
├── notebooks/
│   ├── 01_data_loading.ipynb
│   ├── 02_exploratory_data_analysis.ipynb
│   ├── 03_event_impact_modeling.ipynb
│   └── 04_forecasting.ipynb
├── src/                     # Importable Python package
│   ├── data/
│   ├── features/
│   ├── models/
│   └── visualization/
├── dashboard/
│   └── app.py               # Streamlit application
├── models/                  # Model artifacts (reserved)
├── reports/
│   ├── final_report.html    # Stakeholder HTML report (open in browser)
│   ├── figures/             # Saved charts from notebooks (used by the report)
│   ├── baseline_forecast_summary.csv
│   ├── event_augmented_forecast_comparison.csv
│   ├── forecast_uncertainty_bounds.csv
│   ├── scenario_forecast_comparison.csv
│   └── scenario_summary.csv
├── tests/                   # pytest suite (e.g. download exports)
├── data_enrichment_log.md   # Enrichment documentation
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 12. Deploy the portfolio site on GitHub Pages

The portfolio site is `index.html` at the **repository root**. Relative links open the report and figures from the same repo.

### One-time setup (GitHub website)

1. Push `main` to GitHub (this repo: `mersy11dan/ethiopia-financial-inclusion-forecast`).
2. Open the repo on GitHub → **Settings** → **Pages**.
3. Under **Build and deployment**:
   - **Source:** Deploy from a branch
   - **Branch:** `main`
   - **Folder:** `/ (root)`
4. Click **Save**.
5. Wait 1–2 minutes, then open:  
   `https://mersy11dan.github.io/ethiopia-financial-inclusion-forecast/`

### Verify locally before deploying

```powershell
# From the project root — open the portfolio site
start index.html

# Or serve statically (optional)
python -m http.server 8080
# then visit http://localhost:8080/
```

### Notes

- The **Streamlit dashboard** is separate — GitHub Pages only hosts static files. Run it locally with `streamlit run dashboard/app.py`, or deploy it free on [Streamlit Community Cloud](https://streamlit.io/cloud) pointing at `dashboard/app.py`.
- If charts on the portfolio page fail to load after deploy, confirm `reports/figures/*.png` are committed (they are tracked in this repo).

---

## 13. Future Improvements

- Capture live dashboard screenshots into `final_report.html`
- Add authentication / role-based views for internal stakeholders
- Wire live refresh of forecast CSVs from a scheduled pipeline
- Expand disaggregation (gender, urban/rural) when data densifies
- Replace ordinal event magnitudes with empirically estimated effects
- Deploy the dashboard (Streamlit Community Cloud, Docker, or internal hosting)
- Add automated CI for linting, tests, and notebook smoke checks
- Internationalisation and accessibility polish for public dissemination

---

## Additional Commands

Run the test suite:

```bash
pytest
```

Work in notebooks:

```bash
jupyter notebook
# or
jupyter lab
```

---

## License & Attribution

Developed for the **10 Academy Week 11 Financial Inclusion Forecasting** challenge.  
Data sources include World Bank Findex, national operators/regulators, and curated enrichment records documented in `data_enrichment_log.md`.
