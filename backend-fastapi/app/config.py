import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
_DEFAULT_DB = PROJECT_ROOT / "backend-django" / "db.sqlite3"
DJANGO_DB_PATH = Path(os.environ.get("DJANGO_DB_PATH", str(_DEFAULT_DB)))
