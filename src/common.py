"""
Shared helpers for the modelling scripts 03, 04 and 04b.

SAFEGUARD: load_training_data() returns ONLY the first 90 months (Apr 2017 - Sep 2024).
The 23 test months (Oct 2024 - Aug 2026) are never even read from the file here.
Only src/05_final_test.py may load all 113 months.
"""
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
MERGED_FILE = PROJECT / "data" / "clean" / "merged_all_monthly.csv"
OUTPUTS = PROJECT / "outputs"

N_TRAIN = 90           # first 90 months = training data
LAST_TRAIN_MONTH = "2024-09"
LOOKBACK = 12          # each sequence uses the last 12 months as input
N_VAL = 15             # validation = the last 15 training sequences
HORIZONS = [1, 3, 6, 9, 12]   # months ahead (9 and 12 approved by the supervisor, 9 Oct 2026)
TARGET = "food_yoy"


def load_training_data():
    """Read ONLY the first 90 months of the merged table (the training data)."""
    # nrows=90 makes pandas stop reading after 90 data rows, so test rows are never loaded.
    data = pd.read_csv(MERGED_FILE, dtype={"month": str}, nrows=N_TRAIN)
    assert len(data) == N_TRAIN, f"Expected {N_TRAIN} training months, got {len(data)}"
    assert data["month"].iloc[0] == "2017-04", "Training data should start in 2017-04"
    assert data["month"].iloc[-1] == LAST_TRAIN_MONTH, \
        f"Training data should end in {LAST_TRAIN_MONTH}, got {data['month'].iloc[-1]}"
    return data


def sequence_positions(horizon, n_rows=N_TRAIN, lookback=LOOKBACK):
    """
    List the row positions of every sequence, in time order.

    A sequence uses the input months e-11 ... e (e = its last input month) and its
    target month is t = e + horizon. Only targets with t < n_rows are allowed, so every
    target lies inside the training data.
    Returns two arrays: last input month e, and target month t (row positions 0..89).
    """
    last_input = np.arange(lookback - 1, n_rows - horizon)
    target = last_input + horizon
    assert target.max() < n_rows
    return last_input, target


def make_sequences(values, horizon, lookback=LOOKBACK):
    """
    Cut a (months x features) array into model inputs X and targets y.
    X[i] = rows e-11 ... e (all features); y[i] = feature 0 (food_yoy) at month t = e + horizon.
    Also returns e and t, so we always know which months a sequence belongs to.
    """
    last_input, target = sequence_positions(horizon, len(values), lookback)
    X = np.stack([values[e - lookback + 1:e + 1] for e in last_input])
    y = values[target, 0]
    return X, y, last_input, target


def mae(a, b):
    """Mean absolute error."""
    return float(np.mean(np.abs(np.asarray(a) - np.asarray(b))))
