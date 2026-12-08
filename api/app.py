"""
JobPulse API
Serves aggregated job-market statistics from SQLite as JSON.
Also serves the frontend static files so the whole app runs from one server.
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "jobs.db")
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)

# Must match SKILL_KEYWORDS in analysis/clean.py
SKILLS = [
    "python", "javascript", "react", "sql", "docker", "aws",
    "pandas", "numpy", "flask", "django", "git", "html", "css",
]


def query_db(sql, params=()):
    if not os.path.exists(DB_PATH):
        return []
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.route("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/stats/top-skills")
def top_skills():
    parts = [f"SELECT '{s}' AS skill, COALESCE(SUM(skill_{s}), 0) AS count FROM jobs" for s in SKILLS]
    sql = " UNION ALL ".join(parts) + " ORDER BY count DESC"
    return jsonify(query_db(sql))


@app.route("/api/stats/remote")
def remote_stats():
    return jsonify(query_db(
        "SELECT is_remote, COUNT(*) AS count FROM jobs GROUP BY is_remote"
    ))


@app.route("/api/stats/top-companies")
def top_companies():
    return jsonify(query_db(
        "SELECT company, COUNT(*) AS count FROM jobs "
        "WHERE company != '' GROUP BY company ORDER BY count DESC LIMIT 10"
    ))


@app.route("/api/stats/top-locations")
def top_locations():
    return jsonify(query_db(
        "SELECT location, COUNT(*) AS count FROM jobs "
        "GROUP BY location ORDER BY count DESC LIMIT 10"
    ))


@app.route("/api/jobs")
def recent_jobs():
    return jsonify(query_db(
        "SELECT title, company, location, tags, url FROM jobs LIMIT 20"
    ))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)