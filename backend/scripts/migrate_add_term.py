"""Add the nullable `term` column to the application table if missing. Idempotent."""
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parents[1] / "tracker.db"


def main() -> None:
    con = sqlite3.connect(DB)
    cols = [row[1] for row in con.execute("PRAGMA table_info(application)")]
    if "term" in cols:
        print("term column already present; nothing to do")
    else:
        con.execute("ALTER TABLE application ADD COLUMN term VARCHAR")
        con.commit()
        print("added term column")
    con.close()


if __name__ == "__main__":
    main()
