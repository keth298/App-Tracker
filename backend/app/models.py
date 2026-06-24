from datetime import date, datetime
from enum import Enum
from typing import Optional
from sqlmodel import Field, SQLModel


class StatusEnum(str, Enum):
    saved = "saved"
    applied = "applied"
    oa = "oa"
    interview = "interview"
    offer = "offer"
    rejected = "rejected"


class Application(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    company: str
    role: str
    status: StatusEnum = StatusEnum.saved
    source: Optional[str] = None
    posting_url: Optional[str] = None
    location: Optional[str] = None
    comp: Optional[str] = None
    date_saved: datetime = Field(default_factory=datetime.utcnow)
    date_applied: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None
    job_description: Optional[str] = None
    fit_score: Optional[float] = None
    term: Optional[str] = None
    # ATS / queue fields
    approval_state: Optional[str] = None
    cover_letter: Optional[str] = None
    prefilled_data: Optional[str] = None
    tailored_resume_path: Optional[str] = None
    ats_score: Optional[int] = None
    ats_missing: Optional[str] = None
    ats_gaps: Optional[str] = None
    resume_content: Optional[str] = None
    grad_year: Optional[int] = None


class ApplicationCreate(SQLModel):
    company: str
    role: str
    status: StatusEnum = StatusEnum.saved
    source: Optional[str] = None
    posting_url: Optional[str] = None
    location: Optional[str] = None
    comp: Optional[str] = None
    date_applied: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None
    job_description: Optional[str] = None
    term: Optional[str] = None


class ApplicationUpdate(SQLModel):
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[StatusEnum] = None
    source: Optional[str] = None
    posting_url: Optional[str] = None
    location: Optional[str] = None
    comp: Optional[str] = None
    date_applied: Optional[date] = None
    deadline: Optional[date] = None
    notes: Optional[str] = None
    job_description: Optional[str] = None
    fit_score: Optional[float] = None
    term: Optional[str] = None
    approval_state: Optional[str] = None
    cover_letter: Optional[str] = None
    prefilled_data: Optional[str] = None
    tailored_resume_path: Optional[str] = None
    ats_score: Optional[int] = None
    ats_missing: Optional[str] = None
    ats_gaps: Optional[str] = None
    resume_content: Optional[str] = None
    grad_year: Optional[int] = None


class Profile(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = "Ethan"
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    skills: Optional[str] = None
    clearance: Optional[str] = None
    rotc: Optional[bool] = None
    # Structured fields for resume tailoring
    experience_structured: Optional[str] = None
    skills_list: Optional[str] = None
    education_structured: Optional[str] = None
    default_grad_year: Optional[int] = None


class ProfileUpdate(SQLModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
    education: Optional[str] = None
    experience: Optional[str] = None
    skills: Optional[str] = None
    clearance: Optional[str] = None
    rotc: Optional[bool] = None
    experience_structured: Optional[str] = None
    skills_list: Optional[str] = None
    education_structured: Optional[str] = None
    default_grad_year: Optional[int] = None


class PastAnswer(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    prompt_type: Optional[str] = None
    question: str
    answer_text: str
    source_company: Optional[str] = None
    embedding: Optional[bytes] = None


class PastAnswerCreate(SQLModel):
    prompt_type: Optional[str] = None
    question: str
    answer_text: str
    source_company: Optional[str] = None


class Company(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    board_type: Optional[str] = None
    careers_url: Optional[str] = None
