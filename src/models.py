"""
models.py
---------
Lightweight dataclasses used as typed value-objects throughout the project.

Design Decision:
    Using dataclasses (rather than plain dicts) gives us free __repr__,
    attribute access, and optional type enforcement — making bugs surface
    at the call site instead of deep inside business logic.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class FileAction:
    """
    Represents a single planned or executed file operation.

    Attributes:
        source      : Absolute path to the original file.
        destination : Absolute path to where the file will be / was moved.
        category    : Target folder name (e.g. 'Images', 'Code').
        is_dry_run  : True when the action was only simulated.
    """

    source: Path
    destination: Path
    category: str
    is_dry_run: bool = False

    @property
    def was_renamed(self) -> bool:
        """True when the file's basename changed during the move."""
        return self.source.name != self.destination.name


@dataclass
class SkippedFile:
    """Records a file that was intentionally not processed."""

    path: Path
    reason: str


@dataclass
class ErrorFile:
    """Records a file that failed processing along with the error message."""

    path: Path
    error: str


@dataclass
class OrganizationStats:
    """
    Accumulates counters and records for a single organizer run.

    All mutation happens through the ``record_*`` methods so that the
    summary report is always consistent.
    """

    total_files: int = 0
    moved: list[FileAction] = field(default_factory=list)
    skipped: list[SkippedFile] = field(default_factory=list)
    errors: list[ErrorFile] = field(default_factory=list)
    duplicates_renamed: int = 0
    duplicates_overwritten: int = 0

    # ------------------------------------------------------------------
    # Mutation helpers
    # ------------------------------------------------------------------

    def record_move(self, action: FileAction) -> None:
        self.moved.append(action)

    def record_skip(self, path: Path, reason: str) -> None:
        self.skipped.append(SkippedFile(path=path, reason=reason))

    def record_error(self, path: Path, error: str) -> None:
        self.errors.append(ErrorFile(path=path, error=error))

    # ------------------------------------------------------------------
    # Computed properties
    # ------------------------------------------------------------------

    @property
    def moved_count(self) -> int:
        return len(self.moved)

    @property
    def skipped_count(self) -> int:
        return len(self.skipped)

    @property
    def error_count(self) -> int:
        return len(self.errors)

    @property
    def categories_used(self) -> set[str]:
        return {a.category for a in self.moved}

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def summary(self) -> str:
        """One-line summary suitable for log output."""
        return (
            f"total={self.total_files} | moved={self.moved_count} | "
            f"skipped={self.skipped_count} | errors={self.error_count} | "
            f"dup_renamed={self.duplicates_renamed} | dup_overwritten={self.duplicates_overwritten}"
        )

    def detailed_report(self, dry_run: bool = False) -> str:
        """
        Multi-line human-readable report printed after each run.

        Args:
            dry_run: Adjusts the header to indicate simulation mode.
        """
        mode = "DRY-RUN SIMULATION" if dry_run else "EXECUTION"
        lines: list[str] = [
            "",
            "=" * 60,
            f"  FILE AUTOMATOR — {mode} REPORT",
            "=" * 60,
            f"  Total files scanned : {self.total_files}",
            f"  Files moved         : {self.moved_count}",
            f"  Files skipped       : {self.skipped_count}",
            f"  Errors encountered  : {self.error_count}",
            f"  Duplicates renamed  : {self.duplicates_renamed}",
            f"  Duplicates replaced : {self.duplicates_overwritten}",
        ]

        if self.categories_used:
            lines.append("")
            lines.append("  Categories populated:")
            # Count per category
            category_counts: dict[str, int] = {}
            for action in self.moved:
                category_counts[action.category] = category_counts.get(action.category, 0) + 1
            for cat, count in sorted(category_counts.items()):
                lines.append(f"    • {cat:<20} {count} file(s)")

        if self.skipped:
            lines.append("")
            lines.append("  Skipped files:")
            for skip in self.skipped:
                lines.append(f"    ⊘ {skip.path.name}  [{skip.reason}]")

        if self.errors:
            lines.append("")
            lines.append("  Errors:")
            for err in self.errors:
                lines.append(f"    ✗ {err.path.name}  [{err.error}]")

        lines.append("=" * 60)
        lines.append("")
        return "\n".join(lines)
