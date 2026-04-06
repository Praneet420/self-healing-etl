"""
fault_generator.py
Generates CSV files with injected faults to test self-healing ETL layers.

Fault Types:
- schema drift (renamed/dropped columns)
- null injection
- corrupted entries
- PII fields for compliance check

Author: Praneet Patnaik
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime

OUTPUT_DIR = "data/simulated_faults/"

def inject_faults():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Base clean dataset
    data = {
        "user_id": np.arange(1, 101),
        "age": np.random.randint(18, 65, size=100),
        "income": np.random.randint(30000, 120000, size=100),
        "email": [f"user{i}@test.com" for i in range(1, 101)],
        "country": np.random.choice(["DE", "IN", "US", "FR"], size=100)
    }
    df = pd.DataFrame(data)
    
    # File 1: schema drift (rename column)
    drift_df = df.rename(columns={"income": "salary"})
    drift_df.to_csv(f"{OUTPUT_DIR}/schema_drift_{timestamp}.csv", index=False)

    # File 2: null values injected
    null_df = df.copy()
    null_df.loc[::5, "age"] = np.nan
    null_df.to_csv(f"{OUTPUT_DIR}/null_injection_{timestamp}.csv", index=False)

    # File 3: corrupted values
    corrupt_df = df.copy()
    corrupt_df.loc[::10, "age"] = "UNKNOWN"
    corrupt_df.to_csv(f"{OUTPUT_DIR}/corrupt_values_{timestamp}.csv", index=False)

    # File 4: PII compliance test
    pii_df = df.copy()
    pii_df["ssn"] = [f"XXX-XX-{str(i).zfill(4)}" for i in range(100)]
    pii_df.to_csv(f"{OUTPUT_DIR}/compliance_violation_{timestamp}.csv", index=False)

    print("✅ Simulated fault datasets generated.")

if __name__ == "__main__":
    inject_faults()
