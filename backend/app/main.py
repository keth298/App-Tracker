from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .db import create_db_and_tables
from .scheduler import start_scheduler, stop_scheduler
from .routes.applications import router as applications_router
from .routes.profile import router as profile_router
from .routes.generate import router as generate_router
from .routes.scrape import router as scrape_router
from .routes.past_answers import router as past_answers_router
from .routes.gmail import router as gmail_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="Internship Tracker", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "chrome-extension://*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(applications_router)
app.include_router(profile_router)
app.include_router(generate_router)
app.include_router(scrape_router)
app.include_router(past_answers_router)
app.include_router(gmail_router)


@app.get("/health")
def health():
    return {"status": "ok"}
