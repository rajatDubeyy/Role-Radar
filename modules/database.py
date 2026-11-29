import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.environ.get("ROLERADAR_DB", Path(__file__).resolve().parent.parent / "roleradar.db"))
STATUSES = ["Saved", "Applied", "Interview", "Offer", "Rejected"]


def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with _connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            url TEXT,
            status TEXT NOT NULL DEFAULT 'Saved',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )""")
        # lightweight migrations so databases from the old version keep working
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(applications)")}
        if "notes" not in cols:
            conn.execute("ALTER TABLE applications ADD COLUMN notes TEXT DEFAULT ''")
        if "match_score" not in cols:
            conn.execute("ALTER TABLE applications ADD COLUMN match_score REAL")


def is_saved(url="", title="", company=""):
    with _connect() as conn:
        if url:
            row = conn.execute("SELECT 1 FROM applications WHERE url=?", (url,)).fetchone()
        else:
            row = conn.execute("SELECT 1 FROM applications WHERE title=? AND company=?", (title, company)).fetchone()
        return row is not None


def add_application(title, company, url="", status="Saved", match_score=None, notes=""):
    """Insert an application; returns True if added, False if it already existed."""
    if is_saved(url, title, company):
        return False
    with _connect() as conn:
        conn.execute("INSERT INTO applications(title,company,url,status,match_score,notes) VALUES(?,?,?,?,?,?)",
                     (title, company, url, status if status in STATUSES else "Saved", match_score, notes))
    return True


def get_applications():
    with _connect() as conn:
        rows = conn.execute("SELECT * FROM applications ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]


def update_application(app_id, status):
    with _connect() as conn:
        conn.execute("UPDATE applications SET status=? WHERE id=?", (status, app_id))


def update_notes(app_id, notes):
    with _connect() as conn:
        conn.execute("UPDATE applications SET notes=? WHERE id=?", (notes, app_id))


def delete_application(app_id):
    with _connect() as conn:
        conn.execute("DELETE FROM applications WHERE id=?", (app_id,))
