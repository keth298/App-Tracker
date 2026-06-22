import pytest
from app.services.scrape.sources import _parse_json, _parse_readme_table, _parse_csv


def test_json_source_maps_fields():
    text = '[{"company_name": "Acme", "title": "SWE Intern", "locations": ["Remote"], "url": "https://example.com"}]'
    field_map = {"company": "company_name", "role": "title", "location": "locations", "url": "url"}
    entries = _parse_json(text, field_map, "test")
    assert len(entries) == 1
    assert entries[0]["company"] == "Acme"
    assert entries[0]["role"] == "SWE Intern"
    assert entries[0]["location"] == "Remote"
    assert entries[0]["url"] == "https://example.com"
    assert entries[0]["source"] == "test"


def test_json_source_skips_missing_company_or_role():
    text = '[{"company_name": "", "title": "SWE Intern", "url": "https://x.com"}]'
    field_map = {"company": "company_name", "role": "title", "url": "url"}
    entries = _parse_json(text, field_map, "test")
    assert entries == []


def test_readme_table_parses_sample():
    text = (
        "| Company | Role | Location | Apply |\n"
        "| --- | --- | --- | --- |\n"
        "| Acme | SWE Intern | Remote | [Apply](https://example.com) |\n"
    )
    field_map = {"company": 0, "role": 1, "location": 2, "url": 3}
    entries = _parse_readme_table(text, field_map, "test")
    assert len(entries) == 1
    assert entries[0]["company"] == "Acme"
    assert entries[0]["role"] == "SWE Intern"
    assert entries[0]["location"] == "Remote"
    assert entries[0]["url"] == "https://example.com"


def test_readme_table_skips_header_row():
    text = (
        "| Company | Role | Location | Apply |\n"
        "| --- | --- | --- | --- |\n"
        "| Company | Role | Loc | URL |\n"
        "| Acme | SWE Intern | Remote | [Apply](https://example.com) |\n"
    )
    field_map = {"company": 0, "role": 1, "location": 2, "url": 3}
    entries = _parse_readme_table(text, field_map, "test")
    assert not any(e["company"] == "Company" for e in entries)


def test_csv_source_maps_fields():
    text = "company,title,location,link\nAcme,SWE Intern,Remote,https://example.com\n"
    field_map = {"company": "company", "role": "title", "location": "location", "url": "link"}
    entries = _parse_csv(text, field_map, "test")
    assert len(entries) == 1
    assert entries[0]["company"] == "Acme"
    assert entries[0]["role"] == "SWE Intern"
    assert entries[0]["url"] == "https://example.com"


def test_repeated_key_is_skipped():
    from sqlmodel import create_engine, SQLModel, Session
    from sqlmodel.pool import StaticPool
    from app.models import Application
    import asyncio
    from unittest.mock import patch, AsyncMock
    from app.services.scrape.github_lists import scrape_all_sources

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    fake_entries = [
        {"company": "Acme", "role": "SWE Intern", "location": "Remote",
         "url": "https://example.com", "source": "test"}
    ]
    fake_source = [{"name": "test", "raw_url": "http://x", "format": "json", "field_map": {}}]

    async def run():
        with Session(engine) as session:
            with patch("app.services.scrape.github_lists.load_sources", return_value=fake_source):
                with patch("app.services.scrape.github_lists.fetch_source",
                           new_callable=AsyncMock, return_value=fake_entries):
                    r1 = await scrape_all_sources(session)
                with patch("app.services.scrape.github_lists.fetch_source",
                           new_callable=AsyncMock, return_value=fake_entries):
                    r2 = await scrape_all_sources(session)
        return r1, r2

    r1, r2 = asyncio.run(run())
    assert r1["saved"] == 1
    assert r2["skipped"] == 1
