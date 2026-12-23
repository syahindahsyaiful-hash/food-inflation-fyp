"""
Step D3 - Future forecast for the dashboard (a SEPARATE step AFTER the final test).

The final test (05_final_test.py) is finished and locked. This script does NOT change it.
It retrains the frozen primary model (FAO and PPI) on ALL 113 months (Apr 2017 - Aug 2026) and
forecasts food_yoy 1, 3, 6, 9 and 12 months after Aug 2026, for the dashboard only.

What this script does, in simple words:
  1. Take fingerprints (SHA-256) of the final-test result files, the lock file and the frozen design.
  2. Load all 113 months. Settings exactly as in outputs/FINAL_DESIGN.md: MinMax scaler (now fitted on
     the 113 rows), look-back 12 months, change target with sd from the fitting sequences, the last 15
     sequences for early stopping, LSTM(64) -> Dropout(0.2) -> Dense(1), seeds 0-4.
  3. Forecast from the last 12 known months (Sep 2025 - Aug 2026), so the target month is
     Aug 2026 + horizon. Report mean and spread (std) over the 5 seeds.
  4. Next to each forecast: "same as last value" (= food_yoy of Aug 2026), the expected change, and the
     direction rule from CLAUDE.md: "Stable" if the change is smaller than the primary model's test MAE
     at that horizon (outputs/final_test_results.csv), otherwise "Up" or "Down".
  5. Save outputs/future_forecasts.csv, outputs/future_forecasts_per_seed.csv and a log. Then check the
     fingerprints again: the test files and lock must be unchanged.
"""
import hashlib
import os
from datetime import datetime

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")    # hide TensorFlow info messages

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler

from common import HORIZONS, LOOKBACK, MERGED_FILE, N_VAL, OUTPUTS, TARGET, make_sequences

LOG_FILE = OUTPUTS / "future_forecast_log.txt"
OUT_FILE = OUTPUTS / "future_forecasts.csv"
PER_SEED_FILE = OUTPUTS / "future_forecasts_per_seed.csv"
PROTECTED = ["final_test.lock", "final_test_results.csv", "final_test_predictions.csv",
             "final_test_per_seed.csv", "final_test_log.txt", "FINAL_DESIGN.md"]

# ---- Frozen design (outputs/FINAL_DESIGN.md) - same settings ------------------------
N_ALL = 113
PRIMARY = "+ FAO and PPI"
COLUMNS = [TARGET, "fao_all", "fao_cereals", "fao_oils", "ppi_crop_animal_12m", "ppi_fishing_12m",
           "ppi_food_mfg_12m", "ppi_refined_petrol_12m"]
SEEDS = [0, 1, 2, 3, 4]
UNITS, DROPOUT, LEARNING_RATE = 64, 0.2, 0.001
BATCH, MAX_EPOCHS, PATIENCE = 8, 100, 10


def fingerprints():
    """SHA-256 of every protected file (the final test results, the lock and the frozen design)."""
    return {name: hashlib.sha256((OUTPUTS / name).read_bytes()).hexdigest() for name in PROTECTED}


log_handle = open(LOG_FILE, "w", encoding="utf-8")


def log(text=""):
    print(text, flush=True)
    log_handle.write(text + "\n")
    log_handle.flush()


log(f"FUTURE FORECAST started {datetime.now():%Y-%m-%d %H:%M:%S}")
log("This is a SEPARATE step AFTER the final test. It does not change, re-run or replace any test result.")
log("It retrains the frozen primary model on all 113 months (allowed by the Dashboard rules in CLAUDE.md,")
log("because the final test is already finished and locked) and forecasts beyond Aug 2026 for the dashboard.")

# ---- 1. Fingerprints before ----------------------------------------------------------
assert (OUTPUTS / "final_test.lock").exists(), "The final test must be finished (lock file) before this step"
before = fingerprints()
log("\nFingerprints BEFORE:")
for name, h in before.items():
    log(f"  {name:28s} {h}")

# ---- 2. Load all 113 months and train --------------------------------------------------
data = pd.read_csv(MERGED_FILE, dtype={"month": str})
assert len(data) == N_ALL and data["month"].iloc[0] == "2017-04" and data["month"].iloc[-1] == "2026-08"
assert data[COLUMNS].isna().sum().sum() == 0
months = pd.PeriodIndex(data["month"], freq="M")
last_month, last_value = months[-1], float(data[TARGET].iloc[-1])
log(f"\nData: {len(data)} months, {months[0]} to {last_month}. Last known food_yoy ({last_month}) = {last_value}")
log(f"Model: {PRIMARY} {COLUMNS}")
log(f"Settings: LSTM({UNITS}) -> Dropout({DROPOUT}) -> Dense(1), Adam lr {LEARNING_RATE}, MSE, batch {BATCH}, "
    f"max {MAX_EPOCHS} epochs, patience {PATIENCE}, look-back {LOOKBACK}, last {N_VAL} sequences for early "
    f"stopping, seeds {SEEDS}")

