import json
import pytest
from unittest.mock import AsyncMock, patch


def _make_profile(skills_json=None, exp_json=None):
    from unittest.mock import MagicMock
    p = MagicMock()
    p.name = "Ethan Kim"
    p.email = "ethan@example.com"
    p.phone = "555-555-5555"
    p.linkedin = "https://linkedin.com/in/ethan"
    p.github = "https://github.com/ethan"
    p.experience_structured = exp_json or json.dumps([
        {
            "company": "Moog Inc.",
            "title": "Software Engineering Intern",
            "start": "06/2024",
            "end": "08/2024",
            "bullets": [
                "Built a C#/.NET data rights platform processing 1M records/day.",
                "Reduced policy resolution time by 40%.",
            ],
        }
    ])
    p.skills_list = skills_json or json.dumps(["C#", ".NET", "Python", "SQL"])
    p.education_structured = json.dumps([
        {"school": "RPI", "degree": "B.S. Computer Science", "start": "08/2022", "end": "05/2026", "gpa": "3.7"}
    ])
    p.clearance = "Secret"
    p.rotc = True
    return p


REQUIREMENTS = {
    "hard_skills": ["Python", "SQL", "React"],
    "tools": ["Docker"],
    "titles": ["Software Engineer Intern"],
    "qualifications": [],
    "responsibilities": [],
    "nice_to_have": [],
}

VALID_CONTENT = json.dumps({
    "summary": "Backend engineer with Python and SQL experience.",
    "target_title": "Software Engineer Intern",
    "name": "Ethan Kim",
    "skills": ["Python", "SQL", "C#", ".NET"],
    "experience": [
        {
            "company": "Moog Inc.",
            "title": "Software Engineering Intern",
            "start": "06/2024",
            "end": "08/2024",
            "bullets": [
                "Built a C#/.NET data rights platform processing 1M records/day.",
                "Automated Python SQL pipelines, cutting processing time by 40%.",
            ],
        }
    ],
    "education": [
        {"school": "RPI", "degree": "B.S. Computer Science", "start": "08/2022", "end": "05/2026", "gpa": "3.7", "coursework": ""}
    ],
    "links": {"linkedin": "https://linkedin.com/in/ethan", "github": "https://github.com/ethan"},
    "gaps": ["React", "Docker"],
})


@pytest.mark.asyncio
async def test_missing_skill_absent_from_content_and_in_gaps():
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value=VALID_CONTENT)

    with patch("app.services.ats.tailor.get_llm", return_value=mock_llm):
        from app.services.ats.tailor import tailor_resume
        profile = _make_profile()
        result = await tailor_resume(profile, REQUIREMENTS, missing=["React", "Docker"])

    # React is not in skills_list — must be in gaps, not in resume skills
    assert "React" in result["gaps"]
    assert "React" not in result["skills"]
    # No bullet should contain React (not in Profile)
    all_bullets = [b for exp in result["experience"] for b in exp["bullets"]]
    assert not any("React" in b for b in all_bullets)


@pytest.mark.asyncio
async def test_real_skills_appear_in_output():
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value=VALID_CONTENT)

    with patch("app.services.ats.tailor.get_llm", return_value=mock_llm):
        from app.services.ats.tailor import tailor_resume
        profile = _make_profile()
        result = await tailor_resume(profile, REQUIREMENTS, missing=[])

    assert "Python" in result["skills"] or "SQL" in result["skills"]


@pytest.mark.asyncio
async def test_returns_all_required_keys():
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value=VALID_CONTENT)

    with patch("app.services.ats.tailor.get_llm", return_value=mock_llm):
        from app.services.ats.tailor import tailor_resume
        profile = _make_profile()
        result = await tailor_resume(profile, REQUIREMENTS, missing=[])

    for key in ("summary", "target_title", "name", "skills", "experience", "education", "links", "gaps"):
        assert key in result
