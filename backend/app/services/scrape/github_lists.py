import httpx
from selectolax.parser import HTMLParser
from sqlmodel import Session, select
from ...models import Application, StatusEnum
from datetime import datetime

GITHUB_SOURCES = [
    {
        "name": "Pitt CSC Summer 2025",
        "url": "https://github.com/pittcsc/Summer2025-Internships/blob/dev/README.md",
        "raw_url": "https://raw.githubusercontent.com/pittcsc/Summer2025-Internships/dev/README.md",
    },
    {
        "name": "Simplify Summer 2025",
        "url": "https://github.com/SimplifyJobs/Summer2025-Internships/blob/dev/README.md",
        "raw_url": "https://raw.githubusercontent.com/SimplifyJobs/Summer2025-Internships/dev/README.md",
    },
]


async def scrape_github_lists(session: Session) -> dict:
    saved = 0
    skipped = 0

    for source in GITHUB_SOURCES:
        try:
            entries = await _fetch_and_parse(source["raw_url"], source["name"])
            for entry in entries:
                existing = session.exec(
                    select(Application).where(
                        Application.company == entry["company"],
                        Application.role == entry["role"],
                    )
                ).first()
                if existing:
                    skipped += 1
                    continue
                app = Application(
                    company=entry["company"],
                    role=entry["role"],
                    status=StatusEnum.saved,
                    source=source["name"],
                    posting_url=entry.get("url"),
                    location=entry.get("location"),
                    date_saved=datetime.utcnow(),
                )
                session.add(app)
                saved += 1
            session.commit()
        except Exception as e:
            print(f"Error scraping {source['name']}: {e}")

    return {"saved": saved, "skipped": skipped}


async def _fetch_and_parse(raw_url: str, source_name: str) -> list:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(raw_url)
        resp.raise_for_status()

    entries = []
    lines = resp.text.split("\n")
    in_table = False

    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            if in_table:
                break
            continue
        in_table = True
        if "---" in line:
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]
        if len(cells) < 3:
            continue
        company_raw = cells[0]
        role_raw = cells[1]
        location_raw = cells[2] if len(cells) > 2 else None
        url_raw = cells[3] if len(cells) > 3 else None

        company = _strip_md(company_raw)
        role = _strip_md(role_raw)
        if not company or not role or company.lower() in ("company", ""):
            continue

        url = _extract_url(url_raw or role_raw)
        entries.append({
            "company": company,
            "role": role,
            "location": _strip_md(location_raw) if location_raw else None,
            "url": url,
        })

    return entries


def _strip_md(text: str) -> str:
    import re
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    return text.strip()


def _extract_url(text: str) -> str:
    import re
    m = re.search(r"\(https?://[^\)]+\)", text)
    if m:
        return m.group(0)[1:-1]
    m = re.search(r"https?://\S+", text)
    return m.group(0) if m else None
