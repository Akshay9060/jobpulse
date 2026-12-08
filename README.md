# 📊 JobPulse — Job Market Analytics Dashboard

An end-to-end data pipeline that scrapes real remote job listings,
cleans them with Pandas/NumPy, stores them in SQLite, and serves an
interactive dashboard via Flask.

## Tech Stack
- **Scraping:** Python, Requests (RemoteOK public API)
- **Data:** Pandas, NumPy
- **Database:** SQLite (SQL)
- **Backend:** Flask, Flask-CORS
- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Deployment:** Docker, Render

## Quick Start

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python scraper/scrape.py        # 1. fetch real jobs → data/raw_jobs.csv
python analysis/clean.py        # 2. clean + load → database/jobs.db
python api/app.py               # 3. serve app at http://localhost:5000