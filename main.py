"""
main.py
-------
Top-level entry point.  Delegates entirely to the CLI module.

Usage::

    python main.py ~/Downloads
    python main.py ~/Downloads --dry-run
"""

import sys

from src.cli import main

if __name__ == "__main__":
    sys.exit(main())
