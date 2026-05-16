"""
logger_setup.py
---------------
Configures the root logger with both console and rotating-file handlers.

Design Decision:
    Centralising logger setup ensures that *every* module that calls
    ``logging.getLogger(__name__)`` automatically inherits the same
    format and level without each module needing its own handler.
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logger(
    log_file: str = "logs/file_automator.log",
    log_level: str = "INFO",
    max_bytes: int = 5 * 1024 * 1024,   # 5 MB per file
    backup_count: int = 3,
) -> logging.Logger:
    """
    Configure and return the root logger.

    Creates the log directory automatically if it does not exist.

    Args:
        log_file     : Relative or absolute path to the log file.
        log_level    : Logging level string (DEBUG, INFO, WARNING, ERROR).
        max_bytes    : Maximum size of a single log file before rotation.
        backup_count : Number of rotated log files to keep.

    Returns:
        logging.Logger: Configured root logger instance.
    """
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)

    # Ensure log directory exists
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Remove any pre-existing handlers (prevents duplicate output on re-import)
    root_logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # --- Console handler ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # --- Rotating file handler ---
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    root_logger.info("Logger initialised | level=%s | file=%s", log_level, log_path)
    return root_logger
