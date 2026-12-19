import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
_default_db = BASE_DIR / "data" / "grades.db"
DATABASE_URL = os.getenv(
    "DATABASE_URL", f"sqlite+aiosqlite:///{_default_db}"
)
DEFAULT_CSV = BASE_DIR / "data" / "students.csv"

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CACHE_TTL = int(os.getenv("CACHE_TTL", "120"))