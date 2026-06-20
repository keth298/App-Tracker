import pytest
from app.services.scrape.github_lists import _strip_md, _extract_url


def test_strip_md_link():
    assert _strip_md("[Acme Corp](https://example.com)") == "Acme Corp"


def test_strip_md_bold():
    assert _strip_md("**bold text**") == "bold text"


def test_strip_md_plain():
    assert _strip_md("Just plain text") == "Just plain text"


def test_extract_url_from_markdown():
    result = _extract_url("[Apply](https://greenhouse.io/jobs/123)")
    assert result == "https://greenhouse.io/jobs/123"


def test_extract_url_bare():
    result = _extract_url("https://lever.co/company/job")
    assert result == "https://lever.co/company/job"


def test_extract_url_none():
    result = _extract_url("No URL here")
    assert result is None
