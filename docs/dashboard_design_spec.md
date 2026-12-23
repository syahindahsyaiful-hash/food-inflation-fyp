# Dashboard design spec (v1, 9 Oct 2026)

Student: Sya. Tool: Streamlit + Plotly. The dashboard only READS saved files. It never trains a model and never touches the test lock (`outputs/final_test.lock`).

A visual sample of this design exists (placeholder numbers). It is a reference for look and layout; Streamlit may approximate it.

## Purpose
Show Malaysian Food and Beverages CPI inflation (yearly change, `food_yoy`) and its LSTM forecast for 1, 3, 6, 9 and 12 months ahead, in a way a non-technical person can understand. Early awareness only, not financial advice.

## Honesty rules (must keep)
- On the model-performance view, always show the LSTM next to the "same as last value" guess.
- Do NOT write that the LSTM is better. In the final test the simple guess was as good or better at every horizon.
- Neutral wording: "Lower values mean smaller errors. The simple guess is shown next to the model so you can judge for yourself."
- Fuel and USD/MYR were "also tested" and did not help: show them faintly, labelled "also tested".
- ARIMA is NOT part of this project. Do not show it.
- PriceCatcher is for information only, not a model input.
- Show a clear disclaimer on every page (sidebar).

## Languages
English and Malay (EN | BM button in the header). All text lives in one file, `src/i18n.py`, as two dictionaries with the same keys. Keep a short glossary in `docs/glossary.md` (MAE, RMSE, MAPE, FAO, PPI, CPI, YoY in simple words in both languages). Item names in English for the 44 PriceCatcher items, with Malay names for the 6 key items.

## Theme
Dark by default, with a Dark / Light switch in the header. Same colour = same meaning on every page.

| Meaning | Dark mode | Light mode |
|---|---|---|
| Background | #0E1620 | #F4F7F5 |
| Card | #16212D | #FFFFFF |
| Border | #26364A | #DCE5E0 |
| Text | #E8EEF4 | #1E2A32 |
| Muted text | #A3B3C2 | #5B6770 |
| Accent (green) | #3DBE8D | #1F6B4F |
| Actual values | #E8EEF4 | #1E2A32 |
| LSTM forecast (orange) | #F5A04A | #C26A12 |
| Same as last value (grey, dashed) | #8FA0AF | #7D8A94 |
| FAO (blue) | #62A8F5 | #2F6DB5 |
| PPI (purple) | #B093E6 | #7A5AA6 |
| Fuel and USD (faint) | #7A8896 | #9AA6AE |

Font: Plus Jakarta Sans (fallback: system sans-serif). Touch targets at least 44 px. Do not use red/green alone to mean up/down.

## Layout
Left sidebar menu + main area.

Sidebar: Overview, Food inflation trend, FAO and PPI factors, Food item prices, Model performance, About and disclaimer. Disclaimer box at the bottom.

Header: title "Food Inflation Forecast Dashboard", subtitle "Forecasting Malaysian Food Price Inflation Using Long Short-Term Memory (LSTM)", "Data as of" and forecast horizon text, Dark/Light button, EN|BM button.

### Page: Overview
1. Five number cards: Latest forecast (chosen horizon), Forecast direction (Up / Stable / Down), FAO Food Price Index (latest), PPI food manufacturing (latest), Model error on test months (MAE).
2. Left chart: food inflation, past (actual) + forecast (orange) + "same as last value" (grey dashed). Buttons for 1, 3, 6, 9, 12 months ahead. A shaded zone marks where the forecast starts.
3. Right chart: FAO and PPI 12-month changes over time (blue, purple), fuel and USD faint dotted ("also tested").
4. Bottom row: (a) selected food prices as small cards with tiny line graphs; (b) model performance table (LSTM vs same as last value: MAE, RMSE, MAPE) with the neutral note; (c) "Early awareness summary" in plain words.
5. Footer: data sources (OpenDOSM CPI, PPI, fuel prices, PriceCatcher; FAO Food Price Index; USD/MYR exchange rates) and model information (LSTM, window 12 months, training Apr 2017 to Sep 2024, test Oct 2024 to Aug 2026, design fixed before testing).

### Page: Food item prices (PriceCatcher)
Graphs only, no forecast and no comparison numbers. The user can see whether prices went up or down.
- Item drop-down (all 44 items, grouped in 7 groups). Default items as cards: Rice, Chicken, Eggs, Cooking oil, Fish, Vegetables.
- Time range: Last 24 months (default) or All (since Jan 2022).
- One big line graph for the chosen item + six small line graphs (clicking one selects it).
- Monthly median price (RM per unit), after removing unusual values (0.3x to 3x of the median).

### Other pages
Food inflation trend (bigger version of the main chart), FAO and PPI factors (bigger version of the right chart), Model performance (full results tables for all horizons and input sets, with the honest note), About and disclaimer (data, method in simple words, limitations).

## Data files the dashboard may read
- `data/clean/merged_all_monthly.csv` (113 months)
- `outputs/final_test_results.csv`, `outputs/final_test_predictions.csv`, `outputs/final_test_per_seed.csv`
- PriceCatcher monthly medians file (name to be confirmed)
- Future forecasts file (to be created by a separate script, see below)

## Needed before the dashboard can show future forecasts
A separate script (for example `src/06_forecast_future.py`) that retrains the primary model on all 113 months and forecasts beyond Aug 2026. It writes a file in `outputs/`. It must not modify any test result and must say clearly in its log and in the report that it is a separate step.

## Limits to state in the About page
Small data (about 90 training months); calm test period; 9 and 12 month results rest on very few points and varied between random seeds; forecasts are estimates, not guarantees.
