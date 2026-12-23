# FINAL DESIGN (FROZEN)

> **Status: FROZEN on 9 October 2026, approved by the student.** No setting below may change, and
> nothing may be chosen or tuned because of test results. `05_final_test.py` follows this file
> exactly and records this file's fingerprint (SHA-256) in its log. At the time of freezing,
> nothing had been run on the 23 test months.

## 1. What is tested
Forecasts of `food_yoy` (Food & Beverages CPI inflation, year-on-year %) on the **23 test months,
Oct 2024 – Aug 2026**. The models are trained only on the **first 90 months (Apr 2017 – Sep 2024)**.

## 2. Input sets (each = food_yoy + that group only, not cumulative)

| # | Role | Input set | Exact columns (in this order) | Features |
|---|---|---|---|---|
| 4 | **Primary model** | **+ FAO and PPI** | `food_yoy`, `fao_all`, `fao_cereals`, `fao_oils`, `ppi_crop_animal_12m`, `ppi_fishing_12m`, `ppi_food_mfg_12m`, `ppi_refined_petrol_12m` | 8 |
| 1 | Comparison | Food inflation only | `food_yoy` | 1 |
| 2 | Comparison | + FAO | `food_yoy`, `fao_all`, `fao_cereals`, `fao_oils` | 4 |
| 3 | Comparison | + PPI (12-month changes) | `food_yoy`, `ppi_crop_animal_12m`, `ppi_fishing_12m`, `ppi_food_mfg_12m`, `ppi_refined_petrol_12m` | 5 |
| 5 | Also tested | + fuel and USD | `food_yoy`, `ron95_mean`, `ron97_mean`, `diesel_mean`, `usd_mean`, `ron95_pct`, `ron97_pct`, `diesel_pct`, `usd_pct` | 9 |
| – | Reference | Same as last value | no model: forecast = `food_yoy` of the last known month | – |

- `food_yoy` is always the first feature.
- **The primary model (set 4) was chosen from the rolling validation**, before any test month was used.
  It stays the headline model whatever the test results are.
- Sets 1–3 are reported for comparison, and set 5 in a separate "also tested" section.
- "+ all four factors" from the draft is **not** included.

## 3. Horizons
1, 3, 6, 9 and 12 months ahead. Horizons 9 and 12 were approved by the supervisor (9 October 2026).

## 4. Model and training settings (unchanged from CLAUDE.md, validated in 04 and 04b)
- LSTM(64) → Dropout(0.2) → Dense(1); Adam, learning rate 0.001; loss MSE.
- Batch size 8; maximum 100 epochs; EarlyStopping(patience 10, restore_best_weights=True); shuffle=False.
- Look-back window 12 months.
- Change target: answer = (y − last) / sd, where last = scaled `food_yoy` of the last input month and
  sd = population std (numpy, ddof=0) of (y − last) over the fitting sequences.
  Prediction = last + model output × sd.
- MinMax scaling fitted on the 90 training rows only.
- Seeds 0, 1, 2, 3, 4 (`tf.keras.utils.set_random_seed(seed)`); report mean ± std over the 5 seeds.

## 5. Test protocol (confirmed)
1. **Final training:** for each horizon and input set, use the training sequences exactly as in
   `04_train_validate.py`. That is all sequences with a target month before Oct 2024. The last 15 are used for
   early stopping and the earlier ones for fitting. The scaler and sd are fitted as in section 4.
2. **Test forecasts:** one forecast for each of the 23 test months t (Oct 2024 – Aug 2026). The inputs
   are the 12 real months ending at t − horizon, which may include earlier test months that would
   already be known at that time. So there are **23 forecasts per horizon**.
3. **The model is fixed:** it is trained once and is not retrained or changed during the test months.
4. **Run once:** the test is run once, with all sets and horizons together. Nothing is tuned afterwards.

## 6. Metrics and reporting
- MAE, RMSE and MAPE in real % units, per input set and horizon, mean ± std over 5 seeds.
- Always next to the "same as last value" reference on the same 23 test months.
- Check: same-as-last at 1 month ahead must reproduce MAE 0.170, RMSE 0.249, MAPE 9.4% (± 0.03),
  inside `05_final_test.py` only.
  For MAPE, the check is round(MAPE, 1) == 9.4. This is only a clearer way to compare with a reference
  rounded to 1 decimal, not a design change (clarified 9 October 2026, before the test was run).
- Test results are reported, not used to choose. No input set, horizon or setting is selected or
  changed because of them.

## 7. Validation evidence (rolling validation, average MAE over 3 windows, seeds 0–4)

| Input set | h1 | h3 | h6 | h9 | h12 |
|---|---|---|---|---|---|
| 4 + FAO and PPI (primary) | 0.293 | 0.698 | **0.975** | **1.294** | **1.800** |
| 1 Food inflation only | 0.341 | 0.851 | 1.465 | 1.961 | 2.201 |
| 2 + FAO | 0.281 | **0.698** | 1.123 | 1.420 | 2.648 |
| 3 + PPI (12-month) | **0.273** | 0.848 | 1.253 | 1.411 | 1.898 |
| 5 + fuel and USD | 0.331 | 0.853 | 1.508 | 1.937 | 1.885 |
| Same as last value | 0.375 | 0.944 | 1.797 | 2.658 | 3.319 |

Bold = lowest among these five sets.
- At 3 months, set 2 and set 4 are tied at 0.698 (set 2 is very slightly lower before rounding).
- At 1 month, set 4 is not the lowest.
- Set 4 was chosen as the one primary model for all horizons, because it has the lowest average at 6, 9 and 12 months
  and beats food-only in 2 of 3 windows at every horizon.

Source: `outputs/rolling_validation_results.csv` (made by `04b_rolling_validation.py`).

## 8. Approval

| | Name | Date |
|---|---|---|
| Student | (approved) | 9 October 2026 |
| Supervisor | (horizons 9 and 12 approved) | 9 October 2026 |
