"""
Dry-season hydropower gap analysis for Vietnam (Ember data).

How to run:
    1. Put this file in the same folder as release_generation_monthly_global.csv
    2. Install libraries:  py -m pip install pandas matplotlib
    3. Run:                py hydro_gap_chart.py

Output: prints summary tables, saves hydro_coal_monthly.png
        and vn_monthly_generation.csv
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------------
# 1. Load data (look for the CSV in the same folder as this script)
# ---------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "release_generation_monthly_global.csv"

df = pd.read_csv(CSV_PATH)

# Note: in the Ember file the country name is "Viet Nam" (with a space)
vn = df[df["Area"] == "Viet Nam"].copy()
vn["Date"] = pd.to_datetime(vn["Date"])

# ---------------------------------------------------------------
# 2. Wide table: one row per month, one column per electricity source
# ---------------------------------------------------------------
wide = vn.pivot_table(
    index="Date",
    columns="Electricity source",
    values="Generation (TWh)",
)
wide = wide[["Hydro", "Coal", "Gas", "Solar", "Wind", "Total generation", "Demand"]]
wide["month"] = wide.index.month

wide.drop(columns="month").to_csv(BASE_DIR / "vn_monthly_generation.csv")

# ---------------------------------------------------------------
# 3. Monthly averages and hydropower gap
# ---------------------------------------------------------------
monthly = wide.groupby("month")[["Hydro", "Coal", "Solar", "Wind"]].mean()

hydro_avg = monthly["Hydro"].mean()
monthly["Hydro_gap"] = (hydro_avg - monthly["Hydro"]).clip(lower=0)

print("Monthly average generation (TWh):")
print(monthly.round(2))
print()
print(f"Average hydropower over the year: {hydro_avg:.2f} TWh/month")
print(f"Total dry-season gap: {monthly['Hydro_gap'].sum():.1f} TWh/year")

# ---------------------------------------------------------------
# 4. Chart: hydropower and coal by month
# ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 5))
monthly[["Hydro", "Coal"]].plot(ax=ax, marker="o")
ax.axhline(hydro_avg, linestyle="--", color="gray", label="Hydro annual average")
ax.set_xticks(range(1, 13))
ax.set_xlabel("Month")
ax.set_ylabel("TWh")
ax.set_title("Hydropower and coal generation by month (Vietnam, Ember)")
ax.legend()
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(BASE_DIR / "hydro_coal_monthly.png", dpi=150)
plt.show()