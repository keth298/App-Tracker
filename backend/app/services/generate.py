from typing import List, Optional
from ..models import Application, Profile, PastAnswer
from .llm import get_llm

VOICE_RULES = """
Writing voice rules (enforce strictly):
- Direct and active. Short sentences. Spartan and informative.
- No em dashes. No semicolons. Standard punctuation only.
- Omit academic year and graduation framing unless asked.
- Humanized prose. No AI-sounding phrasing, no filler.
- Lead with systems-thinking, the C#/.NET data rights platform at Moog, and the research pipeline work. For defense roles, surface ROTC and the active Secret clearance.
- Banned words, never use: can, may, just, that, very, really, literally, actually, certainly, probably, basically, could, maybe, delve, embark, enlightening, esteemed, shed light, craft, crafting, imagine, realm, game-changer, illuminate, unlock, discover, pivotal, skyrocket, abyss, navigating, landscape, testament, furthermore, harness, exciting, groundbreaking, cutting-edge, remarkable, boost, powerful, ever-evolving.
- No clichés. No setup phrases like "in conclusion" or "in summary".
"""


def _profile_block(profile: Optional[Profile]) -> str:
    if not profile:
        return ""
    parts = []
    if profile.name:
        parts.append(f"Name: {profile.name}")
    if profile.education:
        parts.append(f"Education: {profile.education}")
    if profile.experience:
        parts.append(f"Experience: {profile.experience}")
    if profile.skills:
        parts.append(f"Skills: {profile.skills}")
    if profile.clearance:
        parts.append(f"Clearance: {profile.clearance}")
    if profile.rotc:
        parts.append("ROTC: Yes")
    return "\n".join(parts)


def _similar_block(similar: List[PastAnswer]) -> str:
    if not similar:
        return ""
    lines = ["Past writing samples for voice reference:"]
    for pa in similar:
        lines.append(f"Q: {pa.question}\nA: {pa.answer_text}")
    return "\n\n".join(lines)


async def generate_cover_letter(
    app: Application,
    profile: Optional[Profile],
    similar: List[PastAnswer],
) -> str:
    llm = get_llm()
    system = f"""{VOICE_RULES}

You are writing a cover letter for Ethan. Write in first person. Three short paragraphs max. No header, no address block, no date. Start directly with the opening sentence.

{_profile_block(profile)}

{_similar_block(similar)}"""

    user = f"""Write a cover letter for this position:
Company: {app.company}
Role: {app.role}
Location: {app.location or "Not specified"}
Compensation: {app.comp or "Not specified"}
Job Description: {app.job_description or "Not provided"}"""

    return await llm.complete(system, user)


async def generate_answer(
    question: str,
    app: Application,
    profile: Optional[Profile],
    similar: List[PastAnswer],
) -> str:
    llm = get_llm()
    system = f"""{VOICE_RULES}

You are answering an application question for Ethan. Write in first person. Be direct. 2-4 sentences unless the question demands more.

{_profile_block(profile)}

{_similar_block(similar)}"""

    user = f"""Answer this application question:
"{question}"

Company: {app.company}
Role: {app.role}
Job Description: {app.job_description or "Not provided"}"""

    return await llm.complete(system, user)
