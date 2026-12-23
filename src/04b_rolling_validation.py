"""
Step 7 - Rolling validation: test every design on three different periods, not just one.

Why: the 15-month validation in 04 is one single period. A design that is good there might just
be lucky. Here every design is checked on three windows of 12 target months each:
    window 1: target positions 54-65 = Oct 2021 - Sep 2022
    window 2: target positions 66-77 = Oct 2022 - Sep 2023
    window 3: target positions 78-89 = Oct 2023 - Sep 2024

What this script does, in simple words, for every window, horizon and input set:
  1. Sequences: inputs = 12 months ending at month e, target month t = e + horizon.
     Training sequences: target BEFORE the window starts. Window sequences: target inside it.
  2. MinMax scaling fitted ONLY on the months before the window starts (refitted per window),
     so the model never sees anything from the window or later while it is being prepared.
  3. Change target exactly as in 04: answer = (y - last) / sd, sd = population std of
     (y - last) over that window's training sequences. Prediction = last + output * sd.
  4. Same LSTM and settings as 04, seeds 0-4. EarlyStopping watches the loss on the window's
     sequences (as in the Colab work).
  5. MAE in real % units per window; mean over seeds 0-4 and over seeds 0-2 (Colab used 3 seeds).

Only the 90 training months are used (through common.load_training_data()).

Usage:
    python src/04b_rolling_validation.py                 train everything, then make the tables
    python src/04b_rolling_validation.py --report-only   only rebuild the tables from the saved runs
"""
import os
import sys
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")    # hide TensorFlow info messages

import numpy as np
import pandas as pd

from common import (HORIZONS, OUTPUTS, PROJECT, TARGET, load_training_data, mae,
                    make_sequences, sequence_positions)

# ---- Settings (from CLAUDE.md and the 04b protocol; do not change without asking) ----
SEEDS = [0, 1, 2, 3, 4]
COLAB_SEEDS = [0, 1, 2]
UNITS, DROPOUT, LEARNING_RATE = 64, 0.2, 0.001
BATCH, MAX_EPOCHS, PATIENCE = 8, 100, 10
WINDOWS = [(54, 66), (66, 78), (78, 90)]     # target positions: start <= t < end
CHECK_TOL = 0.03

# Each input set = food_yoy (always first) + that group only.
FUEL_USD = ["ron95_mean", "ron97_mean", "diesel_mean", "usd_mean",
            "ron95_pct", "ron97_pct", "diesel_pct", "usd_pct"]
FAO = ["fao_all", "fao_cereals", "fao_oils"]
PPI_12M = ["ppi_crop_animal_12m", "ppi_fishing_12m", "ppi_food_mfg_12m", "ppi_refined_petrol_12m"]
PPI_FOOD = ["ppi_crop_animal", "ppi_food_mfg"]
FOOD_ONLY = "Food inflation only"
SAME_AS_LAST = "Same as last value"
INPUT_SETS = {
    FOOD_ONLY: [],
    "+ fuel and USD": FUEL_USD,
    "+ FAO (all, cereals, oils)": FAO,
    "+ PPI 12-month changes": PPI_12M,
    "+ PPI food (crop, food mfg)": PPI_FOOD,
    "+ FAO and PPI": FAO + PPI_12M,
    "+ FAO and PPI small": ["fao_all", "ppi_food_mfg_12m", "ppi_crop_animal_12m"],
    "+ all four factors": FUEL_USD + FAO + PPI_12M,
}
# Same-as-last numbers from 03_baseline.py (already approved), used as a cross-check.
BASELINE_03 = {3: [1.375, 0.775, 0.683], 6: [2.267, 1.567, 1.558],
               9: [2.842, 2.325, 2.808], 12: [3.133, 2.958, 3.867]}

REFERENCE_FILE = PROJECT / "reference" / "rolling_validation_results.csv"
PER_SEED_FILE = OUTPUTS / "rolling_per_seed.csv"
BASELINE_FILE = OUTPUTS / "rolling_same_as_last.csv"

data = load_training_data()
food = data[TARGET].to_numpy()
months = data["month"].to_numpy()
print(f"Training data: {len(data)} months, {months[0]} to {months[-1]}")


# =============================================================================
# Part 1: same as last value + number of training sequences (no model)
# =============================================================================
baseline_rows = []
for w, (start, end) in enumerate(WINDOWS, 1):
    for h in HORIZONS:
        last_input, target = sequence_positions(h)
        in_window = (target >= start) & (target < end)
        n_train = int((target < start).sum())
        assert in_window.sum() == end - start, "Each window should have 12 target months"
        score = mae(food[target[in_window]], food[last_input[in_window]])
        if h in BASELINE_03:
            assert abs(score - BASELINE_03[h][w - 1]) < 0.001, \
                f"Same-as-last h{h} window {w} = {score:.4f}, but 03_baseline gave {BASELINE_03[h][w - 1]}"
        baseline_rows.append({"window": w, "window_months": f"{months[start]} to {months[end - 1]}",
                              "horizon_months": h, "n_train_sequences": n_train,
                              "n_window_sequences": int(in_window.sum()), "same_as_last_MAE": score})
