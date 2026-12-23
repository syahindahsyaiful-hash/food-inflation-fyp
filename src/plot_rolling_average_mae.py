"""
Chart: average rolling-validation MAE per input set, one panel per horizon.

Reads outputs/rolling_validation_results.csv (made by 04b_rolling_validation.py, seeds 0-4)
and saves outputs/rolling_average_mae.png. Uses validation results only, no test months.
Each panel has its own x-axis, because errors grow a lot with the horizon.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from common import HORIZONS, OUTPUTS

SAME_AS_LAST = "Same as last value"
SURFACE, INK, INK_2, INK_3, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e6e5e0"
BAR = "#2a78d6"

results = pd.read_csv(OUTPUTS / "rolling_validation_results.csv")
sets = [s for s in results["inputs"].unique() if s != SAME_AS_LAST]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "text.color": INK,
                     "axes.labelcolor": INK_2, "xtick.color": INK_2, "ytick.color": INK})
fig, axes = plt.subplots(1, len(HORIZONS), figsize=(16, 4.8), sharey=True, facecolor=SURFACE)

for ax, h in zip(axes, HORIZONS):
    part = results[results["horizon_months"] == h].set_index("inputs")
    values = part.loc[sets, "average"]
    reference = part.loc[SAME_AS_LAST, "average"]
    y = range(len(sets))

    ax.set_facecolor(SURFACE)
    ax.barh(y, values, height=0.62, color=BAR, zorder=2)
    for yi, v in zip(y, values):
        # value inside the bar end, so it never collides with the dashed line
        ax.text(v - reference * 0.02, yi, f"{v:.2f}", va="center", ha="right", fontsize=8,
                color="white", fontweight="bold", zorder=4)
    ax.axvline(reference, color=INK, linestyle=(0, (4, 3)), linewidth=1.5, zorder=3)
    ax.text(reference, -0.85, f"same as last\nvalue {reference:.2f}", ha="right", va="bottom",
            fontsize=8, color=INK)

    ax.set_xlim(0, max(values.max(), reference) * 1.18)
    ax.set_title(f"{h} month{'s' if h > 1 else ''} ahead", loc="left", fontsize=10.5,
                 fontweight="bold", pad=22)
    ax.set_xlabel("average MAE (% points)")
    ax.grid(axis="x", color=GRID, linewidth=0.8, zorder=0)
    ax.tick_params(length=0)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

axes[0].set_yticks(range(len(sets)))
axes[0].set_yticklabels(sets)
axes[0].invert_yaxis()
fig.suptitle("Rolling validation: average error over three 12-month windows (lower is better)",
             x=0.01, ha="left", fontsize=12.5, fontweight="bold")
fig.text(0.01, 0.905, "Mean over 5 seeds. Windows: Oct 2021-Sep 2022, Oct 2022-Sep 2023, "
         "Oct 2023-Sep 2024 (training months only). Each panel has its own scale.",
         fontsize=9, color=INK_2)
fig.tight_layout(rect=(0, 0, 1, 0.89))
out = OUTPUTS / "rolling_average_mae.png"
fig.savefig(out, dpi=200, facecolor=SURFACE)
print(f"Saved outputs/{out.name}")
