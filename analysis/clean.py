"""
JobPulse Cleaner
Loads raw CSV, cleans data with Pandas/NumPy, extracts skills,
and loads into SQLite.
"""
import pandas as pd
import numpy as np
import sqlite3
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw_jobs.csv")
DB_DIR = os.path.join(BASE_DIR, "database")
DB_PATH = os.path.join(DB_DIR, "jobs.db")

# Skills we track (must match the columns used in api/app.py)
SKILL_KEYWORDS = [
    "python", "javascript", "react", "sql", "docker", "aws",
    "pandas", "numpy", "flask", "django", "git", "html", "css",
]


def clean_and_extract():
    if not os.path.exists(RAW_PATH):
        print(f"❌ Missing {RAW_PATH}. Run scraper/scrape.py first.")
        sys.exit(1)

    df = pd.read_csv(RAW_PATH)

    if df.empty:
        print("❌ CSV is empty. Re-run the scraper.")
        sys.exit(1)

    # --- Cleaning ---
    df["title"] = df["title"].fillna("").str.strip()
    df["company"] = df["company"].fillna("").str.strip()
    df["location"] = df["location"].fillna("Remote").str.strip()
    df["tags"] = df["tags"].fillna("").astype(str)
    df = df.drop_duplicates(subset=["title", "company", "location"]).reset_index(drop=True)

    # --- Remote flag (NumPy) ---
    loc_lower = df["location"].str.lower()
    df["is_remote"] = np.where(
        loc_lower.str.contains("remote|worldwide|anywhere|global", regex=True, na=False),
        1, 0,
    )

    # --- Skill extraction (binary columns) ---
    tags_lower = df["tags"].str.lower()
    for skill in SKILL_KEYWORDS:
        df[f"skill_{skill}"] = np.where(
            tags_lower.str.contains(skill, regex=False, na=False), 1, 0
        )

    # --- Load into SQLite ---
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("jobs", conn, if_exists="replace", index=False)
    conn.close()

    print(f"✅ Cleaned {len(df)} rows and loaded into {DB_PATH}")
    print(f"   Remote jobs: {int(df['is_remote'].sum())} / {len(df)}")
    print("   Top 5 skills:")
    skill_counts = {s: int(df[f"skill_{s}"].sum()) for s in SKILL_KEYWORDS}
    for skill, count in sorted(skill_counts.items(), key=lambda x: -x[1])[:5]:
        print(f"     • {skill}: {count}")


if __name__ == "__main__":
    clean_and_extract()