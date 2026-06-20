import httpx
from selectolax.parser import HTMLParser
from sqlmodel import Session, select
from ...models import Application, StatusEnum
from datetime import datetime


async def scrape_greenhouse(url: str, session: Session) -> dict:
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()

    tree = HTMLParser(resp.text)

    title_el = tree.css_first("h1.app-title") or tree.css_first("h1")
    title = title_el.text(strip=True) if title_el else "Unknown Role"

    company_el = tree.css_first(".company-name") or tree.css_first("[class*='company']")
    company = company_el.text(strip=True) if company_el else _extract_company_from_url(url)

    location_el = tree.css_first(".location") or tree.css_first("[class*='location']")
    location = location_el.text(strip=True) if location_el else None

    desc_el = tree.css_first("#content") or tree.css_first(".content") or tree.css_first("[class*='description']")
    description = desc_el.text(strip=True)[:5000] if desc_el else None

    existing = session.exec(
        select(Application).where(Application.posting_url == url)
    ).first()

    if existing:
        return {"status": "exists", "application": existing}

    app = Application(
        company=company,
        role=title,
        status=StatusEnum.saved,
        source="greenhouse",
        posting_url=url,
        location=location,
        job_description=description,
        date_saved=datetime.utcnow(),
    )
    session.add(app)
    session.commit()
    session.refresh(app)
    return {"status": "saved", "application": app}


def _extract_company_from_url(url: str) -> str:
    parts = url.replace("https://", "").replace("http://", "").split("/")
    for part in parts:
        if "greenhouse" not in part and part:
            return part.replace("-", " ").title()
    return "Unknown"
