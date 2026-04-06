"""
fetch_mimic_iii.py
Instructions for downloading the MIMIC-III medical dataset for testing compliance,
PII handling, and data masking under GDPR/SOC2.

Author: Praneet Patnaik
"""

def fetch_mimic_iii():
    print("🏥 MIMIC-III Dataset Access Instructions:")
    print("🔗 https://physionet.org/content/mimiciii/1.4/")
    print("\n⚠️ You must register + complete a CITI training to access.")
    print("✅ Once approved, download tables like ADMISSIONS.csv, PATIENTS.csv, LABEVENTS.csv")
    print("📄 Ideal PII fields: patient_id, date_of_birth, gender, SSN (if simulated)")
    print("📁 Save processed data to: data/raw/mimiciii_sample.csv")

if __name__ == "__main__":
    fetch_mimic_iii()
