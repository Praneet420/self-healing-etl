"""
train_anomaly_model.py
Trains tabular and time-series anomaly detection models:

- IsolationForest for tabular numeric data
- LSTM Autoencoder for sequential/time-series data

Saves trained models and evaluation reports.

Author: Praneet Patnaik
"""

import os
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report
from keras.models import Model
from keras.layers import Input, LSTM, RepeatVector
from keras import optimizers
from sklearn.preprocessing import MinMaxScaler

TABULAR_PATH = "data/processed/anomaly_tabular.csv"
TIME_PATH = "data/processed/anomaly_timeseries.csv"

MODEL_DIR = "ml/models/"
os.makedirs(MODEL_DIR, exist_ok=True)

def train_tabular_anomaly_detector():
    print("📊 Training Isolation Forest (tabular)...")
    df = pd.read_csv(TABULAR_PATH)

    if "label" in df.columns:
        y = df["label"]
        X = df.drop(columns=["label"])
    else:
        y = None
        X = df

    # Drop high-cardinality or irrelevant ID fields
    drop_cols = ["flow id", "timestamp"]  # drop also any UUID/trace id-like fields
    X = X.drop(columns=[col for col in drop_cols if col in X.columns], errors="ignore")

    # Convert IPs into numerical representation
    def ip_to_int(ip):
        try:
            parts = list(map(int, ip.split(".")))
            return (parts[0] << 24) + (parts[1] << 16) + (parts[2] << 8) + parts[3]
        except:
            return 0

    for ip_col in ["source ip", "destination ip"]:
        if ip_col in X.columns:
            X[ip_col] = X[ip_col].apply(ip_to_int)

    # Final numeric-only check
    X = X.select_dtypes(include=[np.number]).fillna(0)

    clf = IsolationForest(contamination=0.1, random_state=42)
    clf.fit(X)

    joblib.dump(clf, os.path.join(MODEL_DIR, "tabular_isolation_forest.pkl"))

    if y is not None:
        y_pred = clf.predict(X)
        y_pred = np.where(y_pred == -1, 1, 0)  # -1 → anomaly
        print(classification_report(y, y_pred))
    else:
        print("ℹ️ No label column found — skipping evaluation.")


def train_lstm_autoencoder():
    print("📈 Training LSTM Autoencoder (time-series)...")
    df = pd.read_csv(TIME_PATH)
    
    # Downsample to 300k
    df = df.sample(n=300_000, random_state=42)


    # Drop clearly non-numeric or ID-like columns
    non_numeric_cols = df.select_dtypes(include=["object"]).columns.tolist()
    print(f"🔎 Dropping non-numeric columns from timeseries: {non_numeric_cols}")
    df = df.drop(columns=non_numeric_cols)

    # Ensure all remaining values are numeric and scaled
    values = df.values
    scaler = MinMaxScaler()
    values_scaled = scaler.fit_transform(values)

    # Windowing for sequences
    timesteps = 10
    X_seq = []
    for i in range(timesteps, len(values_scaled)):
        X_seq.append(values_scaled[i - timesteps:i])
    X_seq = np.array(X_seq)

    input_dim = X_seq.shape[2]
    inputs = Input(shape=(timesteps, input_dim))
    encoded = LSTM(64, activation="relu")(inputs)
    decoded = RepeatVector(timesteps)(encoded)
    decoded = LSTM(input_dim, activation="relu", return_sequences=True)(decoded)

    model = Model(inputs, decoded)
    model.compile(optimizer=optimizers.Adam(), loss="mse")
    model.fit(X_seq, X_seq, epochs=20, batch_size=32, verbose=1)

    model.save(os.path.join(MODEL_DIR, "lstm_autoencoder.h5"))
    print("✅ LSTM Autoencoder saved")


if __name__ == "__main__":
    train_tabular_anomaly_detector()
    train_lstm_autoencoder()
