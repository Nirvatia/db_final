from os import environ
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


def required_setting(name: str) -> str:
    value = environ.get(name)
    if not value:
        raise RuntimeError(f"Укажите {name} в .env или в окружении.")
    return value
