"""Simple logging utility."""

import sys
from datetime import datetime
from typing import Literal

Level = Literal["DEBUG", "INFO", "WARN", "ERROR"]

_LEVELS = {"DEBUG": 0, "INFO": 1, "WARN": 2, "ERROR": 3}
_current_level = "INFO"


def set_level(level: Level) -> None:
    """Set the logging level."""
    global _current_level
    if level in _LEVELS:
        _current_level = level


def log(level: Level, msg: str, **kwargs) -> None:
    """Log a message with optional key-value pairs."""
    if _LEVELS.get(level, 1) < _LEVELS.get(_current_level, 1):
        return

    timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    prefix = f"[{timestamp}] [{level:5}]"

    if kwargs:
        extras = " ".join(f"{k}={v}" for k, v in kwargs.items())
        print(f"{prefix} {msg} | {extras}", file=sys.stderr)
    else:
        print(f"{prefix} {msg}", file=sys.stderr)


def debug(msg: str, **kwargs) -> None:
    log("DEBUG", msg, **kwargs)


def info(msg: str, **kwargs) -> None:
    log("INFO", msg, **kwargs)


def warn(msg: str, **kwargs) -> None:
    log("WARN", msg, **kwargs)


def error(msg: str, **kwargs) -> None:
    log("ERROR", msg, **kwargs)
