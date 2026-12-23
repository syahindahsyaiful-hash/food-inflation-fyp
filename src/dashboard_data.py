"""
The dashboard's ONLY data loader. It READS saved files and never writes anything.

Rules (CLAUDE.md, Dashboard section):
  - Only the files listed in FILES below are read, and only with read functions.
  - No model is trained here, no result is changed, and outputs/final_test.lock is never opened.
  - Results are cached by Streamlit, so each file is read once per session.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT = Path(__file__).resolve().parents[1]

# Every file the dashboard may read (and nothing else)
FILES = {
    "monthly": PROJECT / "data" / "clean" / "merged_all_monthly.csv",
    "test_results": PROJECT / "outputs" / "final_test_results.csv",
    "test_predictions": PROJECT / "outputs" / "final_test_predictions.csv",
    "test_per_seed": PROJECT / "outputs" / "final_test_per_seed.csv",
    "future": PROJECT / "outputs" / "future_forecasts.csv",
    "prices": PROJECT / "data" / "clean" / "pricecatcher_monthly_medians.csv",
    "price_items": PROJECT / "reference" / "pricecatcher_items.csv",
    "price_files": PROJECT / "data" / "clean" / "pricecatcher_file_records.csv",
    "fuel_weekly": PROJECT / "data" / "clean" / "fuel_weekly_dashboard.csv",
}
LOCK_FILE = PROJECT / "outputs" / "final_test.lock"
assert LOCK_FILE not in FILES.values(), "The dashboard must never read the test lock"


@st.cache_data(show_spinner=False)
def load_all():
    """Read every dashboard file once and return them as a dictionary of tables."""
    tables = {}
    for name, path in FILES.items():
        if not path.exists():
            raise FileNotFoundError(f"Dashboard file missing: {path.relative_to(PROJECT)}")
        tables[name] = pd.read_csv(path, dtype={"month": str})
    return tables


def data_as_of(tables):
    """Last month of the model data (food inflation and factors), e.g. '2026-08'."""
    return tables["monthly"]["month"].iloc[-1]


def factor_changes(tables):
    """
    12-month % changes for the factors chart, one row per month.
    FAO and PPI 12-month changes come straight from the merged table. Fuel (RON95) and USD/MYR have
    no 12-month column, so their 12-month change is worked out here from the saved monthly means
    (for display only; nothing is saved and no model uses it). The first 12 months are empty.
    """
    m = tables["monthly"]
    return pd.DataFrame({
        "month": m["month"],
        "fao": m["fao_all_12m"],
        "ppi": m["ppi_food_mfg_12m"],
        "ron95": m["ron95_mean"].pct_change(12) * 100,
        "usd": m["usd_mean"].pct_change(12) * 100,
    })


def latest_full_price_month(tables):
    """The latest PriceCatcher month that is not partial, e.g. '2026-08'."""
    prices = tables["prices"]
    return prices.loc[~prices["partial"], "month"].max()


def partial_price_month(tables):
    """The partial PriceCatcher month and the last day it covers, e.g. ('2026-09', '2026-09-24')."""
    records = tables["price_files"]
    last = records.iloc[-1]
    return last["month"], last["last_date"]
