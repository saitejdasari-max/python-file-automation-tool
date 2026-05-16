"""
cli.py
------
Command-line interface built with argparse.

Design Decision:
    The CLI layer is intentionally thin — it only parses arguments, wires
    up dependencies, and delegates to ``FileOrganizer``.  No business
    logic lives here, which keeps the core library usable as a Python API
    without going through the CLI.
"""

import argparse
import sys

from .config_manager import ConfigManager
from .file_organizer import FileOrganizer
from .logger_setup import setup_logger


def build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="file-automator",
        description=(
            "🗂  File Automator — Automatically organise files into categorised folders.\n\n"
            "Examples:\n"
            "  file-automator ~/Downloads\n"
            "  file-automator ~/Downloads --target ~/Organised --dry-run\n"
            "  file-automator ~/Desktop --config my_config.json --log-level DEBUG\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "source",
        metavar="SOURCE_DIR",
        help="Directory to scan and organise.",
    )

    parser.add_argument(
        "--target",
        metavar="TARGET_DIR",
        default=None,
        help=(
            "Root directory where organised folders will be created. "
            "Defaults to SOURCE_DIR if omitted."
        ),
    )

    parser.add_argument(
        "--config",
        metavar="CONFIG_FILE",
        default=None,
        help="Path to a custom JSON configuration file.",
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help=(
            "Simulate the operation without moving any files. "
            "Prints what would happen and exits."
        ),
    )

    parser.add_argument(
        "--log-level",
        metavar="LEVEL",
        default=None,
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Override the log level (DEBUG | INFO | WARNING | ERROR).",
    )

    parser.add_argument(
        "--log-file",
        metavar="LOG_FILE",
        default=None,
        help="Override the log file path.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="file-automator 1.0.0",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """
    CLI entry point.

    Args:
        argv: Argument list (defaults to ``sys.argv[1:]``). Useful for
              testing without spawning a subprocess.

    Returns:
        int: Exit code — 0 on success, 1 on error.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    # Load config first so we can derive log settings
    try:
        config = ConfigManager(config_path=args.config)
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] Configuration error: {exc}", file=sys.stderr)
        return 1

    log_level = args.log_level or config.get_log_level()
    log_file = args.log_file or config.get_log_file()

    setup_logger(log_file=log_file, log_level=log_level)

    # Run organizer
    try:
        organizer = FileOrganizer(config_manager=config, dry_run=args.dry_run)
        stats = organizer.organize(source_dir=args.source, target_dir=args.target)
    except (FileNotFoundError, NotADirectoryError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n[ABORTED] Operation cancelled by user.", file=sys.stderr)
        return 1

    print(stats.detailed_report(dry_run=args.dry_run))
    return 0


if __name__ == "__main__":
    sys.exit(main())
