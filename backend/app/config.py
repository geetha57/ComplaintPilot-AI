"""
Centralized configuration for the app.
Loads environment variables from .env using python-dotenv.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Groq LLM settings
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

    # Database (SQLite by default for fast local dev; swap to a Postgres URL
    # like postgresql://user:pass@localhost:5432/complaints_db when ready)
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./complaints.db")

    # File upload
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "app/uploads")

    # CORS - the frontend dev server origin
    ALLOWED_ORIGINS: list[str] = os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5173,http://localhost:3000"
    ).split(",")


settings = Settings()
