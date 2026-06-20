#!/usr/bin/env python3
"""Load corpus files into the past_answers table with embeddings."""
import sys
import os
import re
import asyncio

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.db import create_db_and_tables, engine
from app.models import PastAnswer
from app.services.retrieve import embed_and_store
from sqlmodel import Session

CORPUS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "corpus")


def parse_qa_file(path: str) -> list[dict]:
    with open(path) as f:
        content = f.read()

    # Strip YAML frontmatter
    content = re.sub(r"^---.*?---\n", "", content, flags=re.DOTALL)

    pairs = []
    qa_pattern = re.compile(r"Q:\s*(.+?)\nA:\s*(.+?)(?=\nQ:|\Z)", re.DOTALL)
    for m in qa_pattern.finditer(content):
        pairs.append({
            "question": m.group(1).strip(),
            "answer_text": m.group(2).strip(),
            "prompt_type": "qa",
        })
    return pairs


def parse_cover_letter_file(path: str) -> list[dict]:
    with open(path) as f:
        content = f.read()

    # Extract frontmatter role/company
    company = re.search(r"company:\s*(.+)", content)
    company = company.group(1).strip() if company else None

    content = re.sub(r"^---.*?---\n", "", content, flags=re.DOTALL).strip()
    return [{
        "question": "Write a cover letter",
        "answer_text": content,
        "source_company": company,
        "prompt_type": "cover_letter",
    }]


async def main():
    create_db_and_tables()

    if not os.path.exists(CORPUS_DIR):
        print(f"Corpus dir not found: {CORPUS_DIR}")
        return

    files = [f for f in os.listdir(CORPUS_DIR) if f.endswith((".md", ".txt"))]
    if not files:
        print("No corpus files found.")
        return

    loaded = 0
    with Session(engine) as session:
        for filename in files:
            path = os.path.join(CORPUS_DIR, filename)
            try:
                if "answer" in filename.lower() or "qa" in filename.lower():
                    entries = parse_qa_file(path)
                elif "cover" in filename.lower():
                    entries = parse_cover_letter_file(path)
                else:
                    entries = parse_qa_file(path)

                for entry in entries:
                    pa = PastAnswer(**entry)
                    await embed_and_store(pa, session)
                    loaded += 1
                print(f"  {filename}: {len(entries)} entries")
            except Exception as e:
                print(f"  {filename}: ERROR — {e}")

    print(f"\nLoaded {loaded} past answers.")


if __name__ == "__main__":
    asyncio.run(main())
