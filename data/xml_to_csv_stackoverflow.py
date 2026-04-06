import pandas as pd
from lxml import etree

INPUT_XML = "data/processed/Posts_partial.xml"
OUTPUT_CSV = "data/processed/stackoverflow_sample.csv"
MAX_ROWS = 150  # Match extracted count

def parse_posts_xml(xml_file, max_rows):
    context = etree.iterparse(xml_file, events=('end',), tag='row')
    rows = []

    for i, (_, elem) in enumerate(context):
        if i >= max_rows:
            break
        row_data = {k: v for k, v in elem.attrib.items()}
        if row_data:
            rows.append(row_data)
        elem.clear()

    del context
    return pd.DataFrame(rows)

def main():
    print(f"📖 Parsing XML and converting to CSV ({MAX_ROWS} rows)...")
    df = parse_posts_xml(INPUT_XML, MAX_ROWS)
    
    if not df.empty:
        df.to_csv(OUTPUT_CSV, index=False)
        print(f"✅ Saved: {OUTPUT_CSV}")
        print(f"📊 Columns: {list(df.columns)}")
        print(f"🔢 Rows: {len(df)}")
    else:
        print("❌ ERROR: No columns found. Check XML formatting or tag structure.")

if __name__ == "__main__":
    main()
