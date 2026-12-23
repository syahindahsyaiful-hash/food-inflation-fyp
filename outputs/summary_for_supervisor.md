# Forecasting Malaysian Food Price Inflation Using Long Short-Term Memory (LSTM)

*Status summary, 9 October 2026. Final test done. Dashboard finished.*

## The final design (fixed before the test)
- **Goal:** forecast food inflation in Malaysia (Food & Beverages CPI, change versus a year earlier) **1, 3, 6, 9 and 12
  months ahead**.
- **Main model:** an LSTM that reads the last 12 months of **food inflation, world food prices (FAO) and producer
  prices (PPI)**. For comparison we also tested food inflation only, + FAO, + PPI, and "also tested" + fuel and USD/MYR.
- **Training:** Apr 2017 - Sep 2024. **Final test:** the 23 months Oct 2024 - Aug 2026, kept locked until the design was
  frozen, then **run once**. Every result is the average of 5 training runs.
- Every model is compared with the simplest guess: **"food inflation stays the same as now."**

## Final test result
**The simple guess was as good as or better than the LSTM at every horizon.** At 9 months it was practically a
tie. Average error in percentage points (lower is better):

| Months ahead | 1 | 3 | 6 | 9 | 12 |
|---|---|---|---|---|---|
| Main model (FAO and PPI) | 0.215 | 0.478 | 0.866 | 1.189 | 0.772 |
| Best of all LSTM versions | 0.178 | 0.441 | 0.734 | 0.663 | 0.664 |
| Simple guess "same as now" | **0.170** | **0.378** | **0.548** | 0.665 | **0.648** |

The main model looked best at 6, 9 and 12 months in the practice tests, which covered the **2021-22 food price
surge** (up to 7.2%). The
test months were **calm** (1.1% to 2.7%), so "no change" was very hard to beat. Nothing was changed after the test.

## Future forecast (a separate step after the test)
The main model was trained again on all months up to Aug 2026 (food inflation then: **1.9%**). It expects about
**2.0% to 2.2%** over the next year. Each change is smaller than the model's usual test error, so the dashboard
shows **"No clear change"** for every horizon.

## Fuel price data changed meaning during the study
The fuel prices used in the "+ fuel and USD" version switch from one price for everyone to the general-market
price. data.gov.my says:

> "On 10 June 2024, diesel subsidies were removed in Peninsular Malaysia, leading to a discontinuous jump from
> RM2.15 to RM3.35 per litre."

> "On 30 Sep 2025, the price of RON95 petrol was increased to RM2.60 for the general market, lowered to RM1.99
> (up to a maximum of 300 litres per month) for eligibles individuals under the BUDI 95 subsidy, and maintained at
> RM2.05 for commercial vehicles eligible under the Subsidised Petrol Control System (SPCS)."

So the "+ fuel and USD" results must be read with care. **The main model does not use fuel prices.**

## The dashboard
A small website on the computer (`streamlit run src/dashboard_app.py`), in **English and Malay**, dark and light. Its
pages are: Overview, food inflation trend, FAO and PPI factors, food item prices (PriceCatcher), model performance,
and About and disclaimer.

It **only reads saved results**: it never trains a model and never touches the locked test. It always shows the simple
guess next to the model and never claims the model is better.

## Decisions you should know about
1. **Forecasts 9 and 12 months ahead** are part of the final test, after your approval on 9 Oct 2026.
2. **Food item prices (PriceCatcher): 33 items in 5 groups**, not the planned 44 in 7.
   - Cooked food had no prices after May 2022, and convenience-store goods none after Oct 2022.
   - Some items stopped in mid-2025, so they were replaced or dropped.
   - A month with fewer than 10 prices is shown as missing.
   - These prices are for information only and are never a model input.
3. **"No clear change" instead of "Stable"**: shown when the expected change is smaller than the model's usual
   error on the test months.
4. **The Malay short form "IHPR" for PPI** is still to be confirmed with DOSM.

**Main limitations:** little data (about 90 training months); a calm test period; few examples for 9 and 12 months,
whose results varied between runs; and the fuel series change.
