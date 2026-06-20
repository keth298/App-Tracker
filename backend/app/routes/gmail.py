from fastapi import APIRouter, Depends
from sqlmodel import Session
from ..db import get_session
from ..services.gmail import sync_gmail_status

router = APIRouter(prefix="/gmail", tags=["gmail"])


@router.post("/sync")
async def sync(session: Session = Depends(get_session)):
    updated = await sync_gmail_status(session)
    return {"updated": updated}
