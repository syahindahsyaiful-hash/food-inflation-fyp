"""
Step 8 - THE FINAL TEST (the "final exam"). Follows outputs/FINAL_DESIGN.md (FROZEN) exactly.

This is the ONLY script that may load all 113 months, including the 23 test months
(Oct 2024 - Aug 2026). It may run ONCE: it creates a lock file before it opens the test months,
and refuses to start if that lock file already exists.

What this script does, in simple words:
  0. Safety checks: the design file must say FROZEN, and the lock file must not exist yet.
     Then it creates the lock file and starts a log (outputs/final_test_log.txt).
  1. Load all 113 months. Check that the first 90 are exactly the training data used before.
  2. "Same as last value" on the 23 test months for every horizon. At 1 month ahead it must
     reproduce MAE 0.170 and RMSE 0.249 (tolerance 0.03) and MAPE 9.4% (round(MAPE, 1) == 9.4)
     - otherwise it stops.
  3. For every horizon and input set, with seeds 0-4:
       - train exactly as in 04_train_validate.py (training sequences only: target before
         Oct 2024; the last 15 for early stopping, the earlier ones for fitting)
       - then forecast each of the 23 test months ONCE with the fixed model. The inputs are the
         12 real months ending at (test month - horizon), which may include earlier test months
         that would already be known at that time.
  4. MAE, RMSE, MAPE in real % units, mean +- std over the 5 seeds, next to same-as-last.
  5. Save results, per-seed results and every prediction to outputs/. Nothing is tuned afterwards.
"""
import hashlib
import os
import sys
import time
from datetime import datetime

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")    # hide TensorFlow info messages

import numpy as np
import pandas as pd

from common import (HORIZONS, LOOKBACK, MERGED_FILE, N_TRAIN, N_VAL, OUTPUTS, TARGET,
                    load_training_data, make_sequences)

# ---- Frozen design (outputs/FINAL_DESIGN.md) - do not change -------------------------
DESIGN_FILE = OUTPUTS / "FINAL_DESIGN.md"
LOCK_FILE = OUTPUTS / "final_test.lock"
LOG_FILE = OUTPUTS / "final_test_log.txt"

N_ALL = 113                         # Apr 2017 - Aug 2026
N_TEST = N_ALL - N_TRAIN            # 23 test months
FIRST_TEST_MONTH, LAST_MONTH = "2024-10", "2026-08"
SEEDS = [0, 1, 2, 3, 4]
UNITS, DROPOUT, LEARNING_RATE = 64, 0.2, 0.001
BATCH, MAX_EPOCHS, PATIENCE = 8, 100, 10

PRIMARY = "+ FAO and PPI"
FAO = ["fao_all", "fao_cereals", "fao_oils"]
PPI_12M = ["ppi_crop_animal_12m", "ppi_fishing_12m", "ppi_food_mfg_12m", "ppi_refined_petrol_12m"]
FUEL_USD = ["ron95_mean", "ron97_mean", "diesel_mean", "usd_mean",
            "ron95_pct", "ron97_pct", "diesel_pct", "usd_pct"]
# Each set = food_yoy (always first) + that group only.
INPUT_SETS = {
    PRIMARY: ("primary", FAO + PPI_12M),
    "Food inflation only": ("comparison", []),
    "+ FAO": ("comparison", FAO),
    "+ PPI (12-month changes)": ("comparison", PPI_12M),
    "+ fuel and USD": ("also tested", FUEL_USD),
}
SAME_AS_LAST = "Same as last value"
# Reference check for same-as-last at 1 month ahead (CLAUDE.md / FINAL_DESIGN.md section 6)
REF_H1 = {"MAE": 0.170, "RMSE": 0.249, "MAPE": 9.4}
REF_TOL = 0.03                      # for MAE and RMSE; MAPE is checked as round(MAPE, 1) == 9.4


# =============================================================================
# 0. Safety checks, lock file and log
# =============================================================================
design_text = DESIGN_FILE.read_text(encoding="utf-8")
if "FROZEN" not in design_text.splitlines()[0]:
    sys.exit("REFUSED: outputs/FINAL_DESIGN.md is not marked FROZEN. Nothing was run.")

try:
    # "x" mode = create the file, but fail if it already exists (this cannot happen twice).
    with open(LOCK_FILE, "x", encoding="utf-8") as lock:
        lock.write(f"Final test started {datetime.now():%Y-%m-%d %H:%M:%S}\n")
except FileExistsError:
    sys.exit("REFUSED: the final test has already been run (outputs/final_test.lock exists).\n"
             "The test months may only be used once. Nothing was run. See outputs/final_test_log.txt.")

log_handle = open(LOG_FILE, "w", encoding="utf-8")


def log(text=""):
    """Print a line AND write it to the log file."""
    print(text, flush=True)
    log_handle.write(text + "\n")
    log_handle.flush()


