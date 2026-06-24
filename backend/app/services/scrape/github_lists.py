from datetime import datetime

from sqlmodel import Session, select

from ...models import Application, StatusEnum
from .sources import fetch_source, load_sources


async def scrape_all_sources(session: Session) -> dict:
    saved = 0
    skipped = 0
    for source in load_sources():
        try:
            entries = await fetch_source(source)
            for entry in entries:
                url = entry.get("url") or None
                existing = session.exec(
                    select(Application).where(
                        Application.company == entry["company"],
                        Application.role == entry["role"],
                        Application.posting_url == url,
                    )
                ).first()
                if existing:
                    skipped += 1
                    continue
                app = Application(
                    company=entry["company"],
                    role=entry["role"],
                    status=StatusEnum.saved,
                    source=entry["source"],
                    posting_url=url,
                    location=entry.get("location"),
                    date_saved=datetime.utcnow(),
                )
                session.add(app)
                saved += 1
            session.commit()
        except Exception as e:
            print(f"[scrape] Error scraping {source['name']}: {e}")
    return {"saved": saved, "skipped": skipped}


# Backward-compat alias
scrape_github_lists = scrape_all_sources
