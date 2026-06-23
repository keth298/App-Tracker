import json
import re

import httpx
from selectolax.parser import HTMLParser

from ..llm import get_llm

_EMPTY = {
    "hard_skills": [],
    "tools": [],
    "titles": [],
    "qualifications": [],
    "responsibilities": [],
    "nice_to_have": [],
}

_EXTRACT_SYSTEM = """Extract job requirements from the job description provided by the user.
Return ONLY a JSON object with these exact keys. No prose. No explanation. No code fences.

{
  "hard_skills": [],
  "tools": [],
  "titles": [],
  "qualifications": [],
  "responsibilities": [],
  "nice_to_have": []
}

Definitions:
- hard_skills: programming languages, frameworks, technical skills explicitly required
- tools: specific tools, platforms, cloud services explicitly mentioned
- titles: job title variations stated in the posting
- qualifications: GPA, years of experience, degree requirements
- responsibilities: main job duties listed
- nice_to_have: preferred but not required skills (often labeled "plus" or "preferred")
Include only what is stated in the JD. Do not infer or add requirements not mentioned."""


async def extract_requirements(jd_text: str) -> dict:
    llm = get_llm()
    try:
        raw = await llm.complete(_EXTRACT_SYSTEM, jd_text)
        raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
        raw = re.sub(r"\n?```$", "", raw.strip())
        parsed = json.loads(raw)
        return {k: parsed.get(k, []) for k in _EMPTY}
    except Exception:
        return dict(_EMPTY)


async def fetch_jd_text(url: str) -> str:
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            resp.raise_for_status()
        tree = HTMLParser(resp.text)
        for tag in tree.css("script, style, nav, footer, header"):
            tag.decompose()
        return tree.body.text(separator="\n") if tree.body else ""
    except Exception as e:
        print(f"[extract] Failed to fetch JD from {url}: {e}")
        return ""
