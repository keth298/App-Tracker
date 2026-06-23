#!/usr/bin/env python3
"""Idempotent migration: add grad_year, resume_content to application; default_grad_year to profile."""
import sqlite3
import sys


def col_exists(cur, table, col):
    cur.execute(f"PRAGMA table_info({table})")
    return any(row[1] == col for row in cur.fetchall())


def main(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    migrations = [
        ("application", "grad_year", "INTEGER"),
        ("application", "resume_content", "TEXT"),
        ("profile", "default_grad_year", "INTEGER"),
    ]

    for table, col, type_ in migrations:
        if not col_exists(cur, table, col):
            cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {type_}")
            print(f"Added {table}.{col}")
        else:
            print(f"Skip {table}.{col} (exists)")

    conn.commit()
    conn.close()
    print("Migration complete.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python migrate_add_grad_year_and_resume_content.py <db_path>")
        sys.exit(1)
    main(sys.argv[1])
