from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends
from pydantic import BaseModel
from sqlmodel import Session
from ..db import get_session
from ..services.scrape.greenhouse import scrape_greenhouse
from ..services.scrape.lever import scrape_lever
from ..services.scrape.ashby import scrape_ashby
from ..services.scrape.github_lists import scrape_github_lists
from ..services.score import score_application

router = APIRouter(prefix="/scrape", tags=["scrape"])


class ScrapeRequest(BaseModel):
    url: str
    source: Optional[str] = None


class BulkScrapeRequest(BaseModel):
    sources: List[str] = ["github"]


@router.post("/posting")
async def scrape_posting(req: ScrapeRequest, session: Session = Depends(get_session)):
    url = req.url.lower()
    if "greenhouse.io" in url or "boards.greenhouse" in url:
        result = await scrape_greenhouse(req.url, session)
    elif "lever.co" in url:
        result = await scrape_lever(req.url, session)
    elif "ashbyhq.com" in url or "jobs.ashbyhq" in url:
        result = await scrape_ashby(req.url, session)
    else:
        return {"error": "Unsupported board. Supported: Greenhouse, Lever, Ashby"}
    return result


@router.post("/bulk")
async def bulk_scrape(
    req: BulkScrapeRequest,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
):
    background_tasks.add_task(_run_bulk, req.sources, session)
    return {"status": "started", "sources": req.sources}


async def _run_bulk(sources: List[str], session: Session):
    if "github" in sources:
        await scrape_github_lists(session)


@router.post("/score/{app_id}")
async def score_app(app_id: int, session: Session = Depends(get_session)):
    result = await score_application(app_id, session)
    return result
