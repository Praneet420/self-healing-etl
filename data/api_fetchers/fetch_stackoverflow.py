"""
fetch_stackoverflow.py
Download guidance for Stack Overflow data dump (manual 7z format).
Provides instructions to manually extract XML and convert to CSV.

Author: Praneet Patnaik
"""

def fetch_stackoverflow():
    print("🔗 Stack Overflow dump URL:")
    print("https://archive.org/download/stackexchange/stackoverflow.com-Posts.7z")
    print("\n⚠️ This is a large compressed XML file. Manual steps:")
    print("1. Download and extract .7z archive")
    print("2. Parse 'Posts.xml' using XML parser (e.g. lxml, BeautifulSoup)")
    print("3. Convert sample (e.g., 1000 Q&A) to CSV at: data/raw/stackoverflow_sample.csv")
    print("✅ Ideal for nested schema drift + Q&A NLP")

if __name__ == "__main__":
    fetch_stackoverflow()
