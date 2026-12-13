"""Vercel entry point (project root). It reuses the FastAPI app from backend/app."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "backend"))

from app.main import app  # noqa: E402,F401
