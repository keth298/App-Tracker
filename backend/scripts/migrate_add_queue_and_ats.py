"""Idempotent migration: add queue and ATS columns to Application and Profile tables."""
import os
import sqlite3
import sys

DB_PATH = os.environ.get("DB_PATH", "./tracker.db")

COLUMNS = [
    # (table, column, sqlite_type)
    ("application", "approval_state", "TEXT"),
    ("application", "cover_letter", "TEXT"),
    ("application", "prefilled_data", "TEXT"),
    ("application", "tailored_resume_path", "TEXT"),
    ("application", "ats_score", "INTEGER"),
    ("application", "ats_missing", "TEXT"),
    ("application", "ats_gaps", "TEXT"),
    ("profile", "experience_structured", "TEXT"),
    ("profile", "skills_list", "TEXT"),
    ("profile", "education_structured", "TEXT"),
]


def migrate(db_path: str = DB_PATH) -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    for table, column, col_type in COLUMNS:
        cur.execute(f"PRAGMA table_info({table})")
        existing = {row[1] for row in cur.fetchall()}
        if column not in existing:
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")
            print(f"  Added {table}.{column} ({col_type})")
        else:
            print(f"  Already exists: {table}.{column}")
    conn.commit()
    conn.close()
    print("Migration complete.")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else DB_PATH
    print(f"Migrating {path} ...")
    migrate(path)
