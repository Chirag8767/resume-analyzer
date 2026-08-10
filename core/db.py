"""
Job catalog storage. The original project connected to a MySQL server with
a hardcoded username/password baked into app.py — that's both a security
issue (real credentials sitting in plaintext / in Git history) and a setup
hurdle for anyone else running the project. This uses a local SQLite file
instead: zero setup, no secrets to leak, and it's a drop-in swap for a real
database later if you ever need one (see README).
"""

import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "resume_analyzer.db"
SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs_seed.json"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            keywords TEXT NOT NULL
        )
    """)
    conn.commit()

    row_count = conn.execute("SELECT COUNT(*) AS c FROM jobs").fetchone()["c"]
    if row_count == 0:
        with open(SEED_PATH, "r", encoding="utf-8") as f:
            jobs = json.load(f)
        conn.executemany(
            "INSERT INTO jobs (title, description, keywords) VALUES (?, ?, ?)",
            [(j["title"], j["description"], ",".join(j["keywords"])) for j in jobs],
        )
        conn.commit()
    conn.close()


def load_jobs() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT title, description, keywords FROM jobs").fetchall()
    conn.close()
    return [
        {
            "title": row["title"],
            "description": row["description"],
            "keywords": [kw.strip().lower() for kw in row["keywords"].split(",")],
        }
        for row in rows
    ]
