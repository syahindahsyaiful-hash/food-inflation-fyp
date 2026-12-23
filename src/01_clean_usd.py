"""
Step 3c - Clean the daily USD/MYR exchange rate into monthly features.

What this script does, in simple words:
  1. exchange-rates.csv holds THREE tables stacked on top of each other (each with its own
     header line and different currencies). USD is in the FIRST table, which is the first
     2385 data rows, so we read only those rows (data/raw is never changed).
  2. Read the dates (format like '3 Jan 2017'), drop the one exact duplicate row, keep USD.
  3. Daily % change: how much each day's rate changed compared with the trading day before.
  4. For each month:
       usd_mean, usd_min, usd_max = average, lowest and highest daily rate
       usd_vol                    = spread (standard deviation) of that month's daily % changes
       usd_pct                    = % change of the monthly average versus the month before,
                                    computed BEFORE cutting to the study period
  5. Keep only Apr 2017 - Aug 2026 (113 months), check, save to data/clean/usd_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "exchange-rates.csv"
OUT_FILE = PROJECT / "data" / "clean" / "usd_monthly.csv"

FIRST_TABLE_ROWS = 2385             # data rows of the first table (the USD table)
START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113

# ---- 1. Read only the first table -----------------------------------------------
daily = pd.read_csv(RAW_FILE, nrows=FIRST_TABLE_ROWS)
print(f"Read the first table of {RAW_FILE.name}: {daily.shape[0]} rows x {daily.shape[1]} columns")
daily = daily.rename(columns={daily.columns[0]: "date"})   # the date column has no name
assert "USD" in daily.columns, "USD column not found in the first table"

# ---- 2. Dates, duplicates, USD only -------------------------------------------
# format='%d %b %Y' means day, short month name, year (e.g. '3 Jan 2017').
# If any date did not fit this format, pandas would raise an error here.
daily["date"] = pd.to_datetime(daily["date"], format="%d %b %Y")

dup_rows = daily[daily.duplicated(keep="first")]
print(f"Exact duplicate rows: {len(dup_rows)} on {list(dup_rows['date'].dt.strftime('%Y-%m-%d'))}")
assert len(dup_rows) == 1 and dup_rows["date"].iloc[0] == pd.Timestamp("2022-06-13"), \
    "Expected exactly 1 duplicate row, on 2022-06-13"
daily = daily.drop_duplicates(keep="first")
assert daily["date"].duplicated().sum() == 0, "A date still appears twice with different values"

daily = daily[["date", "USD"]].sort_values("date").reset_index(drop=True)
assert daily["USD"].isna().sum() == 0, "Some USD rates are missing"
print(f"Daily USD rates: {len(daily)} days, {daily['date'].min():%d %b %Y} to {daily['date'].max():%d %b %Y}")
daily["month"] = daily["date"].dt.to_period("M")

# ---- 3. Daily % change (each day versus the trading day before) ---------------
daily["usd_dchg"] = daily["USD"].pct_change() * 100

# ---- 4. Monthly features ------------------------------------------------------
all_months = pd.period_range(daily["month"].min(), daily["month"].max(), freq="M")
groups = daily.groupby("month")
monthly = pd.DataFrame(index=all_months)
monthly.index.name = "month"
monthly["usd_mean"] = groups["USD"].mean()
monthly["usd_min"] = groups["USD"].min()
monthly["usd_max"] = groups["USD"].max()
monthly["usd_vol"] = groups["usd_dchg"].std()     # sample std (ddof=1)
empty = list(monthly.index[monthly["usd_mean"].isna()])
assert len(empty) == 0, f"Months with no USD rate at all: {empty}"

# Month-on-month % change of the mean, BEFORE trimming (Apr 2017 vs Mar 2017).
monthly["usd_pct"] = monthly["usd_mean"].pct_change() * 100
monthly = monthly[["usd_mean", "usd_min", "usd_max", "usd_pct", "usd_vol"]]

# ---- 5. Keep only the study period ------------------------------------------
study = monthly.loc[pd.Period(START, "M"):pd.Period(END, "M")].reset_index()

# ---- 6. Checks ----------------------------------------------------------------
print("\nChecks for the study period", START, "to", END)
print(f"  Shape: {study.shape[0]} rows x {study.shape[1] - 1} columns + month (expected 113 x 5)")
assert study.shape == (EXPECTED_ROWS, 6), f"Expected 113 x 5 (+ month), got {study.shape}"

n_missing = int(study.isna().sum().sum())
n_dup = study["month"].duplicated().sum()
skipped = sorted(set(pd.period_range(START, END, freq="M")) - set(study["month"]))
print(f"  Missing values: {n_missing}, duplicate months: {n_dup}, skipped months: {len(skipped)}")
assert n_missing == 0 and n_dup == 0 and len(skipped) == 0
assert str(study["month"].iloc[0]) == START and str(study["month"].iloc[-1]) == END

# Spot checks (from CLAUDE.md)
by_month = study.set_index(study["month"].astype(str))
spot_checks = [("2017-04", "usd_mean", 4.405184),
               ("2017-04", "usd_pct", -0.717056),
               ("2017-04", "usd_vol", 0.207359)]
for month, col, expected in spot_checks:
    got = by_month.loc[month, col]
    print(f"  Spot check {month} {col}: {got:.6f} (expected {expected})")
    assert abs(got - expected) < 0.0001, f"{month} {col} is {got}, expected {expected}"

# ---- 7. Save ------------------------------------------------------------------
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
study.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {study.shape[0]} rows x {study.shape[1]} columns "
      f"(month + 5) to {OUT_FILE.relative_to(PROJECT)}")
