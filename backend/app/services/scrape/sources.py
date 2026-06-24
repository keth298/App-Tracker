import csv
import io
import json
import os
import re
from typing import Optional

import httpx

SOURCES: list[dict] = [
    {
        "name": "Simplify Summer 2026",
        "raw_url": "https://raw.githubusercontent.com/SimplifyJobs/Summer2026-Internships/dev/.github/scripts/listings.json",
        "format": "json",
        "field_map": {
            "company": "company_name",
            "role": "title",
            "location": "locations",
            "url": "url",
            "posted": "date_updated",
        },
    },
    {
        "name": "Pitt CSC Summer 2026",
        "raw_url": "https://raw.githubusercontent.com/pittcsc/Summer2026-Internships/dev/README.md",
        "format": "readme_table",
        "field_map": {"company": 0, "role": 1, "location": 2, "url": 3},
    },
    # TODO: add more repos here, or set SOURCES_FILE in .env to point at a JSON file
]


def load_sources() -> list[dict]:
    extra_path = os.environ.get("SOURCES_FILE", "")
    if not extra_path:
        return SOURCES
    try:
        with open(extra_path) as f:
            extra = json.load(f)
        return SOURCES + extra
    except Exception as e:
        print(f"[sources] Failed to load SOURCES_FILE {extra_path}: {e}")
        return SOURCES


async def fetch_source(source: dict) -> list[dict]:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(source["raw_url"])
        resp.raise_for_status()
    fmt = source["format"]
    field_map = source["field_map"]
    if fmt == "json":
        return _parse_json(resp.text, field_map, source["name"])
    elif fmt == "readme_table":
        return _parse_readme_table(resp.text, field_map, source["name"])
    elif fmt == "csv":
        return _parse_csv(resp.text, field_map, source["name"])
    raise ValueError(f"Unknown format: {fmt}")


def _parse_json(text: str, field_map: dict, source_name: str) -> list[dict]:
    data = json.loads(text)
    if isinstance(data, dict):
        for key in ("jobs", "listings", "items", "data", "results"):
            if key in data:
                data = data[key]
                break
    entries = []
    for item in data:
        company = item.get(field_map.get("company", "company"), "")
        role = item.get(field_map.get("role", "title"), "")
        if not company or not role:
            continue
        company = str(company).strip()
        role = str(role).strip()
        if not company or not role:
            continue
        location = item.get(field_map.get("location", "location"))
        if isinstance(location, list):
            location = ", ".join(str(x) for x in location) if location else None
        url = item.get(field_map.get("url", "url"))
        entries.append({
            "company": company,
            "role": role,
            "location": str(location).strip() if location else None,
            "url": str(url).strip() if url else None,
            "source": source_name,
        })
    return entries


def _parse_readme_table(text: str, field_map: dict, source_name: str) -> list[dict]:
    entries = []
    in_table = False
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue  # blank lines inside markdown tables are cosmetic, keep scanning
        if not line.startswith("|"):
            if in_table:
                break
            continue
        in_table = True
        if "---" in line:
            continue
        cells = [c.strip() for c in line.split("|")[1:-1]]

        def get_col(idx: Optional[int]) -> Optional[str]:
            if idx is None or idx >= len(cells):
                return None
            return cells[idx]

        company_raw = get_col(field_map.get("company", 0))
        role_raw = get_col(field_map.get("role", 1))
        location_raw = get_col(field_map.get("location", 2))
        url_raw = get_col(field_map.get("url", 3)) or role_raw

        company = _strip_md(company_raw) if company_raw else None
        role = _strip_md(role_raw) if role_raw else None
        if not company or not role or company.lower() in ("company", ""):
            continue
        entries.append({
            "company": company,
            "role": role,
            "location": _strip_md(location_raw) if location_raw else None,
            "url": _extract_url(url_raw) if url_raw else None,
            "source": source_name,
        })
    return entries


def _parse_csv(text: str, field_map: dict, source_name: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    entries = []
    for row in reader:
        company = row.get(field_map.get("company", "company"), "").strip()
        role = row.get(field_map.get("role", "role"), "").strip()
        if not company or not role:
            continue
        entries.append({
            "company": company,
            "role": role,
            "location": row.get(field_map.get("location", "location"), "").strip() or None,
            "url": row.get(field_map.get("url", "url"), "").strip() or None,
            "source": source_name,
        })
    return entries


def _strip_md(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^\)]+\)", r"\1", text)
    text = re.sub(r"[*_`]", "", text)
    return text.strip()


def _extract_url(text: str) -> Optional[str]:
    m = re.search(r"\(https?://[^\)]+\)", text)
    if m:
        return m.group(0)[1:-1]
    m = re.search(r"https?://\S+", text)
    return m.group(0) if m else None
