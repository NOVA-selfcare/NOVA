
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "nova.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mood TEXT NOT NULL,
    reflection TEXT NOT NULL,
    created_at TEXT NOT NULL,
    entry_type TEXT DEFAULT 'journal'
)
    """)

    # Add AI result columns to existing databases safely
    cursor.execute("PRAGMA table_info(mood_entries)")
    columns = [column[1] for column in cursor.fetchall()]

    if "emotion" not in columns:
        cursor.execute(
            "ALTER TABLE mood_entries ADD COLUMN emotion TEXT"
        )

    if "emotion_score" not in columns:
        cursor.execute(
            "ALTER TABLE mood_entries ADD COLUMN emotion_score REAL"
        )

    if "sentiment" not in columns:
        cursor.execute(
            "ALTER TABLE mood_entries ADD COLUMN sentiment TEXT"
        )

    if "sentiment_score" not in columns:
        cursor.execute(
            "ALTER TABLE mood_entries ADD COLUMN sentiment_score REAL"
        )
    if "entry_type" not in columns:
        cursor.execute(
            "ALTER TABLE mood_entries ADD COLUMN entry_type TEXT DEFAULT 'journal'"
        )

    connection.commit()
    connection.close()


def save_entry(mood, reflection, emotion=None,
               emotion_score=None, sentiment=None,
               sentiment_score=None, entry_type="journal"):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO mood_entries (
            mood,
            reflection,
            created_at,
            emotion,
            emotion_score,
            sentiment,
            sentiment_score,
            entry_type
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        mood,
        reflection,
        datetime.now(timezone.utc).isoformat(),
        emotion,
        emotion_score,
        sentiment,
        sentiment_score,
        entry_type
    ))

    connection.commit()
    connection.close()


def get_recent_entries(limit=10):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            mood,
            reflection,
            created_at,
            emotion,
            emotion_score,
            sentiment,
            sentiment_score,
            entry_type
        FROM mood_entries
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    entries = cursor.fetchall()
    connection.close()

    return entries

def get_all_entries():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            mood,
            reflection,
            created_at,
            emotion,
            emotion_score,
            sentiment,
            sentiment_score,
            entry_type
        FROM mood_entries
        ORDER BY created_at ASC
    """)

    entries = cursor.fetchall()
    connection.close()

    return entries
