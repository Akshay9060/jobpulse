"""
JobPulse Scraper
Fetches real job listings from RemoteOK public API and saves to CSV.
"""
import requests
import csv
import time
import os
import sys

API_URL = "https://remoteok.com/api"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}

# Resolve paths relative to project root (works from any working directory)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_PATH = os.path.join(BASE_DIR, "data", "raw_jobs.csv")


def scrape_jobs():
    print(f"Fetching jobs from {API_URL} ...")
    try:
        response = requests.get(API_URL, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        sys.exit(1)

    try:
        data = response.json()
    except ValueError:
        print("❌ API did not return JSON. It may be blocking this IP.")
        print("Response preview:", response.text[:200])
        sys.exit(1)

    if not isinstance(data, list):
        print("❌ Unexpected API response format.")
        sys.exit(1)

    jobs = []
    for item in data:
        # First item is a legal notice (no 'position' key) — skip it
        if not isinstance(item, dict) or "position" not in item:
            continue

        tags = item.get("tags", [])
        jobs.append({
            "title": (item.get("position") or "").strip(),
            "company": (item.get("company") or "").strip(),
            "location": (item.get("location") or "Remote").strip() or "Remote",
            "tags": ", ".join(tags) if isinstance(tags, list) else str(tags),
            "date": item.get("date", ""),
            "url": item.get("url", ""),
        })

    if not jobs:
        print("⚠️ No jobs parsed. API format may have changed.")
        sys.exit(1)

    # Ensure output directory exists
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["title", "company", "location", "tags", "date", "url"]
        )
        writer.writeheader()
        writer.writerows(jobs)

    print(f"✅ Scraped {len(jobs)} jobs → {OUTPUT_PATH}")
    time.sleep(1)  # polite delay


if __name__ == "__main__":
    scrape_jobs()