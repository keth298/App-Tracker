from sqlmodel import Session, select
from ..models import Application, Profile
from .llm import get_llm


SCORE_SYSTEM = """You are evaluating fit between a candidate profile and a job posting.
Return a JSON object with a single key "score" whose value is a float between 0.0 and 1.0.
Consider: skills match, role level, location/remote, compensation expectations.
Return only valid JSON, nothing else."""


async def score_application(app_id: int, session: Session) -> dict:
    app = session.get(Application, app_id)
    if not app:
        return {"error": "Application not found"}

    profile = session.exec(select(Profile)).first()
    profile_text = ""
    if profile:
        parts = []
        if profile.skills:
            parts.append(f"Skills: {profile.skills}")
        if profile.experience:
            parts.append(f"Experience: {profile.experience}")
        profile_text = "\n".join(parts)

    llm = get_llm()
    user = f"""Profile:
{profile_text}

Job Posting:
Company: {app.company}
Role: {app.role}
Location: {app.location or 'Not specified'}
Compensation: {app.comp or 'Not specified'}
Description: {app.job_description or 'Not provided'}"""

    try:
        import json
        result = await llm.complete(SCORE_SYSTEM, user)
        parsed = json.loads(result.strip())
        score = float(parsed.get("score", 0.5))
        score = max(0.0, min(1.0, score))
        app.fit_score = score
        session.add(app)
        session.commit()
        return {"score": score, "application_id": app_id}
    except Exception as e:
        return {"error": str(e), "application_id": app_id}
