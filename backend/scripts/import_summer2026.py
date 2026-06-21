"""One-time import of the Summer 2026 'Real Sheet' into tracker.db. Read-only on the xlsx."""
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.terms import detect_term  # noqa: E402

XLSX = Path.home() / "Downloads" / "Frosh Summer 2026.xlsx"
DB = Path(__file__).resolve().parents[1] / "tracker.db"
SHEET = "Real Sheet"

STATUS_MAP = {
    "waiting": "applied",
    "rejected": "rejected",
    "oa": "oa",
    "first round": "interview",
    "final round": "interview",
    "accepted": "offer",
}


def main() -> None:
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    ws = wb[SHEET]
    rows = list(ws.iter_rows(values_only=True))[1:]  # skip header

    con = sqlite3.connect(DB)
    now = datetime.now(timezone.utc).isoformat()
    inserted = 0
    unmapped = set()

    for r in rows:
        company, role, date_applied, status, jtype, sheet_notes = (
            r[0], r[1], r[2], r[3], r[4], r[5]
        )
        if not company or not role:
            continue
        company = str(company).lstrip("/").replace("​", "").strip()
        role = str(role).strip()

        skey = (status or "").strip().lower()
        mapped = STATUS_MAP.get(skey)
        if mapped is None:
            unmapped.add(status)
            mapped = "applied"

        da = date_applied.date().isoformat() if isinstance(date_applied, datetime) else (
            str(date_applied) if date_applied else None
        )

        note_bits = []
        if jtype:
            note_bits.append(f"Type: {str(jtype).strip()}")
        if sheet_notes:
            note_bits.append(str(sheet_notes).strip())
        notes = " · ".join(note_bits) or None

        term = detect_term(f"{role} {notes or ''}", default="Summer 2026")

        con.execute(
            "INSERT INTO application (company, role, status, source, comp, date_saved, "
            "date_applied, notes, term) VALUES (?,?,?,?,?,?,?,?,?)",
            (company, role, mapped, "spreadsheet", None, now, da, notes, term),
        )
        inserted += 1

    con.commit()
    print(f"inserted {inserted} applications")
    if unmapped:
        print("unmapped statuses (defaulted to applied):", unmapped)
    print("--- term breakdown ---")
    for term, count in con.execute(
        "SELECT term, COUNT(*) FROM application GROUP BY term ORDER BY 2 DESC"
    ):
        print(f"  {term}: {count}")
    print("--- status breakdown (Summer 2026) ---")
    for status, count in con.execute(
        "SELECT status, COUNT(*) FROM application WHERE term = 'Summer 2026' "
        "GROUP BY status ORDER BY 2 DESC"
    ):
        print(f"  {status}: {count}")
    con.close()


if __name__ == "__main__":
    main()
