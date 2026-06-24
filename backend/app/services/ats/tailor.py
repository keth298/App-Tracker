import json
import re

from ..generate import VOICE_RULES
from ..llm import get_llm

_TRUTHFULNESS_RULE = """TRUTHFULNESS RULE (absolute, no exceptions):
- Use ONLY information from the Profile. Never invent experience, skills, titles, dates, or metrics.
- Tailoring selects, reorders, and rephrases real Profile content only.
- Mirror posting language only where it is accurate to the Profile.
- Required skills the Profile does not support go into "gaps" ONLY — never into skills[] or bullets[].
- No keyword stuffing."""

_ACRONYM_RULE = """ACRONYM RULE:
Spell out acronyms with the short form on first use in the summary and bullets:
"Structured Query Language (SQL)", "Application Programming Interface (API)"."""

_SYSTEM = f"""{VOICE_RULES}

{_TRUTHFULNESS_RULE}

{_ACRONYM_RULE}

OUTPUT FORMAT:
Return ONLY a valid JSON object with this exact structure. No prose. No code fences.

{{
  "summary": "...",
  "target_title": "...",
  "name": "...",
  "skills": ["..."],
  "experience": [
    {{
      "company": "...",
      "title": "...",
      "start": "MM/YYYY",
      "end": "MM/YYYY or Present",
      "bullets": ["..."]
    }}
  ],
  "education": [
    {{
      "school": "...",
      "degree": "...",
      "start": "MM/YYYY",
      "end": "MM/YYYY or Present",
      "gpa": "...",
      "coursework": "..."
    }}
  ],
  "links": {{"linkedin": "...", "github": "..."}},
  "gaps": ["..."]
}}"""


def _profile_context(profile) -> str:
    parts: dict = {"name": profile.name}
    try:
        parts["experience"] = json.loads(profile.experience_structured or "[]")
    except Exception:
        parts["experience"] = getattr(profile, "experience", "")
    try:
        parts["skills"] = json.loads(profile.skills_list or "[]")
    except Exception:
        parts["skills"] = getattr(profile, "skills", "")
    try:
        parts["education"] = json.loads(profile.education_structured or "[]")
    except Exception:
        parts["education"] = getattr(profile, "education", "")
    clearance = getattr(profile, "clearance", None)
    if clearance:
        parts["clearance"] = clearance
    rotc = getattr(profile, "rotc", None)
    if rotc:
        parts["rotc"] = True
    return json.dumps(parts, indent=2)


async def tailor_resume(profile, requirements: dict, missing: list[str]) -> dict:
    llm = get_llm()
    user = f"""PROFILE:
{_profile_context(profile)}

POSTING REQUIREMENTS:
Hard skills: {requirements.get("hard_skills", [])}
Tools: {requirements.get("tools", [])}
Titles: {requirements.get("titles", [])}
Qualifications: {requirements.get("qualifications", [])}
Responsibilities: {requirements.get("responsibilities", [])}
Nice to have: {requirements.get("nice_to_have", [])}

MISSING TERMS FROM PREVIOUS ITERATION (place in bullets and skills ONLY where the Profile supports them):
{missing}

Instructions:
1. Select the most relevant experience entries from the Profile for this posting.
2. Rephrase bullets to use posting terminology ONLY where accurate to the Profile. Keep every metric true.
3. Place each matched skill in both skills[] AND a relevant work bullet where the Profile supports it.
4. Any required skill NOT in the Profile goes in gaps[] only. Do not add it to skills[] or bullets[].
5. Write summary and target_title using posting language. Do not claim a title not held.
6. Return the JSON object only."""

    try:
        raw = await llm.complete(_SYSTEM, user)
        raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
        raw = re.sub(r"\n?```$", "", raw.strip())
        content = json.loads(raw)
        # Ensure all expected keys exist
        content.setdefault("summary", "")
        content.setdefault("target_title", "")
        content.setdefault("name", profile.name or "")
        content.setdefault("skills", [])
        content.setdefault("experience", [])
        content.setdefault("education", [])
        content.setdefault("links", {})
        content.setdefault("gaps", [])
        return content
    except Exception as e:
        print(f"[tailor] LLM call failed: {e}")
        # Fall back to plain Profile snapshot
        return _fallback_content(profile)


def _fallback_content(profile) -> dict:
    try:
        experience = json.loads(profile.experience_structured or "[]")
    except Exception:
        experience = []
    try:
        skills = json.loads(profile.skills_list or "[]")
    except Exception:
        skills = []
    try:
        education = json.loads(profile.education_structured or "[]")
    except Exception:
        education = []
    return {
        "summary": "",
        "target_title": "",
        "name": profile.name or "",
        "skills": skills,
        "experience": experience,
        "education": education,
        "links": {
            "linkedin": getattr(profile, "linkedin", "") or "",
            "github": getattr(profile, "github", "") or "",
        },
        "gaps": [],
    }
