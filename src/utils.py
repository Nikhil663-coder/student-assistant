"""
utils.py – SQLite persistence layer for the Student Feedback Assistant.

Provides helpers to initialise the database, save/load feedback rows,
and export the data to CSV for further analysis.
"""

import sqlite3
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------

# Project root is two levels above this file (project/src/utils.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "feedback.db"


def _get_connection() -> sqlite3.Connection:
    """Return a connection to the feedback database."""
    # Ensure the data directory exists before connecting
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(str(DB_PATH))


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def init_db() -> None:
    """
    Create *data/feedback.db* (and the data/ directory) if they do not
    already exist, then ensure the ``feedback`` table is present.

    Schema
    ------
    id          INTEGER PRIMARY KEY AUTOINCREMENT
    text        TEXT     – original feedback text
    sentiment   TEXT     – 'positive', 'negative', or 'neutral'
    confidence  REAL     – model confidence in [0, 1]
    timestamp   TEXT     – ISO-8601 UTC timestamp
    """
    conn = _get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                text       TEXT    NOT NULL,
                sentiment  TEXT    NOT NULL,
                confidence REAL    NOT NULL,
                timestamp  TEXT    NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def save_feedback(text: str, sentiment: str, confidence: float) -> None:
    """
    Insert a single feedback record into the database.

    Parameters
    ----------
    text        : Raw or cleaned feedback string.
    sentiment   : Predicted sentiment label.
    confidence  : Model confidence score (0–1).
    """
    # Initialise DB in case it doesn't exist yet
    init_db()

    timestamp = datetime.now(timezone.utc).isoformat()

    conn = _get_connection()
    try:
        conn.execute(
            "INSERT INTO feedback (text, sentiment, confidence, timestamp) VALUES (?, ?, ?, ?)",
            (text, sentiment, float(confidence), timestamp),
        )
        conn.commit()
    finally:
        conn.close()


def load_feedback_db() -> pd.DataFrame:
    """
    Return all rows from the feedback table as a :class:`pandas.DataFrame`.

    Columns: id, text, sentiment, confidence, timestamp.
    Returns an empty DataFrame with those columns if the table is empty or
    the database does not exist yet.
    """
    empty = pd.DataFrame(columns=["id", "text", "sentiment", "confidence", "timestamp"])

    if not DB_PATH.exists():
        return empty

    conn = _get_connection()
    try:
        df = pd.read_sql_query("SELECT * FROM feedback ORDER BY id", conn)
    except Exception:
        df = empty
    finally:
        conn.close()

    return df


def export_to_csv(df: pd.DataFrame, path: str) -> None:
    """
    Save *df* to a CSV file at *path*.

    The parent directory is created automatically if it doesn't exist.

    Parameters
    ----------
    df   : DataFrame to export.
    path : Destination file path (string or Path-like).
    """
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(dest, index=False)


# ---------------------------------------------------------------------------
# Quick self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("Initialising database …")
    init_db()
    print(f"  DB path: {DB_PATH}")

    print("Saving sample rows …")
    save_feedback("The library hours are very convenient.", "positive", 0.92)
    save_feedback("Fee portal keeps crashing.", "negative", 0.87)
    save_feedback("Attendance system is okay.", "neutral", 0.65)

    df = load_feedback_db()
    print(f"  Loaded {len(df)} rows from DB.")
    print(df.to_string(index=False))

    csv_path = DATA_DIR / "feedback_export_test.csv"
    export_to_csv(df, str(csv_path))
    print(f"  Exported to {csv_path}")
