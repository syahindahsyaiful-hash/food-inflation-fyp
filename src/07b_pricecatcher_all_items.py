"""
Step D2b - PriceCatcher: monthly median AND number of prices for ALL food items (dashboard only).

Why: the first pass (07_pricecatcher_monthly.py) kept only our 45 items. 16 of them have gaps,
so we need the coverage of every food item to find replacements, without a third download.

What this script does, in simple words, ONE month at a time:
  1. Download that month's file into a folder OUTSIDE OneDrive.
  2. Record the file (name, rows, SHA-256, first and last date) and compare its fingerprint
     with the first pass, to see whether the published file has changed since then.
  3. Keep ALL food items of the 7 food groups (non-food categories such as stationery,
     medicine or nappies are left out).
  4. For each item: remove unusual prices (keep 0.3x - 3x of the median), then take the median.
     Save the number of prices, the number removed and the median. The column shown_median is
     empty when there are fewer than 10 prices (such a month is shown as missing).
  5. Save to data/clean/pricecatcher_all_food_items_monthly.csv (only items with at least one
     price in that month), then delete the raw file.
  Sep 2026 is marked as partial. Months already in the output file are skipped (safe restart).

Usage:  python src/07b_pricecatcher_all_items.py
"""
import hashlib
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

PROJECT = Path(__file__).resolve().parents[1]
LOOKUP_FILE = PROJECT / "data" / "raw" / "pricecatcher_lookup_item_2026-10-09.parquet"
FIRST_PASS_RECORDS = PROJECT / "data" / "clean" / "pricecatcher_file_records.csv"
OUT_FILE = PROJECT / "data" / "clean" / "pricecatcher_all_food_items_monthly.csv"
RECORDS_FILE = PROJECT / "data" / "clean" / "pricecatcher_all_items_file_records.csv"
RAW_DIR = Path.home() / "pricecatcher_raw"          # outside OneDrive
URL = "https://storage.data.gov.my/pricecatcher/pricecatcher_{month}.parquet"

FIRST_MONTH, LAST_MONTH = "2022-01", "2026-09"
PARTIAL_MONTHS = {"2026-09"}
LOW, HIGH = 0.3, 3.0          # keep prices between 0.3x and 3x the median
MIN_PRICES = 10               # fewer prices than this -> shown as missing

FOOD_GROUPS = ["BARANGAN SEGAR", "BARANGAN KERING", "BARANGAN BERBUNGKUS", "MINUMAN",
               "SUSU DAN BARANGAN BAYI", "MAKANAN SIAP MASAK", "BARANGAN KEDAI SERBANEKA"]
NON_FOOD_CATEGORIES = ["ALAT TULIS DAN BAHAN BACAAN", "BERUS GIGI", "MAJALAH", "MOUTH WASH",
                       "PENGHALAU NYAMUK", "PEWANGI RUMAH", "SABUN BADAN", "SYAMPU", "TISU",
                       "TUALA WANITA", "UBAT GIGI", "UBAT-UBATAN", "LAMPIN PAKAI BUANG"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def append_csv(path, new):
    if path.exists():
        new = pd.concat([pd.read_csv(path, dtype={"month": str}), new], ignore_index=True)
    new.to_csv(path, index=False)


lookup = pd.read_parquet(LOOKUP_FILE).dropna(subset=["item"])
food = lookup[lookup["item_group"].isin(FOOD_GROUPS) & ~lookup["item_category"].isin(NON_FOOD_CATEGORIES)]
food_codes = set(food["item_code"])
print(f"Food items in the official list: {len(food_codes)} (7 food groups, non-food categories left out)")

first_pass = pd.read_csv(FIRST_PASS_RECORDS, dtype={"month": str}).set_index("month")["sha256"]
RAW_DIR.mkdir(exist_ok=True)
done = set(pd.read_csv(OUT_FILE, dtype={"month": str})["month"]) if OUT_FILE.exists() else set()

for month in [str(m) for m in pd.period_range(FIRST_MONTH, LAST_MONTH, freq="M")]:
    if month in done:
        print(f"{month}: already processed, skipped")
        continue
    raw_file = RAW_DIR / f"pricecatcher_{month}.parquet"
    with requests.get(URL.format(month=month), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(raw_file, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)

    data = pd.read_parquet(raw_file, columns=["date", "item_code", "price"])
    data["date"] = pd.to_datetime(data["date"])
    assert (data["date"].dt.strftime("%Y-%m") == month).all(), f"{month}: dates outside the month"
    fingerprint = sha256(raw_file)
    same = fingerprint == first_pass.get(month)
    record = {"month": month, "file_name": raw_file.name, "rows": len(data), "sha256": fingerprint,
              "same_file_as_first_pass": same, "size_bytes": raw_file.stat().st_size,
              "first_date": f"{data['date'].min():%Y-%m-%d}", "last_date": f"{data['date'].max():%Y-%m-%d}",
              "downloaded_at": f"{datetime.now():%Y-%m-%d %H:%M:%S}"}

    # All food items: first median -> keep 0.3x-3x -> median of what is left
    ours = data[data["item_code"].isin(food_codes)].dropna(subset=["price"])
    first_median = ours.groupby("item_code")["price"].transform("median")
    keep = (ours["price"] >= LOW * first_median) & (ours["price"] <= HIGH * first_median)
    summary = pd.DataFrame({
        "n_prices": ours.groupby("item_code").size(),
        "n_removed": (~keep).groupby(ours["item_code"]).sum(),
        "median_price": ours[keep].groupby("item_code")["price"].median().round(4),
    }).reset_index()
    summary.insert(0, "month", month)
    summary["shown_median"] = summary["median_price"].where(summary["n_prices"] >= MIN_PRICES)
    summary["partial"] = month in PARTIAL_MONTHS

    append_csv(OUT_FILE, summary)
    append_csv(RECORDS_FILE, pd.DataFrame([record]))
    raw_file.unlink()
    assert not raw_file.exists()
    print(f"{month}: {len(data):,} rows, food items with prices {len(summary)}, "
          f"outliers removed {int(summary['n_removed'].sum()):,}, same file as first pass: {same}"
          f"{'  [PARTIAL]' if month in PARTIAL_MONTHS else ''}", flush=True)
