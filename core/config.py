"""Project-wide filesystem paths and database settings."""

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = (BASE_DIR / "data" / "app.db").resolve()
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
SQL_ECHO = True

CSV_PATH = (BASE_DIR / "data" / "farmers_markets.csv").resolve()