values = data[COLUMNS].to_numpy()
scaler = MinMaxScaler().fit(values)                  # fitted on all 113 rows
scaled = scaler.transform(values)
food_min, food_max = scaler.data_min_[0], scaler.data_max_[0]


def to_real(v):
    return v * (food_max - food_min) + food_min


# Test MAE of the primary model per horizon (read only), for the direction rule
test = pd.read_csv(OUTPUTS / "final_test_results.csv")
test_mae = test[test["inputs"] == PRIMARY].set_index("horizon_months")["MAE_mean"]

# The forecast input: the last 12 known months (all features, scaled)
X_now = scaled[-LOOKBACK:][np.newaxis, :, :]
last_now = X_now[0, -1, 0]

per_seed_rows, rows = [], []
for h in HORIZONS:
    X, y, _, target = make_sequences(scaled, h)      # all sequences with a target inside the 113 months
    X_fit, y_fit, X_val, y_val = X[:-N_VAL], y[:-N_VAL], X[-N_VAL:], y[-N_VAL:]
    last_fit, last_val = X_fit[:, -1, 0], X_val[:, -1, 0]
    sd = np.std(y_fit - last_fit)                    # population std, fitting sequences only
    a_fit, a_val = (y_fit - last_fit) / sd, (y_val - last_val) / sd

    forecasts = []
    for seed in SEEDS:
        tf.keras.utils.set_random_seed(seed)
        model = tf.keras.Sequential([tf.keras.Input(shape=(LOOKBACK, len(COLUMNS))),
                                     tf.keras.layers.LSTM(UNITS), tf.keras.layers.Dropout(DROPOUT),
                                     tf.keras.layers.Dense(1)])
        model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE), loss="mse")
        stop = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE, restore_best_weights=True)
        history = model.fit(X_fit, a_fit, validation_data=(X_val, a_val), epochs=MAX_EPOCHS,
                            batch_size=BATCH, shuffle=False, callbacks=[stop], verbose=0)
        f = float(to_real(last_now + model.predict(X_now, verbose=0).ravel()[0] * sd))
        forecasts.append(f)
        per_seed_rows.append({"horizon_months": h, "target_month": str(last_month + h), "seed": seed,
                              "forecast": f, "epochs_run": len(history.history["loss"]),
                              "n_fit_sequences": len(X_fit)})
        tf.keras.backend.clear_session()

    mean, spread = float(np.mean(forecasts)), float(np.std(forecasts))
    change = mean - last_value
    direction = "Stable" if abs(change) < test_mae[h] else ("Up" if change > 0 else "Down")
    rows.append({"horizon_months": h, "last_known_month": str(last_month), "target_month": str(last_month + h),
                 "forecast_mean": mean, "forecast_std": spread, "forecast_min": min(forecasts),
                 "forecast_max": max(forecasts), "same_as_last_value": last_value, "expected_change": change,
                 "primary_test_MAE": float(test_mae[h]), "direction": direction, "model": PRIMARY})
    log(f"  h{h:<2d} -> {last_month + h}: forecast {mean:.2f} +- {spread:.2f} "
        f"(same as last value {last_value:.2f}, change {change:+.2f}, test MAE {test_mae[h]:.3f} -> {direction})")

# ---- 5. Save, then fingerprints after -----------------------------------------------------
pd.DataFrame(rows).to_csv(OUT_FILE, index=False)
pd.DataFrame(per_seed_rows).to_csv(PER_SEED_FILE, index=False)
after = fingerprints()
log("\nFingerprints AFTER:")
for name, h in after.items():
    log(f"  {name:28s} {h}  {'unchanged' if h == before[name] else 'CHANGED'}")
assert after == before, "A protected test file changed!"
log("All protected files unchanged.")
log(f"Saved outputs/{OUT_FILE.name} and outputs/{PER_SEED_FILE.name}")
log(f"FUTURE FORECAST finished {datetime.now():%Y-%m-%d %H:%M:%S}")
log_handle.close()
