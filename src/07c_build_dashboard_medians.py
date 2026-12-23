"""
Step D2c - Build the dashboard's PriceCatcher medians file (no download).

What this script does, in simple words:
  1. Read the approved item list (reference/pricecatcher_items.csv: 33 items in 5 groups) and check
     every item code and unit against the official PriceCatcher item list.
  2. Read the all-food-items table made by 07b_pricecatcher_all_items.py.
  3. For every approved item and every month Jan 2022 - Sep 2026, take the number of prices, the
     number of unusual prices removed (0.3x - 3x rule) and the median. A month with no prices gets
     0 prices. shown_median is empty when there are fewer than 10 prices: the dashboard shows
     such a month as missing.
  4. Save data/clean/pricecatcher_monthly_medians.csv (33 items x 57 months = 1881 rows).
     This replaces the first-pass file of 07_pricecatcher_monthly.py; all of its numbers are
     also in the all-items table (checked identical).
"""
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
ITEMS_FILE = PROJECT / "reference" / "pricecatcher_items.csv"
LOOKUP_FILE = PROJECT / "data" / "raw" / "pricecatcher_lookup_item_2026-10-09.parquet"
ALL_ITEMS_FILE = PROJECT / "data" / "clean" / "pricecatcher_all_food_items_monthly.csv"
OUT_FILE = PROJECT / "data" / "clean" / "pricecatcher_monthly_medians.csv"

FIRST_MONTH, LAST_MONTH = "2022-01", "2026-09"
PARTIAL_MONTHS = {"2026-09"}
MIN_PRICES = 10
EXPECTED_ITEMS, EXPECTED_GROUPS = 33, 5
DEFAULT_CARDS = {"Rice", "Chicken", "Eggs", "Cooking oil", "Fish", "Vegetables"}

# ---- 1. Approved items, checked against the official list ------------------------
items = pd.read_csv(ITEMS_FILE)
lookup = pd.read_parquet(LOOKUP_FILE).set_index("item_code")
assert len(items) == EXPECTED_ITEMS and items["item_code"].is_unique, "Expected 33 unique items"
assert items["group_en"].nunique() == EXPECTED_GROUPS, "Expected 5 groups"
assert (items["status"] == "approved").all()
assert set(items["card"].dropna()) == DEFAULT_CARDS and items["card"].notna().sum() == 6
assert items.loc[items["card"].notna(), "name_bm"].notna().all(), "Each card needs a Malay name"
for _, r in items.iterrows():
    assert r["item_code"] in lookup.index, f"{r['item_code']} not in the official list"
    assert lookup.loc[r["item_code"], "unit"] == r["unit"], f"{r['item_code']}: unit differs from official list"
print(f"Approved items: {len(items)} in {items['group_en'].nunique()} groups "
      f"({items.groupby('group_en', sort=False).size().to_dict()})")

# ---- 2 + 3. One row per item and month ----------------------------------------------
all_items = pd.read_csv(ALL_ITEMS_FILE, dtype={"month": str})
months = [str(m) for m in pd.period_range(FIRST_MONTH, LAST_MONTH, freq="M")]
assert sorted(all_items["month"].unique()) == months, "The all-items table should have all 57 months"

grid = pd.MultiIndex.from_product([months, items["item_code"]], names=["month", "item_code"]).to_frame(index=False)
out = grid.merge(all_items[["month", "item_code", "n_prices", "n_removed", "median_price"]],
                 on=["month", "item_code"], how="left")
out[["n_prices", "n_removed"]] = out[["n_prices", "n_removed"]].fillna(0).astype(int)
out["shown_median"] = out["median_price"].where(out["n_prices"] >= MIN_PRICES)
out["partial"] = out["month"].isin(PARTIAL_MONTHS)

# ---- 4. Checks and save ---------------------------------------------------------------
assert len(out) == EXPECTED_ITEMS * len(months)
assert out.duplicated(["month", "item_code"]).sum() == 0
out.to_csv(OUT_FILE, index=False)
hidden = ((out["n_prices"] > 0) & (out["n_prices"] < MIN_PRICES)).sum()
print(f"Saved {OUT_FILE.relative_to(PROJECT)}: {len(out)} rows ({EXPECTED_ITEMS} items x {len(months)} months)")
print(f"Item-months with prices: {(out['n_prices'] > 0).sum()}, without prices: {(out['n_prices'] == 0).sum()}, "
      f"hidden by the {MIN_PRICES}-price rule: {hidden}, shown: {out['shown_median'].notna().sum()}")
