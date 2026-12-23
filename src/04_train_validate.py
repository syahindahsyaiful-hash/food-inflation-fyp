"""
Step 6 - Train the LSTM and measure it on the 15 validation sequences.

What this script does, in simple words:
  For every horizon (1, 3, 6, 9, 12 months ahead) and every input set:
    1. Scale all columns to 0..1 (MinMax), with min/max taken from the 90 training months only.
    2. Cut the months into sequences of 12 input months; the target is food_yoy
       `horizon` months after the last input month.
    3. In time order, the LAST 15 sequences are validation, the earlier ones are for fitting.
    4. The model does not predict food_yoy itself but the CHANGE from the last known value:
         answer = (y - last) / sd
       last = scaled food_yoy of the last input month, sd = spread (population std) of
       (y - last) over the fitting sequences. Prediction = last + model_output * sd.
    5. Train LSTM(64) -> Dropout(0.2) -> Dense(1) with 5 random seeds (0-4). Early stopping
       watches the loss on the 15 validation sequences.
    6. MAE on the validation sequences in real % units; report mean and std over the 5 seeds.
  The same-as-last-value MAE is shown next to it as the reference.

Only the 90 training months are used (through common.load_training_data()).
Horizons 9 and 12 are pending supervisor approval and have no Colab reference.
"""
import os
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")    # hide TensorFlow info messages

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.preprocessing import MinMaxScaler

from common import (HORIZONS, N_VAL, OUTPUTS, PROJECT, TARGET, load_training_data, mae,
                    make_sequences)

# ---- Settings (from CLAUDE.md; do not change without asking) -----------------
SEEDS = [0, 1, 2, 3, 4]
UNITS, DROPOUT, LEARNING_RATE = 64, 0.2, 0.001
BATCH, MAX_EPOCHS, PATIENCE = 8, 100, 10

# Each input set = food_yoy (always first) + that group only. NOT cumulative.
INPUT_SETS = {
    "Food inflation only": [],
    "+ fuel and USD": ["ron95_mean", "ron97_mean", "diesel_mean", "usd_mean",
                       "ron95_pct", "ron97_pct", "diesel_pct", "usd_pct"],
    "+ FAO (all, cereals, oils)": ["fao_all", "fao_cereals", "fao_oils"],
    "+ PPI 12-month changes": ["ppi_crop_animal_12m", "ppi_fishing_12m",
                               "ppi_food_mfg_12m", "ppi_refined_petrol_12m"],
    "+ PPI food (crop, food mfg)": ["ppi_crop_animal", "ppi_food_mfg"],
}
REFERENCE_FILE = PROJECT / "reference" / "validation_results_horizons.csv"


def build_model(n_features):
    """LSTM(64) -> Dropout(0.2) -> Dense(1), Adam lr 0.001, MSE."""
    model = tf.keras.Sequential([
        tf.keras.Input(shape=(12, n_features)),
        tf.keras.layers.LSTM(UNITS),
        tf.keras.layers.Dropout(DROPOUT),
        tf.keras.layers.Dense(1),
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE), loss="mse")
    return model


data = load_training_data()
print(f"Training data: {len(data)} months, {data['month'].iloc[0]} to {data['month'].iloc[-1]}")
print(f"{len(HORIZONS)} horizons x {len(INPUT_SETS)} input sets x {len(SEEDS)} seeds = "
      f"{len(HORIZONS) * len(INPUT_SETS) * len(SEEDS)} training runs\n", flush=True)

