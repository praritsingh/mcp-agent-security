
import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)

def db_path() -> Path:
    path = Path(os.getenv("LAWCHANGE_DB_PATH", "data/lawchange.db"))
    if not path.is_absolute():
        path = Path.cwd() / path
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

MCP_URL = os.getenv("LAWCHANGE_MCP_URL", "http://127.0.0.1:8000/mcp")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
