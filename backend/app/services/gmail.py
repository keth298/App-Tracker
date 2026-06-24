import os
import re
from typing import List, Optional
from sqlmodel import Session, select
from ..models import Application, StatusEnum
from ..config import settings


STATUS_PATTERNS = {
    StatusEnum.rejected: [
        r"unfortunately", r"not moving forward", r"we will not", r"not selected",
        r"decided to move", r"other candidates", r"regret to inform",
    ],
    StatusEnum.interview: [
        r"interview", r"schedule a call", r"meet with", r"speak with you",
        r"phone screen", r"video call",
    ],
    StatusEnum.oa: [
        r"online assessment", r"coding challenge", r"hackerrank", r"codility",
        r"technical assessment", r"take-home",
    ],
    StatusEnum.offer: [
        r"offer", r"congratulations", r"pleased to offer", r"join our team",
    ],
}


async def sync_gmail_status(session: Session) -> int:
    try:
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from google.auth.transport.requests import Request
    except ImportError:
        return 0

    SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
    creds = None

    if os.path.exists(settings.gmail_token_file):
        creds = Credentials.from_authorized_user_file(settings.gmail_token_file, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(settings.gmail_credentials_file):
                return 0
            flow = InstalledAppFlow.from_client_secrets_file(
                settings.gmail_credentials_file, SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(settings.gmail_token_file, "w") as f:
            f.write(creds.to_json())

    service = build("gmail", "v1", credentials=creds)
    applications = session.exec(select(Application)).all()
    updated = 0

    for app in applications:
        if app.status in (StatusEnum.offer, StatusEnum.rejected):
            continue
        try:
            query = f"from:{app.company.lower().replace(' ', '')} OR subject:{app.company}"
            results = service.users().messages().list(userId="me", q=query, maxResults=10).execute()
            messages = results.get("messages", [])

            for msg_ref in messages:
                msg = service.users().messages().get(userId="me", id=msg_ref["id"], format="full").execute()
                body = _extract_body(msg)
                new_status = _detect_status(body)
                if new_status and _status_priority(new_status) > _status_priority(app.status):
                    app.status = new_status
                    session.add(app)
                    updated += 1
                    break
        except Exception:
            continue

    session.commit()
    return updated


def _extract_body(msg: dict) -> str:
    import base64
    payload = msg.get("payload", {})
    parts = payload.get("parts", [])
    if not parts:
        data = payload.get("body", {}).get("data", "")
        return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore") if data else ""
    for part in parts:
        if part.get("mimeType") == "text/plain":
            data = part.get("body", {}).get("data", "")
            return base64.urlsafe_b64decode(data + "==").decode("utf-8", errors="ignore") if data else ""
    return ""


def _detect_status(body: str) -> Optional[StatusEnum]:
    body_lower = body.lower()
    for status, patterns in STATUS_PATTERNS.items():
        for pattern in patterns:
            if re.search(pattern, body_lower):
                return status
    return None


def _status_priority(status: StatusEnum) -> int:
    order = {
        StatusEnum.saved: 0,
        StatusEnum.applied: 1,
        StatusEnum.oa: 2,
        StatusEnum.interview: 3,
        StatusEnum.offer: 4,
        StatusEnum.rejected: 5,
    }
    return order.get(status, 0)