per_seed_rows, summary_rows = [], []
start_time, run = time.time(), 0
for h in HORIZONS:
    for set_name, extra in INPUT_SETS.items():
        columns = [TARGET] + extra             # food_yoy is always feature 0

        # 1. MinMax scaling fitted on the 90 training months only
        scaler = MinMaxScaler()
        scaled = scaler.fit_transform(data[columns].to_numpy())
        food_min, food_max = scaler.data_min_[0], scaler.data_max_[0]

        def to_real(v):
            """Scaled food_yoy back to real % units."""
            return v * (food_max - food_min) + food_min

        # 2. Sequences
        X, y, _, _ = make_sequences(scaled, h)

        # 3. Fitting sequences and the last 15 validation sequences (time order, no shuffling)
        X_fit, y_fit, X_val, y_val = X[:-N_VAL], y[:-N_VAL], X[-N_VAL:], y[-N_VAL:]

        # 4. Change target
        last_fit, last_val = X_fit[:, -1, 0], X_val[:, -1, 0]
        sd = np.std(y_fit - last_fit)          # population std (ddof=0), fitting sequences only
        a_fit, a_val = (y_fit - last_fit) / sd, (y_val - last_val) / sd

        same_as_last = mae(to_real(y_val), to_real(last_val))

        # 5. Train with each seed
        scores = []
        for seed in SEEDS:
            run += 1
            tf.keras.utils.set_random_seed(seed)
            model = build_model(len(columns))
            stop = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE,
                                                    restore_best_weights=True)
            history = model.fit(X_fit, a_fit, validation_data=(X_val, a_val), epochs=MAX_EPOCHS,
                                batch_size=BATCH, shuffle=False, callbacks=[stop], verbose=0)
            pred = last_val + model.predict(X_val, verbose=0).ravel() * sd
            score = mae(to_real(y_val), to_real(pred))
            scores.append(score)
            per_seed_rows.append({"horizon_months": h, "inputs": set_name, "seed": seed,
                                  "val_MAE": score, "epochs_run": len(history.history["loss"])})
            tf.keras.backend.clear_session()

        # 6. Mean and std over seeds
        mean, spread = float(np.mean(scores)), float(np.std(scores))
        summary_rows.append({"horizon_months": h, "inputs": set_name, "n_features": len(columns),
                             "n_fit": len(X_fit), "val_MAE": mean, "spread": spread,
                             "same_as_last": same_as_last})
        minutes = (time.time() - start_time) / 60
        print(f"[run {run:3d}/{len(HORIZONS) * len(INPUT_SETS) * len(SEEDS)}, {minutes:5.1f} min] "
              f"h{h:<2d} {set_name:28s} MAE {mean:.3f} +- {spread:.3f} "
              f"(same-as-last {same_as_last:.3f})", flush=True)

# ---- Save ---------------------------------------------------------------------
OUTPUTS.mkdir(exist_ok=True)
summary = pd.DataFrame(summary_rows)
summary.to_csv(OUTPUTS / "validation_results_horizons.csv", index=False)
pd.DataFrame(per_seed_rows).to_csv(OUTPUTS / "validation_results_per_seed.csv", index=False)

# ---- Compare with the Colab reference (horizons 1, 3, 6) ----------------------
ref = pd.read_csv(REFERENCE_FILE)
both = summary.merge(ref, on=["horizon_months", "inputs"], how="left", suffixes=("", "_colab"))
both["tolerance"] = np.maximum(0.03, 2 * both["spread_colab"])
both["difference"] = (both["val_MAE"] - both["val_MAE_colab"]).abs()
both["within_tolerance"] = np.where(both["val_MAE_colab"].isna(), "no reference",
                                    np.where(both["difference"] <= both["tolerance"], "yes", "NO"))
both.to_csv(OUTPUTS / "validation_vs_colab.csv", index=False)

print("\nValidation MAE (15 months, real % units), mean +- std over 5 seeds")
print(f"{'h':>3} {'inputs':28s} {'mine':>15s} {'Colab':>15s} {'tolerance':>9s} {'ok?':>12s} {'same-as-last':>12s}")
for _, r in both.iterrows():
    colab = "-" if pd.isna(r["val_MAE_colab"]) else f"{r['val_MAE_colab']:.3f} +- {r['spread_colab']:.3f}"
    tol = "-" if pd.isna(r["val_MAE_colab"]) else f"{r['tolerance']:.3f}"
    print(f"{r['horizon_months']:>3d} {r['inputs']:28s} {r['val_MAE']:.3f} +- {r['spread']:.3f} "
          f"{colab:>15s} {tol:>9s} {r['within_tolerance']:>12s} {r['same_as_last']:12.3f}")
n_bad = (both["within_tolerance"] == "NO").sum()
print(f"\nOutside tolerance: {n_bad} of {(both['within_tolerance'] != 'no reference').sum()}")
print("Saved outputs/validation_results_horizons.csv, validation_results_per_seed.csv, "
      "validation_vs_colab.csv")
