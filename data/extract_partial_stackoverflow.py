import os
import py7zr
from lxml import etree

SEVENZ_FILE = "data/raw/stackoverflow.com-Posts.7z"
EXTRACT_DIR = "data/temp_extract/"
EXTRACTED_XML = os.path.join(EXTRACT_DIR, "Posts.xml")
PARTIAL_XML = "data/processed/Posts_partial.xml"
MAX_ROWS = 150  # Keep full rows, reduce quantity

def extract_xml_from_archive():
    if not os.path.exists(EXTRACTED_XML):
        print("📦 Extracting Posts.xml from .7z...")
        with py7zr.SevenZipFile(SEVENZ_FILE, mode='r') as archive:
            archive.extract(targets=["Posts.xml"], path=EXTRACT_DIR)
        print("✅ Extraction complete.")
    else:
        print("✅ Posts.xml already extracted.")

def create_partial_xml():
    print(f"🔄 Creating full-featured XML with {MAX_ROWS} rows...")
    count = 0
    with open(EXTRACTED_XML, 'rb') as infile, open(PARTIAL_XML, 'wb') as outfile:
        outfile.write(b'<?xml version="1.0" encoding="utf-8"?>\n<posts>\n')
        context = etree.iterparse(infile, events=('end',), tag='row')

        for _, elem in context:
            if count >= MAX_ROWS:
                break

            # ⛔️ Do not remove any attributes
            outfile.write(etree.tostring(elem, encoding='utf-8') + b"\n")
            elem.clear()
            count += 1

        outfile.write(b'</posts>')
    print(f"✅ Created: {PARTIAL_XML} with {count} rows")

if __name__ == "__main__":
    extract_xml_from_archive()
    create_partial_xml()
