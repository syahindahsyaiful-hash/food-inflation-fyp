# Food Inflation Forecast Dashboard: how it works

## What the dashboard is

A small website that runs on your own computer. It shows:

- Malaysian food inflation (Food and Beverages CPI, yearly change) since April 2017;
- the LSTM forecast for 1, 3, 6, 9 and 12 months after August 2026, always next to the simple guess
  "same as last value";
- world food prices (FAO) and producer prices (PPI), and the "also tested" fuel and USD/MYR series;
- monthly food item prices from PriceCatcher (for information only);
- how accurate the model was on the 23 test months, and the limitations.

Everything is in English and Malay (EN | BM button) and in a dark and a light theme (Dark | Light button).
It is for early awareness only and is not financial advice.

## How to start it

1. Open a terminal in the project folder.
2. Use the project environment (`C:\Users\GO2 SOLUTIONS\venvs\food-inflation-fyp`).
3. Run:

   ```
   streamlit run src/dashboard_app.py
   ```

4. Open http://localhost:8501 in your browser. To stop it, press Ctrl+C in the terminal.

Optional: settings in the web address choose how the page opens, for example
`http://localhost:8501/?theme=light&lang=BM&page=prices&horizon=6&item=224&range=all`.

## What the dashboard never does

- It **never trains a model**. It only reads saved files.
- It **never changes a result**, and it **never opens or touches the test lock** (`outputs/final_test.lock`).
  The file list in `src/dashboard_data.py` is the only place files are read, and that list cannot contain the
  lock file (the code checks this).

## Files it reads (and nothing else)

| File | What it holds | Made by |
|---|---|---|
| `data/clean/merged_all_monthly.csv` | 113 months of food inflation and the factors | `src/02_merge.py` |
| `outputs/final_test_results.csv` | Test errors (MAE, RMSE, MAPE) for every horizon and input set | `src/05_final_test.py` |
| `outputs/final_test_predictions.csv` | Every test forecast, month by month | `src/05_final_test.py` |
| `outputs/final_test_per_seed.csv` | Test errors for each of the 5 training runs | `src/05_final_test.py` |
| `outputs/future_forecasts.csv` | Forecasts after Aug 2026 and the direction rule | `src/06_forecast_future.py` |
| `data/clean/pricecatcher_monthly_medians.csv` | Monthly median prices of the 33 items | `src/07c_build_dashboard_medians.py` |
| `reference/pricecatcher_items.csv` | The 33 approved items, groups, names and units | made by hand (approved list) |
| `data/clean/pricecatcher_file_records.csv` | One record per downloaded PriceCatcher month (rows, fingerprint, dates) | `src/07_pricecatcher_monthly.py` |
| `data/clean/fuel_weekly_dashboard.csv` | Weekly RON95 prices for the fuel chart | `src/07d_fuel_weekly_for_dashboard.py` |

## Scripts that must have been run before (in this order)

1. `src/01_clean_cpi.py`, `src/01_clean_fuel.py`, `src/01_clean_usd.py`, `src/01_clean_fao.py`, `src/01_clean_ppi.py`
2. `src/02_merge.py`
3. `src/03_baseline.py`, `src/04_train_validate.py`, `src/04b_rolling_validation.py` (validation; not read by the
   dashboard, but part of the study)
4. `src/05_final_test.py` (**already run once, on 9 Oct 2026, and locked; never run it again**)
5. `src/06_forecast_future.py` (future forecast; a separate step after the final test)
6. `src/07_pricecatcher_monthly.py` (first PriceCatcher pass; makes the file records)
7. `src/07b_pricecatcher_all_items.py` (second pass: all food items; downloads 57 months, about 20 minutes)
8. `src/07c_build_dashboard_medians.py` (dashboard prices file, no download)
9. `src/07d_fuel_weekly_for_dashboard.py` (weekly fuel prices, no download)

All of these have already been run; the files above exist. Steps 6 and 7 download data outside OneDrive
(`C:\Users\GO2 SOLUTIONS\pricecatcher_raw`) and delete each raw file after use.

## The dashboard's own code

| File | What it does |
|---|---|
| `src/dashboard_app.py` | Starts the page: header, menu, disclaimer, buttons, and chooses which page to show |
| `src/dashboard_data.py` | The only data loader (read only) |
| `src/dashboard_theme.py` | Colours, font and styles (from the design spec) |
| `src/dashboard_charts.py` | All charts |
| `src/dashboard_overview.py` | Overview page |
| `src/dashboard_pages.py` | Food inflation trend and FAO and PPI factors pages |
| `src/dashboard_prices.py` | Food item prices page |
| `src/dashboard_info.py` | Model performance and About pages |
| `src/i18n.py` | All text in English and Malay (same keys; checks itself when loaded) |
| `.streamlit/config.toml` | Streamlit settings (dark by default) |

More background: `docs/dashboard_design_spec.md` (the design), `docs/data_notes.md` (fuel series change),
`docs/glossary.md` (terms in simple words).
