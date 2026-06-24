import re

# Known acronym pairs — either form matches the other
ACRONYM_PAIRS: dict[str, str] = {
    "sql": "structured query language",
    "api": "application programming interface",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "ci": "continuous integration",
    "cd": "continuous deployment",
    "oop": "object-oriented programming",
    "rest": "representational state transfer",
    "ux": "user experience",
    "ui": "user interface",
}

_SECTION_ALIASES: dict[str, str] = {
    "summary": "summary",
    "work experience": "work_experience",
    "experience": "work_experience",
    "professional experience": "work_experience",
    "skills": "skills",
    "technical skills": "skills",
    "education": "education",
    "certifications": "certifications",
}


def score_resume(resume_text: str, requirements: dict) -> dict:
    sections = _split_sections(resume_text)
    work_text = sections.get("work_experience", "")
    skills_text = sections.get("skills", "")

    # Build (term, base_weight) list
    term_weights: list[tuple[str, float]] = []
    for t in requirements.get("hard_skills", []):
        term_weights.append((t, 2.0))
    for t in requirements.get("tools", []):
        term_weights.append((t, 2.0))
    for t in requirements.get("titles", []):
        term_weights.append((t, 5.0))
    for t in requirements.get("qualifications", []):
        term_weights.append((t, 1.0))
    for t in requirements.get("responsibilities", []):
        term_weights.append((t, 1.0))
    for t in requirements.get("nice_to_have", []):
        term_weights.append((t, 0.5))

    if not term_weights:
        return {"score": 0, "matched": [], "missing": [], "by_section": {}}

    # Max possible score assumes every term achieves dual placement (weight * 4)
    max_possible = sum(w * 4 for _, w in term_weights)
    matched_weight = 0.0
    matched: list[str] = []
    missing: list[str] = []
    by_section: dict[str, str] = {}
    term_weight_map: dict[str, float] = {}

    for term, base_weight in term_weights:
        term_weight_map[term] = base_weight
        in_work = _term_in_text(term, work_text)
        in_skills = _term_in_text(term, skills_text)

        if in_work and in_skills:
            matched_weight += base_weight * 4
            placement = "work+skills"
        elif in_work:
            matched_weight += base_weight * 3
            placement = "work"
        elif in_skills:
            matched_weight += base_weight * 1
            placement = "skills"
        else:
            placement = None

        if placement:
            matched.append(term)
            by_section[term] = placement
        else:
            missing.append(term)

    score = int(max(0, min(100, matched_weight / max_possible * 100))) if max_possible else 0
    missing.sort(key=lambda t: term_weight_map.get(t, 0), reverse=True)

    return {"score": score, "matched": matched, "missing": missing, "by_section": by_section}


def _split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current = "header"
    buf: list[str] = []

    for line in text.split("\n"):
        lower = line.strip().lower()
        matched = _SECTION_ALIASES.get(lower)
        if matched:
            sections[current] = "\n".join(buf)
            current = matched
            buf = []
        else:
            buf.append(line)

    sections[current] = "\n".join(buf)
    return {k: "\n".join(v) if isinstance(v, list) else v for k, v in sections.items()}


def _term_in_text(term: str, text: str) -> bool:
    tl = term.lower()
    tl_text = text.lower()
    if tl in tl_text:
        return True
    expanded = ACRONYM_PAIRS.get(tl)
    if expanded and expanded in tl_text:
        return True
    for short, long in ACRONYM_PAIRS.items():
        if tl == long and short in tl_text:
            return True
    return False
