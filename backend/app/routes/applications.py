from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..models import Application, ApplicationCreate, ApplicationUpdate, StatusEnum

router = APIRouter(prefix="/applications", tags=["applications"])


@router.get("", response_model=List[Application])
def list_applications(
    status: Optional[StatusEnum] = None,
    company: Optional[str] = None,
    term: Optional[str] = None,
    session: Session = Depends(get_session),
):
    q = select(Application)
    if status:
        q = q.where(Application.status == status)
    if company:
        q = q.where(Application.company.ilike(f"%{company}%"))
    if term:
        q = q.where(Application.term == term)
    return session.exec(q.order_by(Application.date_saved.desc())).all()


@router.post("", response_model=Application, status_code=201)
def create_application(app: ApplicationCreate, session: Session = Depends(get_session)):
    db_app = Application.model_validate(app)
    session.add(db_app)
    session.commit()
    session.refresh(db_app)
    return db_app


@router.get("/{app_id}", response_model=Application)
def get_application(app_id: int, session: Session = Depends(get_session)):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.patch("/{app_id}", response_model=Application)
def update_application(
    app_id: int, data: ApplicationUpdate, session: Session = Depends(get_session)
):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(app, field, value)
    session.add(app)
    session.commit()
    session.refresh(app)
    return app


@router.delete("/{app_id}", status_code=204)
def delete_application(app_id: int, session: Session = Depends(get_session)):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    session.delete(app)
    session.commit()
