import json
import logging
from datetime import date, timedelta

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlmodel import Session, select

from .config import settings
from .db import engine
from .models import Application, StatusEnum

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


def _check_deadlines():
    today = date.today()
    soon = today + timedelta(days=3)
    with Session(engine) as session:
        apps = session.exec(
            select(Application).where(
                Application.deadline != None,
                Application.deadline >= today,
                Application.deadline <= soon,
                Application.status == StatusEnum.saved,
            )
        ).all()
        if apps:
            print(f"[Scheduler] Deadline alert: {len(apps)} application(s) due within 3 days")
            for app in apps:
                print(f"  - {app.company} | {app.role} | due {app.deadline}")


def _check_followups():
    today = date.today()
    week_ago = today - timedelta(days=7)
    with Session(engine) as session:
        apps = session.exec(
            select(Application).where(
                Application.status == StatusEnum.applied,
                Application.date_applied != None,
                Application.date_applied <= week_ago,
            )
        ).all()
        if apps:
            print(f"[Scheduler] Follow-up nudge: {len(apps)} application(s) applied 7+ days ago with no update")


async def _process_new_qualifiers():
    from .services.ats.optimize import build_tailored_resume
    from .services.ats.extract import fetch_jd_text
    from .services.generate import generate_cover_letter
    from .services.retrieve import find_similar_answers
    from .models import Profile

    with Session(engine) as session:
        profile = session.exec(select(Profile)).first()
        if not profile:
            logger.warning("[scheduler] No Profile found. Skipping qualifier processing.")
            return

        rows = session.exec(
            select(Application)
            .where(Application.approval_state == None)
            .where(Application.tailored_resume_path == None)
            .limit(10)
        ).all()

        processed = 0
        for row in rows:
            role_lower = (row.role or "").lower()
            if not any(kw in role_lower for kw in settings.notify_keywords):
                continue

            try:
                jd_text = row.job_description or ""
                if not jd_text and row.posting_url:
                    jd_text = await fetch_jd_text(row.posting_url)

                result = await build_tailored_resume(profile, jd_text)

                similar = find_similar_answers(row.role or "", session)
                cover_letter = await generate_cover_letter(row, profile, similar)

                prefilled = json.dumps({
                    "name": profile.name,
                    "email": profile.email or "",
                    "phone": profile.phone or "",
                    "linkedin": profile.linkedin or "",
                    "github": profile.github or "",
                })

                row.cover_letter = cover_letter
                row.prefilled_data = prefilled
                row.tailored_resume_path = result["file_path"]
                row.resume_content = json.dumps(result["content"])
                row.ats_score = result["score"]
                row.ats_missing = json.dumps(result["missing"])
                row.ats_gaps = json.dumps(result["gaps"])
                row.approval_state = "queued_manual"
                session.add(row)
                processed += 1
                logger.info(f"[scheduler] Processed: {row.company} | {row.role} | score={result['score']}")
            except Exception as e:
                logger.error(f"[scheduler] Failed to process {row.company} | {row.role}: {e}")

        session.commit()
        logger.info(f"[scheduler] _process_new_qualifiers complete: {processed} processed")


def start_scheduler():
    scheduler.add_job(_check_deadlines, "interval", hours=12, id="deadline_check")
    scheduler.add_job(_check_followups, "interval", hours=24, id="followup_check")
    scheduler.add_job(_process_new_qualifiers, "interval", hours=6, id="qualifier_check")
    scheduler.start()


def stop_scheduler():
    scheduler.shutdown()
