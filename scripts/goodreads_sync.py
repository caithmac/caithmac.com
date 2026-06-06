#!/usr/bin/env python
"""
Goodreads weekly sync script for caithmac.com
Pulls RSS feeds, compares with previous snapshot, reports new additions.
Run: python goodreads_sync.py
"""
import json, os, subprocess, xml.etree.ElementTree as ET
from datetime import datetime

USER_ID = "36894413"
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(DATA_DIR, "goodreads_state.json")

SHELVES = ["read", "currently-reading", "to-read"]

def fetch_shelf(shelf):
    url = f"https://www.goodreads.com/review/list_rss/{USER_ID}?shelf={shelf}"
    r = subprocess.run(["curl", "-sL", url, "-A", "Mozilla/5.0"],
                       capture_output=True, text=True, timeout=30)
    root = ET.fromstring(r.stdout)
    books = []
    for item in root.findall(".//item"):
        book = {
            "title": item.findtext("title", ""),
            "author": item.findtext("author_name", ""),
            "link": item.findtext("link", ""),
            "image": item.findtext("book_large_image_url", ""),
            "rating": item.findtext("user_rating", ""),
            "avg_rating": item.findtext("average_rating", ""),
            "published": item.findtext("book_published", ""),
            "pages": "",
            "goodreads_id": "",
        }
        book_elem = item.find("book")
        if book_elem is not None:
            book["pages"] = book_elem.findtext("num_pages", "")
        # Extract ID from book link
        guid = item.findtext("book_id", "")
        if not guid:
            guid = item.findtext("guid", "")
        book["goodreads_id"] = guid
        books.append(book)
    return books

# Load previous state
prev = {}
if os.path.exists(STATE_FILE):
    with open(STATE_FILE) as f:
        prev = json.load(f)

# Fetch all shelves
current = {}
new_books = []
for shelf in SHELVES:
    current[shelf] = fetch_shelf(shelf)
    prev_ids = set(b["title"] for b in prev.get(shelf, []))
    for book in current[shelf]:
        if book["title"] not in prev_ids:
            new_books.append({**book, "shelf": shelf})

# Save state
with open(STATE_FILE, "w") as f:
    json.dump(current, f, ensure_ascii=False, indent=2)

# Report
now = datetime.now().strftime("%Y-%m-%d %H:%M")
if new_books:
    print(f"[{now}] {len(new_books)} new books:")
    for b in new_books:
        print(f"  [{b['shelf']}] {b['title']} — {b['author']}")
else:
    print(f"[{now}] No new books.")

# Also write books.json for the site
os.makedirs(os.path.join(DATA_DIR, "..", "src", "data"), exist_ok=True)
data_path = os.path.join(DATA_DIR, "..", "src", "data", "books.json")
with open(data_path, "w", encoding="utf-8") as f:
    json.dump(current, f, ensure_ascii=False, indent=2)
print(f"Updated {data_path}")