baseline = pd.DataFrame(baseline_rows)
OUTPUTS.mkdir(exist_ok=True)
baseline.to_csv(BASELINE_FILE, index=False)
print("Same-as-last values match 03_baseline.py for horizons 3, 6, 9, 12 (asserted).")


# =============================================================================
# Part 2: train the LSTMs (skipped with --report-only)
# =============================================================================
def build_model(n_features):
    """LSTM(64) -> Dropout(0.2) -> Dense(1), Adam lr 0.001, MSE (same as 04)."""
    import tensorflow as tf
    model = tf.keras.Sequential([
        tf.keras.Input(shape=(12, n_features)),
        tf.keras.layers.LSTM(UNITS),
        tf.keras.layers.Dropout(DROPOUT),
        tf.keras.layers.Dense(1),
    ])
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE), loss="mse")
    return model


if "--report-only" not in sys.argv:
    import tensorflow as tf
    from sklearn.preprocessing import MinMaxScaler

    n_runs = len(WINDOWS) * len(HORIZONS) * len(INPUT_SETS) * len(SEEDS)
    print(f"\n{len(WINDOWS)} windows x {len(HORIZONS)} horizons x {len(INPUT_SETS)} input sets x "
          f"{len(SEEDS)} seeds = {n_runs} training runs\n", flush=True)
    per_seed_rows, run, start_time = [], 0, time.time()

    for w, (start, end) in enumerate(WINDOWS, 1):
        for h in HORIZONS:
            for set_name, extra in INPUT_SETS.items():
                columns = [TARGET] + extra             # food_yoy is always feature 0

                # MinMax scaler fitted ONLY on the months before this window starts
                scaler = MinMaxScaler().fit(data[columns].to_numpy()[:start])
                scaled = scaler.transform(data[columns].to_numpy())
                food_min, food_max = scaler.data_min_[0], scaler.data_max_[0]

                def to_real(v):
                    """Scaled food_yoy back to real % units."""
                    return v * (food_max - food_min) + food_min

                X, y, _, target = make_sequences(scaled, h)
                train = target < start
                in_window = (target >= start) & (target < end)
                X_tr, y_tr, X_w, y_w = X[train], y[train], X[in_window], y[in_window]

                # Change target; sd from this window's training sequences only (ddof=0)
                last_tr, last_w = X_tr[:, -1, 0], X_w[:, -1, 0]
                sd = np.std(y_tr - last_tr)
                a_tr, a_w = (y_tr - last_tr) / sd, (y_w - last_w) / sd

                scores = []
                for seed in SEEDS:
                    run += 1
                    tf.keras.utils.set_random_seed(seed)
                    model = build_model(len(columns))
                    stop = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE,
                                                            restore_best_weights=True)
                    history = model.fit(X_tr, a_tr, validation_data=(X_w, a_w), epochs=MAX_EPOCHS,
                                        batch_size=BATCH, shuffle=False, callbacks=[stop], verbose=0)
                    pred = last_w + model.predict(X_w, verbose=0).ravel() * sd
                    score = mae(to_real(y_w), to_real(pred))
                    scores.append(score)
                    per_seed_rows.append({"window": w, "horizon_months": h, "inputs": set_name,
                                          "seed": seed, "MAE": score,
                                          "epochs_run": len(history.history["loss"]),
                                          "n_train_sequences": int(train.sum())})
                    tf.keras.backend.clear_session()

                # Save after every input set, so finished runs are never lost.
                pd.DataFrame(per_seed_rows).to_csv(PER_SEED_FILE, index=False)
                minutes = (time.time() - start_time) / 60
                left = minutes / run * (n_runs - run)
                print(f"[run {run:3d}/{n_runs}, {minutes:5.1f} min, ~{left:4.0f} min left] "
                      f"window {w} h{h:<2d} {set_name:28s} MAE seeds 0-4 {np.mean(scores):.3f} "
                      f"(seeds 0-2 {np.mean(scores[:3]):.3f})", flush=True)


# =============================================================================
# Part 3: tables
# =============================================================================
runs = pd.read_csv(PER_SEED_FILE)
expected_runs = len(WINDOWS) * len(HORIZONS) * len(INPUT_SETS) * len(SEEDS)
assert len(runs) == expected_runs, f"Expected {expected_runs} runs in {PER_SEED_FILE.name}, found {len(runs)}"
set_order = list(INPUT_SETS) + [SAME_AS_LAST]

# Mean per window over seeds 0-4 and over seeds 0-2
keys = ["horizon_months", "inputs", "window"]
per_window = runs.groupby(keys)["MAE"].agg(mean_seeds_0_4="mean",
                                           std_seeds_0_4=lambda s: np.std(s)).reset_index()
per_window = per_window.merge(runs[runs["seed"].isin(COLAB_SEEDS)].groupby(keys)["MAE"].mean()
                              .rename("mean_seeds_0_2").reset_index(), on=keys)
