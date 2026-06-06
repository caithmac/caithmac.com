#!/usr/bin/env python
"""
Scaffold book review templates for unreviewed books.
Run: python scripts/scaffold_reviews.py
Creates markdown files in src/content/reviews/ for books without reviews.
"""
import json, os, re

BOOKS_PATH = "src/data/books.json"
REVIEWS_DIR = "src/content/reviews"

# Load books
with open(BOOKS_PATH, encoding="utf-8") as f:
    books_data = json.load(f)

# Get existing review goodreads IDs
existing_ids = set()
for fname in os.listdir(REVIEWS_DIR):
    if fname.endswith(".md"):
        with open(os.path.join(REVIEWS_DIR, fname), encoding="utf-8") as f:
            content = f.read()
            match = re.search(r'goodreadsId:\s*"?(\d+)"?', content)
            if match:
                existing_ids.add(match.group(1))

# Find unreviewed books
def slugify(title):
    return re.sub(r'[^a-z0-9]+', '-', title.lower().strip())[:60]

scaffolded = 0
for shelf, books in books_data.items():
    for book in books:
        gid = book.get("goodreads_id", "")
        if gid and gid not in existing_ids and book.get("title"):
            slug = slugify(book["title"])
            filepath = os.path.join(REVIEWS_DIR, f"{slug}.md")
            if not os.path.exists(filepath):
                clean_title = book['title'].replace('"', '\\"')
                template = f"""---
title: "{clean_title}"
author: "{book['author']}"
shelf: "{shelf}"
rating: 0
cover: "{book['image']}"
goodreadsId: "{gid}"
published: "{book.get('published', '')}"
status: draft
---

Your review goes here. Delete this line and write.
"""
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(template)
                print(f"  Created: {slug}.md")
                scaffolded += 1
            existing_ids.add(gid)

print(f"\n{scaffolded} new review templates created in {REVIEWS_DIR}/")
