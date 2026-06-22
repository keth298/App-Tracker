from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    db_path: str = "./tracker.db"
    llm_provider: str = "groq"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"
    embedding_model: str = "all-MiniLM-L6-v2"
    gmail_credentials_file: str = "./gmail_credentials.json"
    gmail_token_file: str = "./gmail_token.json"

    # Job filtering
    notify_keywords: list[str] = [
        "software", "engineer", "swe", "developer", "backend", "frontend",
        "full stack", "fullstack", "data", "ml", "quant", "infrastructure",
        "platform", "systems", "devops", "cloud", "security",
    ]
    notify_locations: list[str] = []
    notify_remote_ok: bool = True
    sources_file: str = ""

    # ATS resume pipeline
    ats_target: int = 85
    ats_max_iters: int = 3
    resume_font: str = "Calibri"
    resume_format: str = "docx"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
