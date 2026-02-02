"""File and path utilities."""

import os
import uuid
from pathlib import Path
from typing import Optional

from app import config


def ensure_dir(path: Path) -> Path:
    """Ensure a directory exists, creating it if necessary."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def temp_wav_path(prefix: str = "audio") -> Path:
    """Generate a unique temporary WAV file path."""
    ensure_dir(config.TEMP_DIR)
    unique_id = uuid.uuid4().hex[:8]
    return config.TEMP_DIR / f"{prefix}_{unique_id}.wav"


def cleanup_temp(max_age_seconds: int = 3600) -> int:
    """Remove temp files older than max_age_seconds. Returns count of removed files."""
    import time

    if not config.TEMP_DIR.exists():
        return 0

    now = time.time()
    removed = 0

    for f in config.TEMP_DIR.iterdir():
        if f.is_file():
            age = now - f.stat().st_mtime
            if age > max_age_seconds:
                try:
                    f.unlink()
                    removed += 1
                except OSError:
                    pass

    return removed


def cleanup_file(path: Optional[Path]) -> None:
    """Remove a single file if it exists."""
    if path and path.exists():
        try:
            path.unlink()
        except OSError:
            pass
