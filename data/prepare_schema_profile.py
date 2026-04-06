"""
prepare_schema_profile.py
Generates schema profiling metadata from Stack Overflow Posts XML.

Processes a partial sample of Posts.xml (exported from 7z archive),
extracts tag attributes, calculates null/uniqueness/length stats, and
assigns synthetic 'drifted' flags for schema drift ML model training.

Author: Praneet Patnaik
Master's Thesis – Self-Healing AI-Enhanced ETL Pipeline
"""

import os
import pandas as pd
from lxml import etree

# === Constants ===
RAW_XML = "data/processed/Posts_partial.xml"
OUT_CSV = "data/processed/schema_profile_dataset.csv"

# === XML Parser Function ===
def extract_schema_profiles(xml_path, max_rows=1000):
    """
    Iteratively parses <row> tags and extracts attribute dictionaries.
    """
    rows = []
    row_counter = 0
    print("🔍 Reading XML...")

    try:
        context = etree.iterparse(xml_path, events=('end',), tag='row')
    except FileNotFoundError:
        print(f"❌ File not found: {xml_path}")
        return pd.DataFrame()

    for event, elem in context:
        if elem.tag != "row":
            continue
        row_data = dict(elem.attrib)
        if row_data:
            rows.append(row_data)
            row_counter += 1
        if row_counter <= 5:
            print(f"\n--- Row {row_counter} ---")
            print(row_data)
        if row_counter >= max_rows:
            break
        elem.clear()
        while elem.getprevious() is not None:
            del elem.getparent()[0]

    df = pd.DataFrame(rows)
    print(f"\n🧾 Parsed shape: {df.shape}")
    print(f"📌 Sample columns: {list(df.columns)[:10]}")
    return df

# === Schema Profile Function ===
def label_schema_drift(df: pd.DataFrame) -> pd.DataFrame:
    """
    Creates schema profile with basic statistics for each column.
    """
    if df.empty or df.shape[1] == 0:
        print("❌ Parsed DataFrame is empty. Cannot generate schema profile.")
        return None

    df = df.dropna(axis=1, how='all')  # Drop fully empty columns

    profile_df = pd.DataFrame({
        "column_name": df.columns,
        "null_ratio": df.isnull().mean().values,
        "unique_ratio": df.nunique().div(len(df)).values,
        "avg_len": df.astype(str).apply(lambda col: col.str.len().mean()).values,
        # Simulate schema drift: mark columns containing rich user content
        "drifted": [1 if col in ("Body", "Title", "Tags") else 0 for col in df.columns]
    })

    return profile_df

# === Main Routine ===
def main():
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)

    df = extract_schema_profiles(RAW_XML, max_rows=150)

    if df is None or df.empty:
        print("⚠️ Aborting: No data extracted from XML.")
        return

    profile_df = label_schema_drift(df)

    if profile_df is not None and not profile_df.empty:
        profile_df.to_csv(OUT_CSV, index=False)
        print(f"\n✅ Schema profile saved to: {OUT_CSV}")
        print(f"📊 Columns in profile: {list(profile_df.columns)}")
    else:
        print("⚠️ Profile generation skipped due to invalid data.")

# === Entry Point ===
if __name__ == "__main__":
    main()
