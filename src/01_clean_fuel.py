"""
Step 3b - Clean the weekly retail fuel prices into monthly features.

What this script does, in simple words:
  1. Read the raw fuel file (data/raw is never changed). Keep only the price LEVELS
     (series_type == 'level') for ron95, ron97 and diesel.
  2. Weekly % change: how much each week's price changed compared with the week before.
  3. For each fuel and each month:
       _mean, _min, _max  = average, lowest and highest weekly price in that month
       _vol               = spread (standard deviation) of that month's weekly % changes
                            (0 if there is only one price, because one number has no spread)
  4. Months with NO price at all (2018-09) take the LAST announced weekly price
     (not the previous month's average).
  5. _pct = % change of the monthly average compared with the month before. This is done
     BEFORE cutting to the study period, so Apr 2017 is compared with Mar 2017.
  6. Keep only Apr 2017 - Aug 2026 (113 months), check everything, save to
     data/clean/fuel_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "fuelprice_2026-10-06.parquet"
OUT_FILE = PROJECT / "data" / "clean" / "fuel_monthly.csv"

START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113
FUELS = ["ron95", "ron97", "diesel"]

# ---- 1. Read the raw file and keep the weekly price levels --------------------
raw = pd.read_parquet(RAW_FILE)
print(f"Read {RAW_FILE.name}: {raw.shape[0]} rows x {raw.shape[1]} columns")

weekly = raw[raw["series_type"] == "level"][["date"] + FUELS].copy()
weekly["date"] = pd.to_datetime(weekly["date"])     # the raw dates are plain dates
weekly = weekly.sort_values("date").reset_index(drop=True)
weekly["month"] = weekly["date"].dt.to_period("M")
print(f"Weekly price levels: {len(weekly)} rows, "
      f"{weekly['date'].min():%d %b %Y} to {weekly['date'].max():%d %b %Y}")
assert weekly["date"].duplicated().sum() == 0, "Some weeks appear twice"
assert weekly[FUELS].isna().sum().sum() == 0, "Some weekly prices are missing"

# ---- 2. Weekly % change -------------------------------------------------------
# Each week is compared with the week before it in the WHOLE series. So the first
# week of a month is compared with the last week of the previous month.
# (This is the version that matches the spot check diesel_vol 2017-04 = 3.244880.)
for fuel in FUELS:
    weekly[f"{fuel}_wchg"] = weekly[fuel].pct_change() * 100

# ---- 3. Monthly mean / min / max / vol ----------------------------------------
# A full list of months from the first to the last weekly record. A month with no
# weekly record will show up here as an empty row, so we can fill it in step 4.
all_months = pd.period_range(weekly["month"].min(), weekly["month"].max(), freq="M")
groups = weekly.groupby("month")

monthly = pd.DataFrame(index=all_months)
monthly.index.name = "month"
for fuel in FUELS:
    monthly[f"{fuel}_mean"] = groups[fuel].mean()
    monthly[f"{fuel}_min"] = groups[fuel].min()
    monthly[f"{fuel}_max"] = groups[fuel].max()
    monthly[f"{fuel}_vol"] = groups[f"{fuel}_wchg"].std()   # sample std (ddof=1)

# ---- 4. Fill months with no weekly record -------------------------------------
empty_months = list(monthly.index[monthly[f"{FUELS[0]}_mean"].isna()])
print(f"Months with no weekly record: {[str(m) for m in empty_months]}")
for m in empty_months:
    # The last announced weekly price before this month (the price people paid).
    last_week = weekly[weekly["month"] < m].iloc[-1]
    print(f"  {m}: filled with the last announced price of {last_week['date']:%d %b %Y}")
    for fuel in FUELS:
        price = last_week[fuel]
        monthly.loc[m, [f"{fuel}_mean", f"{fuel}_min", f"{fuel}_max"]] = price
        monthly.loc[m, f"{fuel}_vol"] = 0.0     # one price only, so no spread

# A month with only one weekly price has no spread: std gives NaN, we set it to 0.
for fuel in FUELS:
    monthly[f"{fuel}_vol"] = monthly[f"{fuel}_vol"].fillna(0.0)

# ---- 5. Month-on-month % change of the monthly mean (BEFORE trimming) ---------
for fuel in FUELS:
    monthly[f"{fuel}_pct"] = monthly[f"{fuel}_mean"].pct_change() * 100

# Column order per fuel: _mean, _min, _max, _pct, _vol
order = [f"{fuel}_{s}" for fuel in FUELS for s in ["mean", "min", "max", "pct", "vol"]]
monthly = monthly[order]

# ---- 6. Keep only the study period ------------------------------------------
study = monthly.loc[pd.Period(START, "M"):pd.Period(END, "M")].reset_index()

# ---- 7. Checks ----------------------------------------------------------------
print("\nChecks for the study period", START, "to", END)
print(f"  Shape: {study.shape[0]} rows x {study.shape[1] - 1} columns + month (expected 113 x 15)")
assert study.shape == (EXPECTED_ROWS, 16), f"Expected 113 x 15 (+ month), got {study.shape}"

n_missing = int(study.isna().sum().sum())
print(f"  Missing values: {n_missing}")
assert n_missing == 0, "There are missing values"

n_dup = study["month"].duplicated().sum()
skipped = sorted(set(pd.period_range(START, END, freq="M")) - set(study["month"]))
print(f"  Duplicate months: {n_dup}, skipped months: {len(skipped)}")
assert n_dup == 0 and len(skipped) == 0
assert str(study["month"].iloc[0]) == START and str(study["month"].iloc[-1]) == END

# Spot checks (from CLAUDE.md)
by_month = study.set_index(study["month"].astype(str))
spot_checks = [("2017-04", "ron95_mean", 2.220, 0.0001),
               ("2017-04", "ron95_pct", 4.225352, 0.0001),
               ("2017-04", "diesel_vol", 3.244880, 0.0001),
               ("2018-09", "ron97_mean", 2.690, 0.0001),
               ("2018-09", "ron97_pct", 1.586, 0.001)]     # "about 1.586"
for month, col, expected, tol in spot_checks:
    got = by_month.loc[month, col]
    print(f"  Spot check {month} {col}: {got:.6f} (expected {expected})")
    assert abs(got - expected) < tol, f"{month} {col} is {got}, expected {expected}"

# ---- 8. Save ------------------------------------------------------------------
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
study.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {study.shape[0]} rows x {study.shape[1]} columns "
      f"(month + 15) to {OUT_FILE.relative_to(PROJECT)}")
