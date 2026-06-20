from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlmodel import Session, select
from .db import engine
from .models import Application, StatusEnum
from datetime import date, timedelta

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


def start_scheduler():
    scheduler.add_job(_check_deadlines, "interval", hours=12, id="deadline_check")
    scheduler.add_job(_check_followups, "interval", hours=24, id="followup_check")
    scheduler.start()


def stop_scheduler():
    scheduler.shutdown()
