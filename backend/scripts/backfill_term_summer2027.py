"""Set term on existing rows: detect from role text, default Summer 2027. Only fills NULLs."""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.terms import detect_term  # noqa: E402

DB = Path(__file__).resolve().parents[1] / "tracker.db"


def main() -> None:
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT id, role, notes FROM application WHERE term IS NULL OR term = ''"
    ).fetchall()
    for app_id, role, notes in rows:
        text = " ".join(p for p in [role, notes] if p)
        term = detect_term(text, default="Summer 2027")
        con.execute("UPDATE application SET term = ? WHERE id = ?", (term, app_id))
    con.commit()
    print(f"backfilled {len(rows)} rows")
    for term, count in con.execute(
        "SELECT term, COUNT(*) FROM application GROUP BY term ORDER BY 2 DESC"
    ):
        print(f"  {term}: {count}")
    con.close()


if __name__ == "__main__":
    main()
