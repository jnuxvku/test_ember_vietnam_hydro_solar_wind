# Seasonal Complementarity of Solar and Wind Power for Filling Dry-Season Hydropower Gaps in Vietnam

Team project for the JNU–VKU Net-Zero Hackathon.

**Problem.** Vietnam relies heavily on hydropower, but output drops sharply in the dry season (roughly January–May). Part of that gap is filled by coal, which raises emissions. This project quantifies the gap and builds toward a tool that shows how much solar and wind could fill it.

This repository contains the first two steps: **(1) data exploration** and **(2) a baseline forecasting model**.

## Repository structure

```
.
├── hydro_gap_chart.py                         # Step 1: dry-season gap analysis + chart
├── forecast_hydro_baseline.py                 # Step 2: baseline ML forecast of hydropower
├── release_generation_monthly_global.csv      # Input data (Ember, monthly, global)
├── requirements.txt
└── README.md
```

Running the scripts also creates: `vn_monthly_generation.csv`, `hydro_coal_monthly.png`, `forecast_hydro.png`.

## Data

- **Source:** [Ember](https://ember-energy.org/data) – Monthly Electricity Data (`release_generation_monthly_global.csv`).
- **Used here:** rows where `Area == "Viet Nam"` (note the space), columns `Electricity source` and `Generation (TWh)`.
- **Coverage for Vietnam:** January 2019 – October 2026 (94 months). National totals only, no regional breakdown.
- Please check Ember's website for the current license and cite Ember when reusing the data.

## Setup

Python 3.10+ is recommended (3.12 is the safest choice for library compatibility).

```bash
py -m pip install -r requirements.txt
```

Keep the CSV in the same folder as the scripts.

## Script 1: `hydro_gap_chart.py`

**Goal:** show the dry-season hydropower gap and how coal moves with it.

What it does:
1. Loads the Ember CSV and filters Vietnam.
2. Pivots the data into one row per month and one column per source (Hydro, Coal, Gas, Solar, Wind, Total generation, Demand), saved as `vn_monthly_generation.csv`.
3. Averages each calendar month across years.
4. Computes the **hydropower gap** = (annual mean hydropower − monthly hydropower), counting only months below the mean.
5. Plots hydropower and coal by month and saves `hydro_coal_monthly.png`.

Run:
```bash
py hydro_gap_chart.py
```

Key results (2019–2026 average):
- Hydropower averages about **7.2 TWh/month**, but only **4.3–4.7 TWh/month in January–April**.
- Total dry-season gap is about **12.2 TWh/year**.
- Coal peaks at **13–14 TWh/month in March–May**, when hydropower is lowest.

![Hydropower and coal by month](hydro_coal_monthly.png)

Caveat: March–May is also the hot season with higher cooling demand, so coal rises because of both lower hydropower and higher demand. This chart alone does not prove causation.

## Script 2: `forecast_hydro_baseline.py`

**Goal:** a first machine-learning baseline that forecasts monthly hydropower using Ember data only (no weather yet).

What it does:
1. Builds features: month (as sin/cos to capture seasonality), last month's output (`lag1`), and the same month last year (`lag12`).
2. Splits **by time** (no random split, to avoid leakage): train before 2024-01, test from 2024-01.
3. Compares three models using MAE (TWh/month, lower is better):
   - **Baseline:** average of the same calendar month in the training years
   - **Ridge regression**
   - **Random Forest**
4. Saves a plot of actual vs. predicted values (`forecast_hydro.png`).

Run:
```bash
py forecast_hydro_baseline.py
```

Results on the test period (2024-01 to 2026-10):

| Model | MAE (TWh/month) |
|---|---|
| Baseline (monthly mean) | 1.71 |
| Ridge regression | **1.01** |
| Random Forest | 1.52 |

The simple Ridge model performs best. Random Forest barely beats the baseline because only about 48 training months are available, which is too little for a more complex model.

## Limitations

- The model uses last month's real output, so it only forecasts **one month ahead**. An early-warning tool for the whole dry season needs weather and climate features.
- Only ~94 months of data exist (since 2019), so models must stay simple.
- Data is national, not regional.

## Next steps

1. Download weather data (NASA POWER / ERA5-Land) for key hydropower regions and add rainfall, runoff and the ENSO index (ONI) as features.
2. Retrain and test whether weather features reduce the error versus this baseline.
3. Compute the forecast hydropower gap and optimize how much solar and wind is needed to fill it, with avoided CO₂.
4. Build an interactive dashboard (Streamlit) and a natural-language assistant on top of the model.

## Team
VOLT