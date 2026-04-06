"""
fetch_cicids2017.py
Guides secure download of CICIDS2017 dataset for anomaly detection & intrusion modeling.

Author: Praneet Patnaik
"""

import os

def fetch_cicids2017():
    print("🛡️ CICIDS2017 Dataset Download Instructions:")
    print("🔗 https://www.unb.ca/cic/datasets/ids-2017.html")
    print("\n📁 Use the 'Machine Learning CSVs' version or 'Monday Working Hours.pcap'")
    print("📝 You’ll receive a CSV with labeled flows: Normal, DoS, PortScan, etc.")
    print("👉 Recommended Sample: 10,000 rows saved to data/raw/cicids2017_sample.csv")
    print("✅ Ideal for intrusion detection, multivariate time series anomaly testing")

    os.makedirs("data/raw/", exist_ok=True)

if __name__ == "__main__":
    fetch_cicids2017()
