"""
Step 3d - Clean the FAO Food Price Index (world food prices).

What this script does, in simple words:
  1. Read the sheet Indices_Monthly (data/raw is never changed). The sheet starts with a few
     title lines, so we look for the row whose first cell is 'Date' and use it as the header.
  2. Keep the 6 indices and give them short names: fao_all, fao_meat, fao_dairy,
     fao_cereals, fao_oils, fao_sugar.
  3. 12-month % change (_12m): this month compared with the same month one year earlier.
     It is computed on the FULL history from 1990 and only THEN cut to the study period.
     So Apr 2017 can use Apr 2016, and no study month is lost.
  4. Keep only Apr 2017 - Aug 2026 (113 months), check, save to data/clean/fao_monthly.csv.
"""
from pathlib import Path

import pandas as pd

# ---- Settings ---------------------------------------------------------------
PROJECT = Path(__file__).resolve().parents[1]
RAW_FILE = PROJECT / "data" / "raw" / "ffpi-data-2026-09.xlsx"
SHEET = "Indices_Monthly"
OUT_FILE = PROJECT / "data" / "clean" / "fao_monthly.csv"

START, END = "2017-04", "2026-08"   # study period (first and last month)
EXPECTED_ROWS = 113
NEW_NAMES = {"Food Price Index": "fao_all", "Meat": "fao_meat", "Dairy": "fao_dairy",
             "Cereals": "fao_cereals", "Oils": "fao_oils", "Sugar": "fao_sugar"}

# ---- 1. Find the header row that starts with 'Date' ------------------------------
sheet = pd.read_excel(RAW_FILE, sheet_name=SHEET, header=None)
header_rows = sheet.index[sheet[0].astype(str).str.strip() == "Date"]
assert len(header_rows) == 1, f"Expected exactly one 'Date' header row, found {len(header_rows)}"
h = header_rows[0]
print(f"Read sheet {SHEET}: header row 'Date' found at Excel row {h + 1}")

fao = sheet.iloc[h + 1:].copy()
fao.columns = sheet.iloc[h]
fao = fao.dropna(subset=["Date"])            # drop empty lines (e.g. the blank one under the header)

# ---- 2. Keep the 6 indices with short names -------------------------------------
missing_cols = [c for c in NEW_NAMES if c not in fao.columns]
assert not missing_cols, f"Columns not found: {missing_cols}"
fao = fao[["Date"] + list(NEW_NAMES)].rename(columns=NEW_NAMES)
fao["month"] = pd.to_datetime(fao["Date"]).dt.to_period("M")
fao = fao.drop(columns="Date").set_index("month").sort_index().astype(float)
print(f"Monthly FAO data: {len(fao)} months, {fao.index.min()} to {fao.index.max()}")

# The 12-month change compares a row with the row 12 places earlier, so the full
# history must have no gaps and no duplicates for that to mean "one year earlier".
full_range = pd.period_range(fao.index.min(), fao.index.max(), freq="M")
assert fao.index.duplicated().sum() == 0, "Some months appear twice"
assert len(fao) == len(full_range), "The full history has skipped months"

# ---- 3. 12-month % change on the FULL history ---------------------------------
for col in NEW_NAMES.values():
    fao[f"{col}_12m"] = fao[col].pct_change(periods=12) * 100

# ---- 4. Keep only the study period ------------------------------------------
study = fao.loc[pd.Period(START, "M"):pd.Period(END, "M")].reset_index()

# ---- 5. Checks ----------------------------------------------------------------
print("\nChecks for the study period", START, "to", END)
print(f"  Shape: {study.shape[0]} rows x {study.shape[1] - 1} columns + month (expected 113 x 12)")
assert study.shape == (EXPECTED_ROWS, 13), f"Expected 113 x 12 (+ month), got {study.shape}"

n_missing = int(study.isna().sum().sum())
n_dup = study["month"].duplicated().sum()
skipped = sorted(set(pd.period_range(START, END, freq="M")) - set(study["month"]))
print(f"  Missing values: {n_missing}, duplicate months: {n_dup}, skipped months: {len(skipped)}")
assert n_missing == 0 and n_dup == 0 and len(skipped) == 0
assert str(study["month"].iloc[0]) == START and str(study["month"].iloc[-1]) == END

# Spot check (from CLAUDE.md)
got = study.set_index(study["month"].astype(str)).loc["2026-08", "fao_all"]
print(f"  Spot check 2026-08 fao_all: {got:.6f} (expected 133.288734)")
assert abs(got - 133.288734) < 0.0001, f"2026-08 fao_all is {got}, expected 133.288734"

# ---- 6. Save ------------------------------------------------------------------
OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
study.to_csv(OUT_FILE, index=False)
print(f"\nAll checks passed. Saved {study.shape[0]} rows x {study.shape[1]} columns "
      f"(month + 12) to {OUT_FILE.relative_to(PROJECT)}")
