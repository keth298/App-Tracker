import httpx
from selectolax.parser import HTMLParser
from sqlmodel import Session, select
from ...models import Application, StatusEnum
from datetime import datetime


async def scrape_lever(url: str, session: Session) -> dict:
    async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()

    tree = HTMLParser(resp.text)

    title_el = tree.css_first(".posting-headline h2") or tree.css_first("h2")
    title = title_el.text(strip=True) if title_el else "Unknown Role"

    company_el = tree.css_first(".main-header-logo img")
    company = company_el.attributes.get("alt", "") if company_el else _extract_company_from_url(url)
    if not company:
        company = _extract_company_from_url(url)

    location_el = tree.css_first(".sort-by-time.posting-category")
    location = location_el.text(strip=True) if location_el else None

    desc_el = tree.css_first(".content") or tree.css_first("[class*='description']")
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
        source="lever",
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
    try:
        host = url.split("/")[2]
        sub = host.split(".")[0]
        return sub.replace("-", " ").title() if sub != "jobs" else "Unknown"
    except Exception:
        return "Unknown"
