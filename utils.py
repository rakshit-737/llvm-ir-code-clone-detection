"""Shared utilities for the LLVM IR Code Clone Detection project.

Provides configuration loading, reproducible seeding, structured logging,
program-identifier parsing, and safe directory management.
"""

from __future__ import annotations

import json
import logging
import os
import random
import re
import sys
from pathlib import Path
from typing import Any, Dict

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG_PATH = PROJECT_ROOT / "config.json"


def load_config(config_path: Path | str | None = None) -> Dict[str, Any]:
    """Load the JSON project configuration file."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_path(relative_or_abs: str | Path, base: Path = PROJECT_ROOT) -> Path:
    """Resolve a path relative to the project root if it is not absolute."""
    p = Path(relative_or_abs)
    return p if p.is_absolute() else (base / p)


def ensure_dir(path: Path) -> Path:
    """Create a directory (and parents) if it does not exist, and return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path


def set_global_seed(seed: int = 42) -> None:
    """Set deterministic seeds for Python random and NumPy."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)


def setup_logger(name: str, log_file: Path | None = None, level: int = logging.INFO) -> logging.Logger:
    """Configure a console (and optional file) logger without duplicate handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setLevel(level)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file is not None:
        ensure_dir(log_file.parent)
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def extract_program_id(filename: str | Path) -> str:
    """Extract canonical program ID (e.g., 'P1' from 'P1_addition.c' or 'E01' from 'E01_add_v1.ll')."""
    stem = Path(filename).stem
    match = re.match(r"^([A-Za-z]+\d+)", stem)
    return match.group(1) if match else stem


def natural_sort_key(path_or_id: str | Path) -> tuple:
    """Sort strings such as P1, P2, ..., P10 naturally."""
    text = Path(path_or_id).name if isinstance(path_or_id, Path) else str(path_or_id)
    parts = re.split(r"(\d+)", text)
    return tuple(int(part) if part.isdigit() else part.lower() for part in parts)


def write_json(data: Any, path: Path) -> None:
    """Serialize data cleanly to UTF-8 JSON."""
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
