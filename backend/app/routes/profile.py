from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from ..db import get_session
from ..models import Profile, ProfileUpdate

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get("", response_model=Profile)
def get_profile(session: Session = Depends(get_session)):
    profile = session.exec(select(Profile)).first()
    if not profile:
        profile = Profile()
        session.add(profile)
        session.commit()
        session.refresh(profile)
    return profile


@router.patch("", response_model=Profile)
def update_profile(data: ProfileUpdate, session: Session = Depends(get_session)):
    profile = session.exec(select(Profile)).first()
    if not profile:
        profile = Profile()
        session.add(profile)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    session.add(profile)
    session.commit()
    session.refresh(profile)
    return profile
