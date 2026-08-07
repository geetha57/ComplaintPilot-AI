"""
FastAPI application entry point.
Run with: uvicorn app.main:app --reload --port 8000
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routes import router
from app.config import settings

# Create all tables on startup (fine for SQLite/dev; use Alembic migrations
# for production Postgres)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AIVOA Complaint Copilot API",
    description="AI-powered pharmaceutical complaint management backend",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")
