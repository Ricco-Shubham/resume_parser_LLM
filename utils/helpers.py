"""
helpers.py
----------
Shared utility functions: logging, JSON I/O, text utilities.
"""

import json
import logging
import os
import re
from pathlib import Path
from typing import Any


# ── Logging ────────────────────────────────────────────────────────────────────

def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a configured logger with console handler."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s — %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger


# ── JSON I/O ───────────────────────────────────────────────────────────────────

def save_json(data: dict, path: str | Path) -> None:
    """Save a dict to a JSON file, creating parent dirs as needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_json(path: str | Path) -> dict:
    """Load a JSON file and return as dict."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Text Utilities ─────────────────────────────────────────────────────────────

def clean_text(text: str) -> str:
    """Basic text cleaning: normalize whitespace, strip control chars."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)          # collapse horizontal whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)        # max 2 consecutive newlines
    return text.strip()


def split_into_lines(text: str) -> list[str]:
    """Split text into non-empty stripped lines."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def sanitize_filename(name: str) -> str:
    """Convert a name to a safe filename (lowercase, underscores)."""
    name = re.sub(r"[^\w\s\-]", "", name)
    name = re.sub(r"\s+", "_", name.strip())
    return name.lower() or "resume"


def ensure_output_dir(base_dir: str | Path = "output") -> Path:
    """Create and return the output directory path."""
    path = Path(base_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path
