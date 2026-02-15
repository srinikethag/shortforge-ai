"""Simple logger: console and optional file (data/logs/app.log)."""

import logging
import os
from pathlib import Path


def get_logger(
    name: str = "shortforge",
    *,
    log_to_file: bool = True,
    log_dir: str = "data/logs",
) -> logging.Logger:
    """Return a logger that logs to console and optionally to data/logs/app.log."""
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(logging.DEBUG)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(fmt)
    logger.addHandler(console)

    if log_to_file:
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        log_path = os.path.join(log_dir, "app.log")
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(fmt)
        logger.addHandler(file_handler)

    return logger
