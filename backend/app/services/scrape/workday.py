from playwright.async_api import async_playwright
from sqlmodel import Session, select
from ...models import Application, StatusEnum
from datetime import datetime


async def scrape_workday(url: str, session: Session) -> dict:
    async with async_playwright() as p:
        # Use context manager so the browser is always closed, even on exception
        async with await p.chromium.launch(headless=True) as browser:
            page = await browser.new_page()
            await page.goto(url, wait_until="networkidle", timeout=30000)

            title = await page.title()

            try:
                title_el = await page.query_selector("h1")
                if title_el:
                    title = await title_el.inner_text()
            except Exception:
                pass

            location = None
            try:
                loc_el = await page.query_selector("[data-automation-id='locations']")
                if loc_el:
                    location = await loc_el.inner_text()
            except Exception:
                pass

            description = None
            try:
                desc_el = await page.query_selector("[data-automation-id='jobPostingDescription']")
                if desc_el:
                    description = (await desc_el.inner_text())[:5000]
            except Exception:
                pass

    existing = session.exec(
        select(Application).where(Application.posting_url == url)
    ).first()
    if existing:
        return {"status": "exists", "application": existing}

    company = _extract_company(url)
    app = Application(
        company=company,
        role=title.strip(),
        status=StatusEnum.saved,
        source="workday",
        posting_url=url,
        location=location,
        job_description=description,
        date_saved=datetime.utcnow(),
    )
    session.add(app)
    session.commit()
    session.refresh(app)
    return {"status": "saved", "application": app}


def _extract_company(url: str) -> str:
    try:
        host = url.split("/")[2]
        parts = host.split(".")
        return parts[0].replace("-", " ").title()
    except Exception:
        return "Unknown"
