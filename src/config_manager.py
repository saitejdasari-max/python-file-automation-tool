"""
config_manager.py
-----------------
Loads, validates, and exposes configuration values from a JSON file.

Design Decision:
    Centralising config access in one class prevents scattered ``json.load``
    calls throughout the codebase and makes it trivial to swap the config
    source (e.g. YAML, env-vars) in the future.
"""

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Sensible defaults — used when a key is absent from the JSON file.
_DEFAULTS: dict[str, Any] = {
    "folder_mappings": {
        "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff"],
        "Videos": [".mp4", ".avi", ".mov", ".mkv", ".wmv"],
        "PDFs": [".pdf"],
        "Documents": [".doc", ".docx", ".txt", ".rtf", ".md", ".csv", ".xls", ".xlsx"],
        "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
        "Audio": [".mp3", ".wav", ".flac", ".aac"],
        "Code": [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".go", ".rs"],
        "Misc": [],
    },
    "rename_options": {
        "add_timestamp": False,
        "lowercase": False,
        "replace_spaces": True,
        "space_replacement": "_",
    },
    "duplicate_strategy": "rename",
    "log_level": "INFO",
    "log_file": "logs/file_automator.log",
}


class ConfigManager:
    """
    Loads configuration from a JSON file and merges with defaults.

    Args:
        config_path (str | None): Path to a JSON config file.
                                  Defaults to ``config/config.json`` relative to the
                                  project root if *None*.

    Raises:
        FileNotFoundError: When an explicit *config_path* is provided but missing.
        json.JSONDecodeError: When the config file contains invalid JSON.
    """

    def __init__(self, config_path: str | None = None) -> None:
        self._config: dict[str, Any] = dict(_DEFAULTS)

        if config_path:
            path = Path(config_path)
            if not path.exists():
                raise FileNotFoundError(f"Config file not found: {path}")
            self._load(path)
        else:
            default_path = Path(__file__).parent.parent / "config" / "config.json"
            if default_path.exists():
                self._load(default_path)
            else:
                logger.warning("No config file found; using built-in defaults.")

    # ------------------------------------------------------------------
    # Loaders
    # ------------------------------------------------------------------

    def _load(self, path: Path) -> None:
        """Parse *path* and deep-merge into the current config."""
        with path.open("r", encoding="utf-8") as fh:
            data: dict[str, Any] = json.load(fh)

        # Deep-merge so that partial configs are still valid
        for key, value in data.items():
            if isinstance(value, dict) and key in self._config and isinstance(self._config[key], dict):
                self._config[key].update(value)
            else:
                self._config[key] = value

        logger.debug("Config loaded from: %s", path)

    # ------------------------------------------------------------------
    # Accessors
    # ------------------------------------------------------------------

    def get_folder_mappings(self) -> dict[str, list[str]]:
        """Return extension → folder mapping dictionary."""
        return self._config["folder_mappings"]

    def get_rename_options(self) -> dict[str, Any]:
        """Return file-renaming option dictionary."""
        return self._config["rename_options"]

    def get_duplicate_strategy(self) -> str:
        """Return duplicate handling strategy (``rename`` | ``skip`` | ``overwrite``)."""
        return self._config.get("duplicate_strategy", "rename")

    def get_log_level(self) -> str:
        """Return logging level string (e.g. ``INFO``, ``DEBUG``)."""
        return self._config.get("log_level", "INFO")

    def get_log_file(self) -> str:
        """Return log file path string."""
        return self._config.get("log_file", "logs/file_automator.log")

    def raw(self) -> dict[str, Any]:
        """Return the full raw config dictionary (read-only copy)."""
        return dict(self._config)
