
import sqlite3
from datetime import datetime

DB_NAME = "eda_history.db"


def create_database():
    """Create database and analysis history table."""

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            total_rows INTEGER,
            total_columns INTEGER,
            missing_values INTEGER,
            duplicate_rows INTEGER,
            analysis_date TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_analysis(filename, rows, columns, missing, duplicates):
    """Save dataset analysis details."""

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO analysis_history (
            filename,
            total_rows,
            total_columns,
            missing_values,
            duplicate_rows,
            analysis_date
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        filename,
        rows,
        columns,
        missing,
        duplicates,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


def get_analysis_history():
    """Retrieve previous analysis records."""

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM analysis_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records
