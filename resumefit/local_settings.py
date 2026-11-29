"""Local API key storage for a single-user ResumeFit installation."""

import os
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


def api_key_path() -> Path:
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "ResumeFit" / "anthropic_api_key"
    return Path.home() / ".config" / "resumefit" / "anthropic_api_key"


def load_api_key() -> str:
    try:
        return api_key_path().read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return ""


def save_api_key(api_key: str) -> None:
    path = api_key_path()
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)

    # NamedTemporaryFile creates a user-only file. Replace atomically so an
    # interrupted save leaves the original key intact.
    pending = NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    pending_path = Path(pending.name)
    try:
        with pending:
            pending.write(api_key)
        os.replace(pending_path, path)
    finally:
        pending_path.unlink(missing_ok=True)


def forget_api_key() -> None:
    api_key_path().unlink(missing_ok=True)
