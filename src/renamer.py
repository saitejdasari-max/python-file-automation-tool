"""
renamer.py
----------
Handles all filename transformation logic in one isolated class.

Design Decision:
    Keeping renaming isolated from the organizer makes it independently
    testable and easy to extend (e.g. adding a regex-based sanitisation
    step) without touching move/copy logic.
"""

import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


class FileRenamer:
    """
    Applies a configurable transformation pipeline to a filename.

    Transformations (applied in order if enabled):
        1. Replace spaces with a custom character (default ``_``).
        2. Convert the stem to lowercase.
        3. Prepend a timestamp (``YYYYMMDD_HHMMSS_``).
        4. Sanitise characters that are invalid on Windows/Linux/macOS.

    Args:
        options (dict[str, Any]): Rename options from ``ConfigManager``.

    Example options dict::

        {
            "add_timestamp": False,
            "lowercase": True,
            "replace_spaces": True,
            "space_replacement": "_"
        }
    """

    # Characters forbidden in filenames across major operating systems
    _ILLEGAL_CHARS_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

    def __init__(self, options: dict[str, Any]) -> None:
        self._add_timestamp: bool = options.get("add_timestamp", False)
        self._lowercase: bool = options.get("lowercase", False)
        self._replace_spaces: bool = options.get("replace_spaces", True)
        self._space_replacement: str = options.get("space_replacement", "_")

    def rename(self, filename: str) -> str:
        """
        Apply the transformation pipeline to *filename*.

        Args:
            filename (str): Original filename including extension.

        Returns:
            str: Transformed filename. Returns *filename* unchanged if all
                 transformations are disabled.
        """
        path = Path(filename)
        stem = path.stem
        suffix = path.suffix  # Preserves original case of extension

        stem = self._sanitise(stem)

        if self._replace_spaces:
            stem = stem.replace(" ", self._space_replacement)

        if self._lowercase:
            stem = stem.lower()

        if self._add_timestamp:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            stem = f"{ts}_{stem}"

        new_name = f"{stem}{suffix}"

        if new_name != filename:
            logger.debug("Renamed: '%s' → '%s'", filename, new_name)

        return new_name

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _sanitise(self, stem: str) -> str:
        """Strip or replace characters that are illegal in filenames."""
        sanitised = self._ILLEGAL_CHARS_RE.sub("_", stem)
        # Collapse multiple consecutive underscores/spaces into one
        sanitised = re.sub(r"_{2,}", "_", sanitised)
        return sanitised.strip("_. ")
