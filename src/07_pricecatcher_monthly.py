"""
Step D2 - PriceCatcher monthly medians (for the DASHBOARD ONLY, never a model input).

What this script does, in simple words, ONE month at a time:
  1. Download that month's PriceCatcher file (data.gov.my) into a folder OUTSIDE OneDrive.
  2. Record the file: name, number of rows, fingerprint (SHA-256), size, first and last date.
  3. Keep only our approved items (reference/pricecatcher_items.csv).
  4. For each item: take all its prices in that month, find the median, and remove unusual
     prices (keep only prices between 0.3x and 3x that median). Then take the median again
     of the prices that are left. That is the item's monthly median price.
  5. Add the results to data/clean/pricecatcher_monthly_medians.csv and the file record to
     data/clean/pricecatcher_file_records.csv.
  6. Delete the downloaded raw file, then go to the next month.
  Sep 2026 is marked as partial (the month was not finished when the data was downloaded).
  A month that is already in the medians file is skipped, so the script can be restarted safely.

Usage:
    python src/07_pricecatcher_monthly.py --months 2022-01          one or more months
    python src/07_pricecatcher_monthly.py --all                     all months Jan 2022 - Sep 2026
"""
import argparse
import hashlib
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

PROJECT = Path(__file__).resolve().parents[1]
ITEMS_FILE = PROJECT / "reference" / "pricecatcher_items.csv"
LOOKUP_FILE = PROJECT / "data" / "raw" / "pricecatcher_lookup_item_2026-10-09.parquet"
MEDIANS_FILE = PROJECT / "data" / "clean" / "pricecatcher_monthly_medians.csv"
RECORDS_FILE = PROJECT / "data" / "clean" / "pricecatcher_file_records.csv"
RAW_DIR = Path.home() / "pricecatcher_raw"          # outside OneDrive
URL = "https://storage.data.gov.my/pricecatcher/pricecatcher_{month}.parquet"

FIRST_MONTH, LAST_MONTH = "2022-01", "2026-09"
PARTIAL_MONTHS = {"2026-09"}
LOW, HIGH = 0.3, 3.0                                # keep prices between 0.3x and 3x the median


def sha256(path):
    """Fingerprint of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def append_csv(path, new_rows):
    """Add rows to a CSV file (create it if it does not exist yet)."""
    new = pd.DataFrame(new_rows)
    if path.exists():
        new = pd.concat([pd.read_csv(path, dtype={"month": str}), new], ignore_index=True)
    new.to_csv(path, index=False)


def process_month(month, items):
    """Download, summarise and delete one month. Returns the rows added to the medians file."""
    raw_file = RAW_DIR / f"pricecatcher_{month}.parquet"

    # 1. Download (streamed, so a large file does not need to fit in memory at once)
    with requests.get(URL.format(month=month), stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(raw_file, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                f.write(chunk)

    # 2. Read and record the file
    data = pd.read_parquet(raw_file)
    expected = {"date", "premise_code", "item_code", "price"}
    assert expected <= set(data.columns), f"{month}: unexpected columns {list(data.columns)}"
    data["date"] = pd.to_datetime(data["date"])
    assert (data["date"].dt.strftime("%Y-%m") == month).all(), f"{month}: dates outside the month"
    record = {"month": month, "file_name": raw_file.name, "rows": len(data),
              "sha256": sha256(raw_file), "size_bytes": raw_file.stat().st_size,
              "first_date": f"{data['date'].min():%Y-%m-%d}", "last_date": f"{data['date'].max():%Y-%m-%d}",
              "downloaded_at": f"{datetime.now():%Y-%m-%d %H:%M:%S}"}

    # 3 + 4. Our items only; remove unusual prices; monthly median
    rows = []
    ours = data[data["item_code"].isin(items["item_code"])]
    for code in items["item_code"]:
        prices = ours.loc[ours["item_code"] == code, "price"].dropna()
        row = {"month": month, "item_code": int(code), "n_prices": len(prices), "n_removed": 0,
               "median_price": None, "partial": month in PARTIAL_MONTHS}
        if len(prices):
            first_median = prices.median()
            kept = prices[(prices >= LOW * first_median) & (prices <= HIGH * first_median)]
            row.update(n_removed=len(prices) - len(kept), median_price=round(float(kept.median()), 4))
        rows.append(row)

    # 5. Save, then 6. delete the raw file
    append_csv(MEDIANS_FILE, rows)
    append_csv(RECORDS_FILE, [record])
    raw_file.unlink()
    assert not raw_file.exists(), f"{raw_file} was not deleted"
    return record, rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--months", nargs="*", default=[])
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    months = ([str(m) for m in pd.period_range(FIRST_MONTH, LAST_MONTH, freq="M")]
              if args.all else args.months)
    assert months, "Give --months YYYY-MM ... or --all"

    # The approved item list, checked against the official list
    items = pd.read_csv(ITEMS_FILE)
    lookup = pd.read_parquet(LOOKUP_FILE).set_index("item_code")
    missing = [c for c in items["item_code"] if c not in lookup.index]
    assert not missing, f"Item codes not in the official list: {missing}"
    assert items["item_code"].is_unique
    print(f"Items: {len(items)} ({(items['status'] == 'approved').sum()} approved + "
          f"{(items['status'] == 'rice candidate').sum()} rice candidates)")

    RAW_DIR.mkdir(exist_ok=True)
    done = set()
    if MEDIANS_FILE.exists():
        done = set(pd.read_csv(MEDIANS_FILE, dtype={"month": str})["month"])

    for month in months:
        if month in done:
            print(f"{month}: already processed, skipped")
            continue
        record, rows = process_month(month, items)
        found = sum(r["n_prices"] > 0 for r in rows)
        removed = sum(r["n_removed"] for r in rows)
        kept = sum(r["n_prices"] for r in rows) - removed
        print(f"{month}: {record['rows']:,} rows in file ({record['first_date']} to {record['last_date']}), "
              f"items found {found}/{len(items)}, our prices {kept + removed:,}, outliers removed {removed:,}"
              f"{'  [PARTIAL]' if month in PARTIAL_MONTHS else ''}", flush=True)


if __name__ == "__main__":
    main()
