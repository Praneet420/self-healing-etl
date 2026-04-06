"""
train_schema_model.py
Enhanced schema drift detector using metadata features and SMOTE balancing.

This script:
- Loads the parsed schema profile dataset
- Applies SMOTE to balance classes with adaptive k_neighbors
- Trains a RandomForest model with class weights
- Evaluates performance
- Saves model, report, and feature importance plot

Author: Praneet Patnaik
"""

import os
import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE

# ==== Paths ====
DATA_PATH = "data/processed/schema_profile_dataset.csv"
MODEL_PATH = "ml/models/schema_drift_detector.pkl"
REPORT_PATH = "documents/ai_generated/schema_drift_report.txt"
PLOT_PATH = "documents/ai_generated/schema_feature_importance.png"

# ==== Load Data ====
def load_data():
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError("❌ Schema profile dataset not found.")
    return pd.read_csv(DATA_PATH)

# ==== Training Pipeline ====
def train_model():
    df = load_data()
    print("📊 Drift label distribution:\n", df["drifted"].value_counts())

    X = df.drop(columns=["drifted", "column_name"])
    y = df["drifted"]

    # Stratified split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, stratify=y, test_size=0.2, random_state=42
    )

    # Determine minority count
    minority_class_count = sum(y_train == 1)
    smote_k = max(1, min(5, minority_class_count - 1))  # Ensure k_neighbors <= samples - 1

    if minority_class_count > 1:
        smote = SMOTE(random_state=42, k_neighbors=smote_k)
        X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)
        print(f"🧪 Applied SMOTE with k_neighbors={smote_k}")
    else:
        X_train_resampled, y_train_resampled = X_train, y_train
        print("⚠️ Skipping SMOTE: Too few positive drifted samples to apply safely.")

    # Train model
    clf = RandomForestClassifier(
        n_estimators=100, random_state=42, class_weight="balanced"
    )
    clf.fit(X_train_resampled, y_train_resampled)
    y_pred = clf.predict(X_test)

    # Save model
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(clf, MODEL_PATH)

    # Save report
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write(classification_report(y_test, y_pred, zero_division=0))

    # Save feature importance plot
    plt.figure(figsize=(10, 5))
    sns.barplot(x=clf.feature_importances_, y=X.columns)
    plt.title("Feature Importance for Schema Drift Detection")
    plt.tight_layout()
    os.makedirs(os.path.dirname(PLOT_PATH), exist_ok=True)
    plt.savefig(PLOT_PATH)

    print(f"\n✅ Model saved to: {MODEL_PATH}")
    print(f"📄 Report saved to: {REPORT_PATH}")
    print(f"📊 Feature plot saved to: {PLOT_PATH}")
    print("✅ Schema drift detection model training complete.")

# ==== Main ====
if __name__ == "__main__":
    train_model()
