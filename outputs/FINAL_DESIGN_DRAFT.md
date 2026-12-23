# FINAL DESIGN: DRAFT (not approved, not frozen)

> **Status: DRAFT, 7 October 2026.** This is a proposal for discussion with the supervisor.
> Nothing here has been run on the 23 test months. `05_final_test.py` will only be written after
> this design is approved, and then saved as a frozen version.

## 1. Decision rule
The design is chosen **only from the 3-window rolling validation** (`04b_rolling_validation.py`,
windows Oct 2021–Sep 2022, Oct 2022–Sep 2023, Oct 2023–Sep 2024; mean over seeds 0–4).
The 15-month validation from `04_train_validate.py` is reported as supporting evidence,
but it is not used to choose. The test months are never used for any choice.

## 2. Proposed models

| Role | Input set | Features |
|---|---|---|
| **Primary model** | **FAO + PPI** | food_yoy, fao_all, fao_cereals, fao_oils, ppi_crop_animal_12m, ppi_fishing_12m, ppi_food_mfg_12m, ppi_refined_petrol_12m (8) |
| Comparison only | Food only | food_yoy (1) |
| Comparison only | Fuel and USD | food_yoy + ron95_mean, ron97_mean, diesel_mean, usd_mean, ron95_pct, ron97_pct, diesel_pct, usd_pct (9) |
| Comparison only | All four factors | food_yoy + the 8 fuel/USD + the 3 FAO + the 4 PPI 12-month columns (16) |
| Reference | Same as last value | no model |

The comparison models are reported on the test set for context only. They do not replace the
primary model, whatever their test scores turn out to be.

## 3. Horizons and repeats
- **Main horizons:** 1, 3 and 6 months.
- **Exploratory horizons:** 9 and 12 months, pending supervisor approval.
- **Seeds:** 0–4 (5 runs); report mean ± std.
- **Metrics:** MAE, RMSE and MAPE in real % units, always next to "same as last value".

## 4. Unchanged settings (from CLAUDE.md)
LSTM(64) → Dropout(0.2) → Dense(1); Adam lr 0.001; MSE; batch 8; max 100 epochs;
EarlyStopping(patience 10, restore_best_weights); shuffle=False; look-back 12 months; the model
predicts the change from the last known food_yoy (sd = population std over the fitting sequences).

## 5. Evidence for the primary model (rolling validation, average MAE over 3 windows)

| Horizon | FAO + PPI | Food only | Change vs food only | Best set at this horizon | Same as last |
|---|---|---|---|---|---|
| 1 | 0.293 | 0.341 | −14% | PPI food 0.267 | 0.375 |
| 3 | 0.698 | 0.851 | −18% | FAO 0.698 (tied with FAO + PPI) | 0.944 |
| 6 | **0.975** | 1.465 | −33% | FAO + PPI | 1.797 |
| 9 | **1.294** | 1.961 | −34% | FAO + PPI | 2.658 |
| 12 | **1.800** | 2.201 | −18% | FAO + PPI | 3.319 |

- FAO + PPI has the lowest average at 6, 9 and 12 months. At 3 months it is tied (0.698 for both). At 1 month it is
  **not** the best: PPI food 0.267 and FAO + PPI small 0.269 are lower.
- It beats food only in 2 of 3 windows at every horizon, never in all 3.
- On the single 15-month validation (`04`), FAO + PPI was not run. There, PPI 12-month changes
  was best at 6 months (0.241).

**Reason for one primary model across all horizons:** a single design is simpler to explain and
avoids choosing a different "winner" per horizon from small differences.

**Caution:** the primary model was picked from 8 input sets after seeing the rolling results.
So its validation scores are slightly optimistic. The comparison models are reported on the test
set partly for this reason.

## 6. Open points to decide before freezing
These are not decided yet. They must be agreed before `05_final_test.py` is written.

1. **Final training data:** the model is trained on all 90 training months. Which sequences
   are used for early stopping during that final training? For example, the last 15 sequences,
   as in `04`.
2. **Scaling:** MinMax fitted on the 90 training rows, as in CLAUDE.md. Please confirm.
3. **How test forecasts are made:** for each test month, are the inputs the real values known
   at that time (the 12 months before the forecast date, which can include earlier test months)?
   Is the model kept fixed (not retrained) during the 23 test months?
4. **Number of test sequences per horizon:** for example, 23 forecasts at 1 month ahead, fewer at longer
   horizons if the target must fall inside Oct 2024–Aug 2026.
5. **Approval of horizons 9 and 12** by the supervisor.

## 7. Approval

| | Name | Date |
|---|---|---|
| Student | | |
| Supervisor | | |
