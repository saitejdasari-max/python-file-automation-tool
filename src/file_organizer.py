"""
file_organizer.py
-----------------
Core engine responsible for scanning, categorizing, renaming, and moving files.

Design Decision:
    Implemented as a class (FileOrganizer) to encapsulate state (config, stats, dry_run flag)
    cleanly across all operations without relying on global variables.
"""

import hashlib
import json
import logging
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

from .config_manager import ConfigManager
from .models import FileAction, OrganizationStats
from .renamer import FileRenamer

logger = logging.getLogger(__name__)


class FileOrganizer:
    """
    Orchestrates the complete file organization workflow.

    Responsibilities:
        - Scan source directory for files
        - Categorize each file by its extension
        - Delegate renaming logic to FileRenamer
        - Detect and handle duplicates
        - Move (or simulate in dry-run) files to target folders
        - Track statistics throughout the run

    Args:
        config_manager (ConfigManager): Loaded configuration instance.
        dry_run (bool): If True, no files are modified; only actions are logged.
    """

    def __init__(self, config_manager: ConfigManager, dry_run: bool = False) -> None:
        self.config = config_manager
        self.dry_run = dry_run
        self.renamer = FileRenamer(config_manager.get_rename_options())
        self.stats = OrganizationStats()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def organize(self, source_dir: str, target_dir: Optional[str] = None) -> OrganizationStats:
        """
        Entry point: organize all files in *source_dir*.

        Args:
            source_dir (str): Directory to scan for files.
            target_dir (str | None): Destination root. Defaults to source_dir.

        Returns:
            OrganizationStats: Summary of actions taken (or simulated).
        """
        source_path = Path(source_dir).resolve()
        target_path = Path(target_dir).resolve() if target_dir else source_path

        if not source_path.exists():
            raise FileNotFoundError(f"Source directory does not exist: {source_path}")

        if not source_path.is_dir():
            raise NotADirectoryError(f"Source path is not a directory: {source_path}")

        logger.info("Starting organization | source=%s | target=%s | dry_run=%s",
                    source_path, target_path, self.dry_run)

        files = self._scan_files(source_path)
        self.stats.total_files = len(files)
        logger.info("Found %d file(s) to process.", len(files))

        for file_path in files:
            self._process_file(file_path, source_path, target_path)

        logger.info("Organization complete. %s", self.stats.summary())
        return self.stats

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _scan_files(self, directory: Path) -> list[Path]:
        """Return all files (non-recursive) in *directory*, skipping hidden files."""
        return [
            p for p in directory.iterdir()
            if p.is_file() and not p.name.startswith(".")
        ]

    def _categorize(self, file_path: Path) -> str:
        """
        Map a file to its target category folder name.

        Falls back to 'Misc' when the extension is not found in any mapping.
        """
        ext = file_path.suffix.lower()
        for folder, extensions in self.config.get_folder_mappings().items():
            if ext in extensions:
                return folder
        return "Misc"

    def _process_file(self, file_path: Path, source_root: Path, target_root: Path) -> None:
        """End-to-end processing pipeline for a single file."""
        try:
            category = self._categorize(file_path)
            dest_dir = target_root / category
            new_name = self.renamer.rename(file_path.name)
            dest_path = dest_dir / new_name

            # Resolve naming conflicts / duplicates
            dest_path = self._resolve_destination(file_path, dest_path)
            if dest_path is None:
                # Exact duplicate — skip
                return

            action = FileAction(
                source=file_path,
                destination=dest_path,
                category=category,
                is_dry_run=self.dry_run,
            )

            self._execute_action(action)

        except Exception as exc:  # pylint: disable=broad-except
            logger.error("Failed to process '%s': %s", file_path, exc, exc_info=True)
            self.stats.record_error(file_path, str(exc))

    def _resolve_destination(self, source: Path, dest: Path) -> Optional[Path]:
        """
        Handle destination conflicts.

        Strategy (from config):
            - ``rename``  : append an incrementing counter suffix (_1, _2, …)
            - ``skip``    : skip the file if a same-name file exists at dest
            - ``overwrite``: always overwrite

        Returns:
            Resolved destination Path, or None if the file should be skipped
            (exact content duplicate or ``skip`` strategy).
        """
        if not dest.exists():
            return dest

        strategy = self.config.get_duplicate_strategy()

        if strategy == "overwrite":
            logger.debug("Overwrite strategy: will replace '%s'.", dest)
            self.stats.duplicates_overwritten += 1
            return dest

        # Check if content is identical (true duplicate)
        if self._files_are_identical(source, dest):
            logger.info("Exact duplicate skipped: '%s' == '%s'.", source.name, dest)
            self.stats.record_skip(source, "exact duplicate")
            return None

        if strategy == "skip":
            logger.info("Skip strategy: '%s' already exists at destination.", dest.name)
            self.stats.record_skip(source, "file exists (skip strategy)")
            return None

        # Default: rename with counter
        return self._incremental_rename(dest)

    def _incremental_rename(self, dest: Path) -> Path:
        """Append _1, _2, … to *dest* stem until a free path is found."""
        stem = dest.stem
        suffix = dest.suffix
        parent = dest.parent
        counter = 1
        while True:
            candidate = parent / f"{stem}_{counter}{suffix}"
            if not candidate.exists():
                logger.debug("Resolved conflict → '%s'.", candidate.name)
                self.stats.duplicates_renamed += 1
                return candidate
            counter += 1

    @staticmethod
    def _files_are_identical(a: Path, b: Path) -> bool:
        """Return True when both files share the same MD5 digest."""
        return _md5(a) == _md5(b)

    def _execute_action(self, action: FileAction) -> None:
        """Create destination folder and move the file (or simulate)."""
        if not self.dry_run:
            action.destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(action.source), str(action.destination))

        self.stats.record_move(action)
        logger.info(
            "[%s] %s → %s/%s",
            "DRY-RUN" if self.dry_run else "MOVED",
            action.source.name,
            action.category,
            action.destination.name,
        )


# ------------------------------------------------------------------
# Module-level helpers
# ------------------------------------------------------------------

def _md5(path: Path, chunk_size: int = 8192) -> str:
    """Compute the MD5 hex digest of a file efficiently."""
    hasher = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(chunk_size), b""):
            hasher.update(chunk)
    return hasher.hexdigest()
