import json
import os
import re
from datetime import date as date_type
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlmodel import Session, select
from ..db import get_session
from ..models import Application, ApplicationCreate, ApplicationUpdate, Profile, StatusEnum
from ..services.submit import auto_submit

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


@router.get("/queue")
def list_queue(session: Session = Depends(get_session)):
    apps = session.exec(
        select(Application)
        .where(Application.approval_state == "queued_manual")
        .order_by(Application.date_saved.desc())
    ).all()
    return [
        {
            "id": a.id,
            "company": a.company,
            "role": a.role,
            "location": a.location,
            "posting_url": a.posting_url,
            "cover_letter": a.cover_letter,
            "prefilled_data": a.prefilled_data,
            "tailored_resume_path": a.tailored_resume_path,
            "ats_score": a.ats_score,
            "ats_gaps": a.ats_gaps,
            "ats_missing": a.ats_missing,
            "approval_state": a.approval_state,
            "grad_year": a.grad_year,
        }
        for a in apps
    ]


@router.post("/{app_id}/mark-applied", response_model=Application)
def mark_applied(app_id: int, session: Session = Depends(get_session)):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    app.status = StatusEnum.applied
    app.approval_state = "submitted"
    app.date_applied = date_type.today()
    session.add(app)
    session.commit()
    session.refresh(app)
    return app


@router.get("/{app_id}/resume")
def get_resume(
    app_id: int,
    grad_year: Optional[int] = Query(None),
    session: Session = Depends(get_session),
):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    profile = session.exec(select(Profile)).first()
    default_year = profile.default_grad_year if (profile and profile.default_grad_year) else 2028
    year = grad_year or app.grad_year or default_year

    if app.resume_content:
        content = json.loads(app.resume_content)
        edu = content.get("education", [])
        if edu and edu[0].get("end"):
            edu[0]["end"] = re.sub(r"\d{4}", str(year), edu[0]["end"])
        from ..services.ats.render import render_resume
        path = render_resume(content)
    else:
        path = app.tailored_resume_path

    if not path or not os.path.exists(path):
        # Fall back to the base PDF resume for the requested year
        base_dir = os.path.join(os.path.dirname(__file__), "..", "..", "resumes")
        base_path = os.path.join(base_dir, f"base_resume_{year}.pdf")
        if os.path.exists(base_path):
            return FileResponse(
                base_path,
                media_type="application/pdf",
                filename=f"Ethan_Kim_Resume_{year}.pdf",
            )
        raise HTTPException(status_code=404, detail="Resume file not found")

    media_type = "application/pdf" if path.endswith(".pdf") else \
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    return FileResponse(path, media_type=media_type, filename=os.path.basename(path))


@router.post("/{app_id}/submit")
async def submit_application(app_id: int, session: Session = Depends(get_session)):
    app = session.get(Application, app_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if not app.posting_url:
        raise HTTPException(status_code=400, detail="No posting URL on this application")
    if app.approval_state != "queued_manual":
        raise HTTPException(status_code=400, detail="Application is not in queued_manual state")

    result = await auto_submit(
        posting_url=app.posting_url,
        prefilled_data=app.prefilled_data,
        resume_path=app.tailored_resume_path,
    )

    if result["success"]:
        app.status = StatusEnum.applied
        app.approval_state = "submitted"
        app.date_applied = date_type.today()
        session.add(app)
        session.commit()
        session.refresh(app)
        return {"submitted": True, "board": result["board"]}

    app.approval_state = "queued_manual"
    session.add(app)
    session.commit()
    return {
        "submitted": False,
        "board": result["board"],
        "guard": result["guard"],
        "error": result["error"],
    }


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
