# Forecasting Malaysian Food Price Inflation Using LSTM

This dashboard shows Malaysia's food and beverages inflation (yearly change of the CPI, April 2017 to
August 2026) and an LSTM forecast for 1, 3, 6, 9 and 12 months ahead. It also shows the two main input
factors, world food prices (FAO Food Price Index) and Malaysian producer prices (PPI). The Model
performance page compares the LSTM with a naïve baseline (same as last value) on the 23 test months
(October 2024 to August 2026). The dashboard is available in English and Bahasa Melayu, with dark and
light themes. It only reads saved result files; it does not train any model. It is for early awareness
only and is not financial advice.

## How to run

Requires Python 3.13.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements-dashboard.txt
streamlit run src/dashboard_app.py
```

Then open http://localhost:8501 in your browser.

The full research environment (data cleaning, training and testing) is listed in `requirements.txt`.
