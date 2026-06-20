# Internship Tracker

A local-only internship application tracker and automation tool. Runs entirely on localhost — no deployment, no auth, no cloud.

## What it does

- Track applications through the full pipeline (applied → phone screen → offer → rejected)
- Save job postings in one click from the browser via a Chrome extension
- Generate tailored cover letters and application answers in your voice
- Scrape structured job boards (Greenhouse, Lever, Ashby, Workday) and score fit
- Autofill application forms via the extension
- Sync application status from Gmail

## Stack

| Layer | Tech |
|---|---|
| Backend | Python 3.11+, FastAPI, SQLModel, SQLite |
| Jobs | APScheduler (runs inside FastAPI) |
| Scraping | httpx + selectolax (static), Playwright (dynamic/Workday) |
| LLM | Groq or Gemini — switchable via config |
| Embeddings | sentence-transformers (local, offline) |
| Vector store | sqlite-vec (same SQLite file) |
| Frontend | Next.js App Router, TypeScript, React |
| Extension | Manifest V3, Chrome |

## Repo layout

```
backend/
  app/
    main.py              FastAPI entry point
    db.py                Engine + session
    config.py            Settings via pydantic-settings
    models.py            SQLModel tables
    scheduler.py         APScheduler jobs (deadline alerts, follow-up nudges)
    routes/              CRUD + automation endpoints
    services/
      llm/               Provider abstraction (Groq + Gemini backends)
      generate.py        Cover letter + answer generation
      retrieve.py        Past-answer vector search
      scrape/            Greenhouse, Lever, Ashby, Workday, GitHub lists
      score.py           Fit scoring
      gmail.py           Status sync
  scripts/
    load_corpus.py       Seed past answers from corpus/
  tests/
  requirements.txt

frontend/                Next.js App Router dashboard
extension/               Chrome extension (Manifest V3)
corpus/                  Past cover letters and answers (source for retrieval)
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your keys:

```
GROQ_API_KEY=...
GEMINI_API_KEY=...
GMAIL_CREDENTIALS_PATH=backend/gmail_credentials.json
LLM_PROVIDER=groq   # or gemini
```

Seed the corpus (past cover letters + answers from `corpus/`):

```bash
python scripts/load_corpus.py
```

Start the server:

```bash
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard is at `http://localhost:3000`.

### Chrome extension

1. Go to `chrome://extensions`
2. Enable Developer mode
3. Click "Load unpacked" and select the `extension/` directory

### Tests

```bash
cd backend
source venv/bin/activate
pytest
```

## Architecture

One FastAPI server owns everything: the SQLite database, LLM services, scrapers, and scheduler. The Next.js dashboard and Chrome extension both call that server over localhost. Secrets live in a gitignored `.env` — no keys ever touch the extension or frontend.
