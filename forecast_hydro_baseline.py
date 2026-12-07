

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error

BASE_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------
# 1. Load Vietnam hydropower (monthly, TWh)
# ---------------------------------------------------------------
df = pd.read_csv(BASE_DIR / "release_generation_monthly_global.csv")
vn = df[(df["Area"] == "Viet Nam") & (df["Electricity source"] == "Hydro")].copy()
vn["Date"] = pd.to_datetime(vn["Date"])
hydro = vn.set_index("Date")["Generation (TWh)"].sort_index().dropna()
hydro = hydro.asfreq("MS")  # make sure every month exists

# ---------------------------------------------------------------
# 2. Features: season (month as sin/cos) + past values (lags)
# ---------------------------------------------------------------
data = pd.DataFrame({"hydro": hydro})
data["month"] = data.index.month
data["month_sin"] = np.sin(2 * np.pi * data["month"] / 12)
data["month_cos"] = np.cos(2 * np.pi * data["month"] / 12)
data["lag1"] = data["hydro"].shift(1)    # last month
data["lag12"] = data["hydro"].shift(12)  # same month last year
data = data.dropna()

FEATURES = ["month_sin", "month_cos", "lag1", "lag12"]

# ---------------------------------------------------------------
# 3. Time-based split (NEVER random split for time series)
# ---------------------------------------------------------------
SPLIT = "2024-01-01"
train = data[data.index < SPLIT]
test = data[data.index >= SPLIT]
print(f"Train: {train.index.min():%Y-%m} to {train.index.max():%Y-%m} ({len(train)} months)")
print(f"Test:  {test.index.min():%Y-%m} to {test.index.max():%Y-%m} ({len(test)} months)")
print()

# ---------------------------------------------------------------
# 4. Baseline vs models
# ---------------------------------------------------------------
# Baseline: average of the same calendar month in the training years
month_mean = train.groupby("month")["hydro"].mean()
pred_base = test["month"].map(month_mean)

rf = RandomForestRegressor(n_estimators=300, max_depth=4, min_samples_leaf=3,
                           random_state=42)
rf.fit(train[FEATURES], train["hydro"])
pred_rf = pd.Series(rf.predict(test[FEATURES]), index=test.index)

ridge = Ridge(alpha=1.0)
ridge.fit(train[FEATURES], train["hydro"])
pred_ridge = pd.Series(ridge.predict(test[FEATURES]), index=test.index)

results = {
    "Baseline (monthly mean)": mean_absolute_error(test["hydro"], pred_base),
    "Ridge regression": mean_absolute_error(test["hydro"], pred_ridge),
    "Random Forest": mean_absolute_error(test["hydro"], pred_rf),
}
print("MAE on test set (TWh, lower is better):")
for name, mae in results.items():
    print(f"  {name:<26} {mae:.2f}")

best = min(results, key=results.get)
print(f"\nBest model: {best}")
if best == "Baseline (monthly mean)":
    print("-> ML does not beat the simple baseline yet. This is expected with")
    print("   only 4 features and ~50 training months. Weather data is needed.")

# ---------------------------------------------------------------
# 5. Plot: actual vs predicted on the test period
# ---------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(test.index, test["hydro"], marker="o", label="Actual", color="black")
ax.plot(test.index, pred_base, marker="s", linestyle="--", label="Baseline")
ax.plot(test.index, pred_rf, marker="^", label="Random Forest")
ax.set_ylabel("Hydropower (TWh/month)")
ax.set_title("Hydropower forecast on test period (Vietnam)")
ax.legend()
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig(BASE_DIR / "forecast_hydro.png", dpi=150)
plt.show()