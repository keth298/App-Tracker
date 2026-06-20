from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..models import PastAnswer, PastAnswerCreate
from ..services.retrieve import embed_and_store

router = APIRouter(prefix="/past-answers", tags=["past-answers"])


@router.get("", response_model=List[PastAnswer])
def list_past_answers(session: Session = Depends(get_session)):
    return session.exec(select(PastAnswer)).all()


@router.post("", response_model=PastAnswer, status_code=201)
async def create_past_answer(
    data: PastAnswerCreate, session: Session = Depends(get_session)
):
    pa = PastAnswer.model_validate(data)
    await embed_and_store(pa, session)
    return pa


@router.delete("/{pa_id}", status_code=204)
def delete_past_answer(pa_id: int, session: Session = Depends(get_session)):
    pa = session.get(PastAnswer, pa_id)
    if not pa:
        raise HTTPException(status_code=404, detail="Not found")
    session.delete(pa)
    session.commit()
