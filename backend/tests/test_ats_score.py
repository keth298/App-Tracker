from app.services.ats.score import score_resume

REQUIREMENTS = {
    "hard_skills": ["Python", "SQL"],
    "tools": ["Docker"],
    "titles": ["Software Engineer Intern"],
    "qualifications": ["3.0 GPA"],
    "responsibilities": ["build REST APIs"],
    "nice_to_have": ["Kubernetes"],
}

RESUME_DUAL = """
Ethan Kim | ethan@example.com

Summary
Software Engineer Intern at Moog building backend services.

Work Experience
Software Engineer Intern — Moog Inc.  06/2024 – 08/2024
- Built Python REST APIs backed by a SQL database
- Containerized services using Docker

Skills
Python, SQL, Docker, C#, .NET

Education
B.S. Computer Science — Rensselaer Polytechnic Institute  08/2022 – 05/2026
"""

RESUME_SKILLS_ONLY = """
Ethan Kim | ethan@example.com

Summary
Generalist developer.

Work Experience
Software Engineer Intern — Moog Inc.  06/2024 – 08/2024
- Built backend services and microservices

Skills
Python, SQL, Docker

Education
B.S. Computer Science — RPI  08/2022 – 05/2026
"""

RESUME_MISSING_SKILL = """
Ethan Kim | ethan@example.com

Summary
Backend developer.

Work Experience
Software Engineer Intern — Moog Inc.  06/2024 – 08/2024
- Built backend services in C#

Skills
C#, .NET

Education
B.S. Computer Science — RPI  08/2022 – 05/2026
"""


def test_dual_placement_outscores_skills_only():
    dual = score_resume(RESUME_DUAL, REQUIREMENTS)
    skills_only = score_resume(RESUME_SKILLS_ONLY, REQUIREMENTS)
    assert dual["score"] > skills_only["score"]


def test_missing_required_skill_lowers_score_and_appears_in_missing():
    result = score_resume(RESUME_MISSING_SKILL, REQUIREMENTS)
    assert result["score"] < 50
    assert "Python" in result["missing"] or "SQL" in result["missing"]


def test_matched_terms_appear_in_matched():
    result = score_resume(RESUME_DUAL, REQUIREMENTS)
    assert "Python" in result["matched"]
    assert "SQL" in result["matched"]


def test_missing_returns_list():
    result = score_resume(RESUME_MISSING_SKILL, REQUIREMENTS)
    assert isinstance(result["missing"], list)
    assert len(result["missing"]) > 0


def test_score_clamped_0_to_100():
    result = score_resume(RESUME_DUAL, REQUIREMENTS)
    assert 0 <= result["score"] <= 100


def test_by_section_has_placement_for_matched_terms():
    result = score_resume(RESUME_DUAL, REQUIREMENTS)
    for term in result["matched"]:
        assert term in result["by_section"]
