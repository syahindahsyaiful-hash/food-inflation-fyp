"""
Check a cleaned file against the Colab cleaning (reference/merged_all_monthly.csv).

This is a DATA check only: does my cleaning give the same numbers as the Colab cleaning?
It is NOT model selection. It prints only the biggest absolute difference per column
(and the month where it happens, if that difference is bigger than 0.01).
No data values are printed, and no model is fitted or evaluated.

Usage:  python src/compare_with_colab.py cpi_monthly.csv
"""
import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
REFERENCE = PROJECT / "reference" / "merged_all_monthly.csv"
SHOW_MONTH_ABOVE = 0.01

clean_file = PROJECT / "data" / "clean" / sys.argv[1]
mine = pd.read_csv(clean_file, dtype={"month": str}).set_index("month")
colab = pd.read_csv(REFERENCE, dtype={"date": str}).set_index("date")

# Both tables must cover exactly the same months.
assert list(mine.index) == list(colab.index), "The two files do not have the same months"

# Compare only the columns that both tables have.
shared = [c for c in mine.columns if c in colab.columns]
not_in_colab = [c for c in mine.columns if c not in colab.columns]
assert len(shared) > 0, "No matching column names"
if not_in_colab:
    print(f"Columns not in the Colab file (not compared): {not_in_colab}")

print(f"Comparing {clean_file.name} with {REFERENCE.name}: {len(mine)} months, {len(shared)} columns")
print(f"  {'column':22s} max |difference|")
for col in shared:
    diff = (mine[col] - colab[col]).abs()
    # Missing in one file but not the other counts as a difference too.
    n_missing_mismatch = (mine[col].isna() != colab[col].isna()).sum()
    line = f"  {col:22s} {diff.max():.6f}"
    if diff.max() > SHOW_MONTH_ABOVE:
        line += f"   <-- bigger than {SHOW_MONTH_ABOVE}, at month {diff.idxmax()}"
    if n_missing_mismatch:
        line += f"   <-- missing in one file only: {n_missing_mismatch} months"
    print(line)
