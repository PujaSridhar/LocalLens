from __future__ import annotations

import os

from dotenv import load_dotenv

from errors import LocalLensError


load_dotenv()


def get_required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise LocalLensError(
            f"Missing required environment variable: {name}. Add it to backend/.env before searching.",
            status_code=503,
        )
    return value


def get_optional_env(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    return value or None
