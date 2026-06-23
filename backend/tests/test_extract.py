import pytest
from unittest.mock import AsyncMock, patch


SAMPLE_JD = """
Software Engineer Intern — Backend
We are looking for a Software Engineer Intern with strong Python and SQL skills.
You will build REST APIs using FastAPI and PostgreSQL. Experience with Docker and
Git is required. Knowledge of Redis or Kubernetes is a plus. Must have a 3.0 GPA.
Responsibilities: design and implement backend services, write unit tests, participate in code reviews.
"""


@pytest.mark.asyncio
async def test_extract_hard_skills_from_sample_jd():
    mock_response = '{"hard_skills": ["Python", "SQL", "FastAPI"], "tools": ["Docker", "Git", "PostgreSQL"], "titles": ["Software Engineer Intern"], "qualifications": ["3.0 GPA"], "responsibilities": ["design and implement backend services", "write unit tests"], "nice_to_have": ["Redis", "Kubernetes"]}'

    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value=mock_response)

    with patch("app.services.ats.extract.get_llm", return_value=mock_llm):
        from app.services.ats.extract import extract_requirements
        result = await extract_requirements(SAMPLE_JD)

    assert "Python" in result["hard_skills"]
    assert "SQL" in result["hard_skills"]
    assert "Docker" in result["tools"]
    assert "3.0 GPA" in result["qualifications"]
    assert isinstance(result["nice_to_have"], list)


@pytest.mark.asyncio
async def test_extract_strips_code_fences():
    mock_response = '```json\n{"hard_skills": ["Go"], "tools": [], "titles": [], "qualifications": [], "responsibilities": [], "nice_to_have": []}\n```'

    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value=mock_response)

    with patch("app.services.ats.extract.get_llm", return_value=mock_llm):
        from app.services.ats.extract import extract_requirements
        result = await extract_requirements("some jd text")

    assert "Go" in result["hard_skills"]


@pytest.mark.asyncio
async def test_extract_returns_empty_lists_on_parse_failure():
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value="not valid json at all")

    with patch("app.services.ats.extract.get_llm", return_value=mock_llm):
        from app.services.ats.extract import extract_requirements
        result = await extract_requirements("some jd text")

    for key in ("hard_skills", "tools", "titles", "qualifications", "responsibilities", "nice_to_have"):
        assert isinstance(result[key], list)
