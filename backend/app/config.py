"""Runtime configuration, read from environment variables with sane defaults."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Where the SQLite file lives. Override with DATABASE_PATH in production.
DATABASE_PATH = os.getenv("DATABASE_PATH", str(BASE_DIR / "readings.db"))

# Comma-separated list of origins allowed to call the API (the React dev server
# runs on 5173 by default).
CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173",
).split(",")
