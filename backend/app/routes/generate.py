from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select
from ..db import get_session
from ..models import Application, Profile
from ..services.generate import generate_cover_letter, generate_answer
from ..services.retrieve import find_similar_answers

router = APIRouter(prefix="/generate", tags=["generate"])


class CoverLetterRequest(BaseModel):
    application_id: int


class AnswerRequest(BaseModel):
    application_id: int
    question: str
    prompt_type: str = "general"


@router.post("/cover-letter")
async def cover_letter(req: CoverLetterRequest, session: Session = Depends(get_session)):
    app = session.get(Application, req.application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    profile = session.exec(select(Profile)).first()
    similar = find_similar_answers("cover letter", session, top_k=3)
    text = await generate_cover_letter(app, profile, similar)
    return {"text": text}


@router.post("/answer")
async def answer(req: AnswerRequest, session: Session = Depends(get_session)):
    app = session.get(Application, req.application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    profile = session.exec(select(Profile)).first()
    similar = find_similar_answers(req.question, session, top_k=3)
    text = await generate_answer(req.question, app, profile, similar)
    return {"text": text}