# Add the same-as-last rows (no seeds: the same number in every column)
sal = baseline.rename(columns={"same_as_last_MAE": "mean_seeds_0_4"})[["horizon_months", "window", "mean_seeds_0_4"]]
sal = sal.assign(inputs=SAME_AS_LAST, mean_seeds_0_2=sal["mean_seeds_0_4"], std_seeds_0_4=0.0)
per_window = pd.concat([per_window, sal], ignore_index=True)
per_window.to_csv(OUTPUTS / "rolling_per_window_long.csv", index=False)


def wide(value_col):
    """One row per horizon and input set; columns window1, window2, window3, average."""
    t = per_window.pivot_table(index=["horizon_months", "inputs"], columns="window", values=value_col)
    t.columns = [f"window{c}" for c in t.columns]
    t["average"] = t[["window1", "window2", "window3"]].mean(axis=1)
    t = t.reset_index()
    t["inputs"] = pd.Categorical(t["inputs"], set_order, ordered=True)
    return t.sort_values(["horizon_months", "inputs"]).reset_index(drop=True)


main = wide("mean_seeds_0_4")
colab3 = wide("mean_seeds_0_2")
main.to_csv(OUTPUTS / "rolling_validation_results.csv", index=False)
colab3.to_csv(OUTPUTS / "rolling_validation_results_seeds0-2.csv", index=False)

# ---- Checks against the Colab reference (seeds 0-2) ----------------------------
ref = pd.read_csv(REFERENCE_FILE)
check_rows = []
for _, r in ref.iterrows():
    mine = colab3[(colab3["horizon_months"] == r["horizon_months"]) & (colab3["inputs"] == r["inputs"])]
    assert len(mine) == 1, f"No result for {r['horizon_months']} {r['inputs']}"
    for col in ["window1", "window2", "window3", "average"]:
        diff = abs(mine[col].iloc[0] - r[col])
        check_rows.append({"horizon_months": r["horizon_months"], "inputs": r["inputs"], "cell": col,
                           "mine_seeds_0_2": mine[col].iloc[0], "colab": r[col], "difference": diff,
                           "result": "pass" if diff <= CHECK_TOL else "FAIL"})
checks = pd.DataFrame(check_rows)
checks.to_csv(OUTPUTS / "rolling_vs_colab.csv", index=False)

# ---- Extra table a: average over windows, % change versus food-only -------------
a = main[["horizon_months", "inputs", "average"]].copy()
food_avg = a[a["inputs"] == FOOD_ONLY].set_index("horizon_months")["average"]
a["pct_change_vs_food_only"] = (a["average"] / a["horizon_months"].map(food_avg) - 1) * 100
a.to_csv(OUTPUTS / "rolling_table_a_average.csv", index=False)

# ---- Extra table b: in how many windows does it beat food-only / same-as-last? ----
b_rows = []
for (h, inputs), g in main.groupby(["horizon_months", "inputs"], observed=True):
    if inputs == SAME_AS_LAST:
        continue
    food_row = main[(main["horizon_months"] == h) & (main["inputs"] == FOOD_ONLY)].iloc[0]
    sal_row = main[(main["horizon_months"] == h) & (main["inputs"] == SAME_AS_LAST)].iloc[0]
    r = g.iloc[0]
    wcols = ["window1", "window2", "window3"]
    b_rows.append({"horizon_months": h, "inputs": inputs,
                   "beats_food_only": "-" if inputs == FOOD_ONLY else
                   f"{sum(r[c] < food_row[c] for c in wcols)} of 3",
                   "beats_same_as_last": f"{sum(r[c] < sal_row[c] for c in wcols)} of 3"})
b = pd.DataFrame(b_rows)
b.to_csv(OUTPUTS / "rolling_table_b_wins.csv", index=False)

# ---- Print the receipt ------------------------------------------------------------
pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 200)
print("\nNumber of training sequences per window (each window has 12 window sequences)")
print(baseline.pivot(index="horizon_months", columns="window", values="n_train_sequences")
      .rename(columns=lambda c: f"window{c}").to_string())

print("\nRolling validation MAE (real % units), mean over seeds 0-4")
print(main.round(3).to_string(index=False))

print(f"\nCheck against Colab (seeds 0-2, tolerance {CHECK_TOL})")
print(checks.round(3).to_string(index=False))
print(f"Passed {(checks['result'] == 'pass').sum()} of {len(checks)} cells")

print("\nTable a: average over the 3 windows (seeds 0-4) and % change versus food-only")
print(a.round(3).to_string(index=False))

print("\nTable b: windows (of 3) where the input set beats food-only / same-as-last (seeds 0-4)")
print(b.to_string(index=False))

print(f"\nEpochs trained: min {runs['epochs_run'].min()}, max {runs['epochs_run'].max()}, "
      f"runs that reached {MAX_EPOCHS}: {(runs['epochs_run'] == MAX_EPOCHS).sum()}")
print("Saved to outputs/: rolling_per_seed.csv, rolling_same_as_last.csv, rolling_per_window_long.csv, "
      "rolling_validation_results.csv, rolling_validation_results_seeds0-2.csv, rolling_vs_colab.csv, "
      "rolling_table_a_average.csv, rolling_table_b_wins.csv")
