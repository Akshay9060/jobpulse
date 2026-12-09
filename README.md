# JobPulse — Job Market Analytics Dashboard

**Live Demo:** https://jobpulse-uz4p.onrender.com/

An end-to-end data pipeline that scrapes real remote job listings, cleans them with Pandas/NumPy, stores them in SQLite, and serves an interactive dashboard via Flask.

## Tech Stack

- **Scraping:** Python, Requests (RemoteOK public API)
- **Data:** Pandas, NumPy
- **Database:** SQLite (SQL)
- **Backend:** Flask, Flask-CORS
- **Frontend:** HTML, CSS, JavaScript, Chart.js
- **Deployment:** Docker, Render

> **Note:** The free Render tier sleeps after 15 minutes of inactivity. First load may take ~30s to wake up.

## Run with Docker (recommended)

```
docker build -t jobpulse .
docker run --rm -p 5000:5000 jobpulse
```

Open http://localhost:5000

> Data is scraped from RemoteOK at image build time. Rebuild the image to refresh it.

## Run locally (development)

```
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python scraper/scrape.py        # 1. fetch real jobs -> data/raw_jobs.csv
python analysis/clean.py        # 2. clean + load -> database/jobs.db
python api/app.py               # 3. dev server at http://localhost:5000
```

## Pipeline

```
RemoteOK API
    -> scraper/scrape.py        (fetch listings -> data/raw_jobs.csv)
    -> analysis/clean.py        (clean + flag -> database/jobs.db)
    -> api/app.py               (Flask API)
    -> frontend/                (dashboard)
```