log(f"FINAL TEST started {datetime.now():%Y-%m-%d %H:%M:%S}")
log(f"Design file: outputs/FINAL_DESIGN.md, SHA-256 {hashlib.sha256(design_text.encode('utf-8')).hexdigest()}")
log(f"Data file:   data/clean/{MERGED_FILE.name}, SHA-256 {hashlib.sha256(MERGED_FILE.read_bytes()).hexdigest()}")
log(f"Settings: LSTM({UNITS}) -> Dropout({DROPOUT}) -> Dense(1), Adam lr {LEARNING_RATE}, MSE, batch {BATCH}, "
    f"max {MAX_EPOCHS} epochs, patience {PATIENCE}, look-back {LOOKBACK}, seeds {SEEDS}, horizons {HORIZONS}")
for name, (role, extra) in INPUT_SETS.items():
    log(f"  {role:12s} {name:26s} {[TARGET] + extra}")

# =============================================================================
# 1. Load all 113 months (only this script may do this)
# =============================================================================
data = pd.read_csv(MERGED_FILE, dtype={"month": str})
assert len(data) == N_ALL, f"Expected {N_ALL} months, got {len(data)}"
assert data["month"].iloc[0] == "2017-04" and data["month"].iloc[-1] == LAST_MONTH
assert data["month"].iloc[N_TRAIN] == FIRST_TEST_MONTH, "Test months should start in 2024-10"
assert data.isna().sum().sum() == 0, "Missing values in the merged table"
# The first 90 months must be exactly the training data used in 03, 04 and 04b.
pd.testing.assert_frame_equal(data.iloc[:N_TRAIN].reset_index(drop=True), load_training_data())
months = data["month"].to_numpy()
food = data[TARGET].to_numpy()
log(f"\nLoaded {len(data)} months: training {months[0]} to {months[N_TRAIN - 1]} ({N_TRAIN}), "
    f"test {months[N_TRAIN]} to {months[-1]} ({N_TEST})")


def metrics(actual, forecast):
    """MAE, RMSE and MAPE (%) in real % units."""
    err = np.asarray(actual) - np.asarray(forecast)
    return {"MAE": float(np.mean(np.abs(err))),
            "RMSE": float(np.sqrt(np.mean(err ** 2))),
            "MAPE": float(np.mean(np.abs(err) / np.abs(actual)) * 100)}


# =============================================================================
# 2. Same as last value on the 23 test months
# =============================================================================
log("\nSame as last value on the test months")
summary_rows, prediction_rows = [], []
for h in HORIZONS:
    test_t = np.arange(N_TRAIN, N_ALL)          # the 23 test months
    last_known = test_t - h                     # forecast = food_yoy of month t - h
    m = metrics(food[test_t], food[last_known])
    log(f"  h{h:<2d}: MAE {m['MAE']:.3f}  RMSE {m['RMSE']:.3f}  MAPE {m['MAPE']:.1f}%  ({len(test_t)} forecasts)")
    summary_rows.append({"horizon_months": h, "inputs": SAME_AS_LAST, "role": "reference",
                         **{f"{k}_mean": v for k, v in m.items()},
                         **{f"{k}_std": 0.0 for k in m}})
    for t, e in zip(test_t, last_known):
        prediction_rows.append({"horizon_months": h, "inputs": SAME_AS_LAST, "seed": "-",
                                "target_month": months[t], "actual": food[t], "forecast": food[e]})
    if h == 1:
        for k, ref in REF_H1.items():
            if k == "MAPE":
                # The reference 9.4% is rounded to 1 decimal, so compare the rounded value.
                ok = round(m[k], 1) == ref
                rule = "round(MAPE, 1) == 9.4"
            else:
                ok = abs(m[k] - ref) <= REF_TOL
                rule = f"tolerance {REF_TOL}"
            log(f"    check h1 {k}: {m[k]:.3f} vs reference {ref} ({rule}) -> {'pass' if ok else 'FAIL'}")
            if not ok:
                log("STOPPED: same-as-last does not match the reference. No model was trained or tested.")
                sys.exit(1)

# =============================================================================
# 3. Train once per horizon / input set / seed, then forecast the test months
# =============================================================================
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler


def build_model(n_features):
    """LSTM(64) -> Dropout(0.2) -> Dense(1), Adam lr 0.001, MSE (same as 04 and 04b)."""
    model = tf.keras.Sequential([
        tf.keras.Input(shape=(LOOKBACK, n_features)),
        tf.keras.layers.LSTM(UNITS),
        tf.keras.layers.Dropout(DROPOUT),
        tf.keras.layers.Dense(1),
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE), loss="mse")
    return model


n_runs = len(HORIZONS) * len(INPUT_SETS) * len(SEEDS)
log(f"\n{len(HORIZONS)} horizons x {len(INPUT_SETS)} input sets x {len(SEEDS)} seeds = {n_runs} runs")
per_seed_rows, run, start_time = [], 0, time.time()

