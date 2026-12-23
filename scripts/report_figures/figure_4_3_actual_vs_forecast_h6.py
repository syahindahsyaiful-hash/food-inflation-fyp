"""
Figure 4.3 (report): actual food inflation vs forecasts on the 23 test months, 6 months ahead.

READ ONLY: this script only reads saved results. It trains nothing and does not run the final test.
It never writes outside outputs/report_figures/.

Input (read only):
  - outputs/final_test_predictions.csv  (per-month test forecasts for every horizon, input set and seed)
  - outputs/final_test_results.csv      (official test errors, used for the cross-check)
Output:
  - outputs/report_figures/Figure_4_3_actual_vs_forecast_h6.png  (300 dpi, no title)
  - outputs/report_figures/Figure_4_3_data_h6.csv                (the plotted numbers)

Lines: Actual; main LSTM (FAO + PPI) and food-only LSTM, each the mean of the 5 seeds; naive baseline
("same as last value", the food_yoy of the last known month).
Cross-check: the mean of the 5 per-seed MAEs must equal final_test_results.csv (and the expected values).
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[2]
PREDICTIONS = PROJECT / "outputs" / "final_test_predictions.csv"
RESULTS = PROJECT / "outputs" / "final_test_results.csv"
OUT_DIR = PROJECT / "outputs" / "report_figures"
FIGURE = OUT_DIR / "Figure_4_3_actual_vs_forecast_h6.png"
TABLE = OUT_DIR / "Figure_4_3_data_h6.csv"

HORIZON = 6
MAIN, FOOD, NAIVE = "+ FAO and PPI", "Food inflation only", "Same as last value"
EXPECTED_MAE = {MAIN: 0.866, FOOD: 0.745, NAIVE: 0.548}   # from the final test (rounded to 3 decimals)
TOL = 0.0005

# ---- 1. Read the saved per-month test forecasts (6 months ahead) --------------------------
p = pd.read_csv(PREDICTIONS, dtype={"target_month": str, "seed": str})
p = p[p["horizon_months"] == HORIZON]
months = sorted(p["target_month"].unique())
assert len(months) == 23 and months[0] == "2024-10" and months[-1] == "2026-08", "Expected the 23 test months"

# ---- 2. Cross-check against the official final test results ----------------------------------
official = pd.read_csv(RESULTS)
official = official[official["horizon_months"] == HORIZON].set_index("inputs")["MAE_mean"]
line_mae = {}
for name in (MAIN, FOOD, NAIVE):
    g = p[p["inputs"] == name]
    n_seeds = g["seed"].nunique()
    assert n_seeds == (1 if name == NAIVE else 5), f"{name}: expected {'1' if name == NAIVE else '5'} seed(s)"
    per_seed = g.groupby("seed").apply(lambda d: np.mean(np.abs(d["actual"] - d["forecast"])), include_groups=False)
    mae = float(per_seed.mean())
    assert abs(mae - official[name]) < 1e-9, f"{name}: {mae} differs from final_test_results.csv {official[name]}"
    assert abs(mae - EXPECTED_MAE[name]) < TOL, f"{name}: MAE {mae:.4f} differs from expected {EXPECTED_MAE[name]}"
    line = g.groupby("target_month")["forecast"].mean()
    actual = g.groupby("target_month")["actual"].first()
    line_mae[name] = float(np.mean(np.abs(actual - line)))
    print(f"{name:22s} mean of per-seed MAE {mae:.4f} (official {official[name]:.4f}, expected {EXPECTED_MAE[name]}) "
          f"| MAE of the plotted seed-mean line {line_mae[name]:.4f}")

# ---- 3. The plotted series (mean of the 5 seeds for the LSTMs) --------------------------------
def series(name):
    return p[p["inputs"] == name].groupby("target_month")["forecast"].mean().reindex(months)

data = pd.DataFrame({
    "month": months,
    "actual": p[p["inputs"] == NAIVE].set_index("target_month")["actual"].reindex(months).to_numpy(),
    "main_lstm_fao_ppi": series(MAIN).to_numpy(),
    "food_only_lstm": series(FOOD).to_numpy(),
    "naive_same_as_last": series(NAIVE).to_numpy(),
})
assert data.isna().sum().sum() == 0
OUT_DIR.mkdir(parents=True, exist_ok=True)
data.round(4).to_csv(TABLE, index=False)

# ---- 4. Figure (no title inside the image; fonts >= 11) -------------------------------------
plt.rcParams.update({"font.size": 11, "axes.labelsize": 12, "xtick.labelsize": 11, "ytick.labelsize": 11,
                     "legend.fontsize": 11})
x = pd.to_datetime(data["month"] + "-01")
fig, ax = plt.subplots(figsize=(8.0, 4.6))
ax.plot(x, data["actual"], color="#1E2A32", linewidth=2.2, marker="o", markersize=5, label="Actual", zorder=4)
ax.plot(x, data["main_lstm_fao_ppi"], color="#C26A12", linewidth=2, marker="s", markersize=4.5,
        label="Main LSTM (FAO + PPI)", zorder=3)
ax.plot(x, data["food_only_lstm"], color="#2A78D6", linewidth=2, marker="^", markersize=5,
        label="Food-only LSTM", zorder=3)
ax.plot(x, data["naive_same_as_last"], color="#7D8A94", linewidth=2, linestyle="--",
        label="Naive baseline (last known value)", zorder=2)
ax.set_xlabel("Month")
ax.set_ylabel("Food & Beverages CPI inflation\n(%, year-on-year)")
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.set_xlim(x.iloc[0] - pd.Timedelta(days=12), x.iloc[-1] + pd.Timedelta(days=12))
ax.grid(axis="y", color="#DCE5E0", linewidth=0.8)
ax.set_axisbelow(True)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(FIGURE, dpi=300, facecolor="white")
print(f"Saved {FIGURE.relative_to(PROJECT)} and {TABLE.relative_to(PROJECT)}")
