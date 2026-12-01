"""Load local API credentials without printing them."""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def load_config() -> str:
    # config.env takes priority over .env; existing environment variables win.
    load_dotenv(ROOT / "config.env")
    load_dotenv(ROOT / ".env")
    missing = [name for name in ("GOOGLE_API_KEY", "TAVILY_API_KEY")
               if not os.getenv(name) or os.getenv(name, "").startswith("your-")]
    if missing:
        raise RuntimeError("Set these keys in config.env: " + ", ".join(missing))
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