for h in HORIZONS:
    for set_name, (role, extra) in INPUT_SETS.items():
        columns = [TARGET] + extra

        # MinMax scaler fitted on the 90 training rows only, then applied to all 113 rows
        values = data[columns].to_numpy()
        scaler = MinMaxScaler().fit(values[:N_TRAIN])
        scaled = scaler.transform(values)
        food_min, food_max = scaler.data_min_[0], scaler.data_max_[0]

        def to_real(v):
            """Scaled food_yoy back to real % units."""
            return v * (food_max - food_min) + food_min

        X, y, last_input, target = make_sequences(scaled, h)
        train = target < N_TRAIN                        # training sequences (as in 04)
        test = target >= N_TRAIN                        # the 23 test months
        assert test.sum() == N_TEST, f"h{h}: expected {N_TEST} test forecasts, got {test.sum()}"

        # Training sequences in time order: last 15 = early stopping, earlier = fitting
        X_tr, y_tr = X[train], y[train]
        X_fit, y_fit, X_val, y_val = X_tr[:-N_VAL], y_tr[:-N_VAL], X_tr[-N_VAL:], y_tr[-N_VAL:]
        X_test, y_test = X[test], y[test]

        # Change target; sd from the fitting sequences only (ddof=0)
        last_fit, last_val, last_test = X_fit[:, -1, 0], X_val[:, -1, 0], X_test[:, -1, 0]
        sd = np.std(y_fit - last_fit)
        a_fit, a_val = (y_fit - last_fit) / sd, (y_val - last_val) / sd

        seed_metrics = []
        for seed in SEEDS:
            run += 1
            tf.keras.utils.set_random_seed(seed)
            model = build_model(len(columns))
            stop = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE,
                                                    restore_best_weights=True)
            history = model.fit(X_fit, a_fit, validation_data=(X_val, a_val), epochs=MAX_EPOCHS,
                                batch_size=BATCH, shuffle=False, callbacks=[stop], verbose=0)
            # The model is now fixed. Forecast the 23 test months once.
            forecast = to_real(last_test + model.predict(X_test, verbose=0).ravel() * sd)
            actual = to_real(y_test)
            m = metrics(actual, forecast)
            seed_metrics.append(m)
            per_seed_rows.append({"horizon_months": h, "inputs": set_name, "role": role, "seed": seed,
                                  **m, "epochs_run": len(history.history["loss"])})
            for t, a, f in zip(target[test], actual, forecast):
                prediction_rows.append({"horizon_months": h, "inputs": set_name, "seed": seed,
                                        "target_month": months[t], "actual": a, "forecast": f})
            tf.keras.backend.clear_session()

        s = pd.DataFrame(seed_metrics)
        summary_rows.append({"horizon_months": h, "inputs": set_name, "role": role,
                             **{f"{k}_mean": s[k].mean() for k in s},
                             **{f"{k}_std": float(np.std(s[k])) for k in s}})
        minutes = (time.time() - start_time) / 60
        log(f"[run {run:3d}/{n_runs}, {minutes:5.1f} min] h{h:<2d} {set_name:26s} "
            f"MAE {s['MAE'].mean():.3f} +- {np.std(s['MAE']):.3f}")

# =============================================================================
# 4 + 5. Results table and saving
# =============================================================================
summary = pd.DataFrame(summary_rows).sort_values(["horizon_months"], kind="stable")
summary.to_csv(OUTPUTS / "final_test_results.csv", index=False)
pd.DataFrame(per_seed_rows).to_csv(OUTPUTS / "final_test_per_seed.csv", index=False)
pd.DataFrame(prediction_rows).to_csv(OUTPUTS / "final_test_predictions.csv", index=False)

log("\nFINAL TEST RESULTS (23 test months, Oct 2024 - Aug 2026, real % units, mean +- std over 5 seeds)")
for h in HORIZONS:
    log(f"\n  {h} month(s) ahead")
    for _, r in summary[summary["horizon_months"] == h].iterrows():
        log(f"    {r['role']:12s} {r['inputs']:26s} MAE {r['MAE_mean']:.3f} +- {r['MAE_std']:.3f}  "
            f"RMSE {r['RMSE_mean']:.3f} +- {r['RMSE_std']:.3f}  MAPE {r['MAPE_mean']:.1f}% +- {r['MAPE_std']:.1f}")

log(f"\nSaved outputs/final_test_results.csv, final_test_per_seed.csv, final_test_predictions.csv")
log(f"FINAL TEST finished {datetime.now():%Y-%m-%d %H:%M:%S}. These results are final: nothing may be tuned now.")
with open(LOCK_FILE, "a", encoding="utf-8") as lock:
    lock.write(f"Final test finished {datetime.now():%Y-%m-%d %H:%M:%S}\n")
log_handle.close()
