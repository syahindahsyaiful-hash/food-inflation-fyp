"""
Step 5 - The "same as last value" reference (no model).

What this script does, in simple words:
  The simplest possible forecast is: "food inflation in h months will be the same as it is
  now". Any useful model must beat this. We measure its error (MAE, in real % units) with
  exactly the same sequences the LSTM will use:
    - each sequence uses 12 months of input; its last input month is e
    - its target month is t = e + horizon, and only targets inside the 90 training months count
    - validation = the last 15 training sequences
  We also measure it on three rolling windows of 12 target months each
  (target-month positions 54-65, 66-77 and 78-89, i.e. 54 <= t < 66, and so on).

Only the 90 training months are used (through common.load_training_data()).
"""
import pandas as pd

from common import HORIZONS, N_VAL, OUTPUTS, TARGET, load_training_data, mae, sequence_positions

# Reference numbers from the Colab work (tolerance 0.001)
REF_N_SEQ = {1: 78, 3: 76, 6: 73, 9: 70, 12: 67}
REF_VAL = {1: 0.273, 3: 0.847, 6: 1.793, 9: 2.833, 12: 3.660}
ROLLING_WINDOWS = [(54, 66), (66, 78), (78, 90)]     # target positions start <= t < end
REF_ROLLING = {3: [1.375, 0.775, 0.683], 6: [2.267, 1.567, 1.558],
               9: [2.842, 2.325, 2.808], 12: [3.133, 2.958, 3.867]}
TOL = 0.001

data = load_training_data()
food = data[TARGET].to_numpy()
print(f"Training data: {len(data)} months, {data['month'].iloc[0]} to {data['month'].iloc[-1]}")

rows = []

# ---- 1. 15-month validation ---------------------------------------------------
print("\nSame-as-last-value MAE on the 15 validation sequences (real % units)")
for h in HORIZONS:
    last_input, target = sequence_positions(h)
    assert len(last_input) == REF_N_SEQ[h], \
        f"Horizon {h}: {len(last_input)} sequences, expected {REF_N_SEQ[h]}"
    val_e, val_t = last_input[-N_VAL:], target[-N_VAL:]
    # The forecast for month t is simply the value at the last input month e.
    score = mae(food[val_t], food[val_e])
    print(f"  horizon {h}: {len(last_input)} sequences, validation targets "
          f"{data['month'].iloc[val_t[0]]} to {data['month'].iloc[val_t[-1]]}: "
          f"MAE {score:.3f} (Colab {REF_VAL[h]:.3f}; sequences expected {REF_N_SEQ[h]})")
    assert abs(score - REF_VAL[h]) < TOL, f"Horizon {h}: got {score:.4f}, expected {REF_VAL[h]}"
    rows.append({"horizon_months": h, "evaluation": "validation (last 15 sequences)", "MAE": score})

# ---- 2. Rolling windows ---------------------------------------------------------
print("\nSame-as-last-value MAE on the rolling windows (real % units)")
for h in REF_ROLLING:
    last_input, target = sequence_positions(h)
    for w, (start, end) in enumerate(ROLLING_WINDOWS, 1):
        keep = (target >= start) & (target < end)
        score = mae(food[target[keep]], food[last_input[keep]])
        ref = REF_ROLLING[h][w - 1]
        print(f"  horizon {h}, window {w} (targets {data['month'].iloc[start]} to "
              f"{data['month'].iloc[end - 1]}, {keep.sum()} sequences): MAE {score:.3f} (Colab {ref})")
        assert abs(score - ref) < TOL, f"Horizon {h} window {w}: got {score:.4f}, expected {ref}"
        rows.append({"horizon_months": h, "evaluation": f"rolling window {w} (positions {start}-{end - 1})",
                     "MAE": score})

# ---- 3. Save --------------------------------------------------------------------
OUTPUTS.mkdir(exist_ok=True)
out = OUTPUTS / "baseline_same_as_last.csv"
pd.DataFrame(rows).to_csv(out, index=False)
print(f"\nAll checks passed. Saved {out.relative_to(OUTPUTS.parent)}")
