from pathlib import Path

# пока без pydantic-settings — хватит констант для дз
BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_URL = f"sqlite+aiosqlite:///{BASE_DIR / 'data' / 'grades.db'}"
DEFAULT_CSV = BASE_DIR / "data" / "students.csv"