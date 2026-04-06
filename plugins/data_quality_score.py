"""
data_quality_score.py
Computes a data quality score (0–100) based on:
- Null % (lower is better)
- Unique ratio
- Skewness
- Outlier count

Author: Praneet Patnaik
"""

import pandas as pd
import numpy as np

def compute_score(df: pd.DataFrame) -> float:
    null_score = 100 - (df.isnull().sum().sum() / df.size * 100)
    uniqueness = df.nunique().mean() / df.shape[0] * 100
    skewness = 100 - df.skew(numeric_only=True).abs().mean() * 10
    outlier_score = 100

    for col in df.select_dtypes(include=np.number):
        q1, q3 = np.percentile(df[col].dropna(), [25, 75])
        iqr = q3 - q1
        outliers = ((df[col] < (q1 - 1.5 * iqr)) | (df[col] > (q3 + 1.5 * iqr))).sum()
        outlier_score -= (outliers / df.shape[0]) * 100

    return max(0, min((null_score + uniqueness + skewness + outlier_score) / 4, 100))
