# 🗂 python-file-automation-tool

> A production-level Python CLI tool that automatically organises files into categorised folders — with duplicate handling, intelligent renaming, dry-run mode, and a full logging system.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-green.svg)](tests/)
[![Code Style](https://img.shields.io/badge/style-clean%20OOP-blueviolet.svg)](#architecture-overview)

---

## Table of Contents

- [Features](#features)
- [Demo](#demo)
- [Installation](#installation)
- [Usage](#usage)
- [Configuration](#configuration)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Running Tests](#running-tests)
- [Screenshots](#screenshots)
- [Future Improvements](#future-improvements)
- [License](#license)

---

## Features

| Feature | Details |
|---|---|
| 📁 **Auto-categorisation** | Moves files into `Images`, `Videos`, `PDFs`, `Documents`, `Archives`, `Code`, `Audio`, and `Misc` |
| 🔧 **Smart renaming** | Replace spaces, lowercase, add timestamps — all configurable |
| 🔁 **Duplicate handling** | Strategies: `rename` (default), `skip`, or `overwrite` |
| 🏃 **Dry-run mode** | Preview every action without touching a single file |
| 📊 **Summary report** | Detailed post-run report: counts, categories, skips, errors |
| 📝 **Rotating log file** | File + console logging via Python's `logging` module (5 MB rotation) |
| ⚙️ **JSON config** | Fully customisable extension → folder mappings |
| 🖥️ **CLI interface** | Clean `argparse` CLI with `--help`, `--version`, and all flags |
| 🧪 **Full test suite** | 30+ pytest unit & integration tests |
| 🐍 **Zero dependencies** | Standard library only at runtime |

---

## Demo

```bash
# Before
Downloads/
├── photo_holiday.JPG
├── report Q3.pdf
├── script.py
├── archive.zip
└── video clip.mp4

# Run
$ file-automator ~/Downloads --dry-run

# Dry-run output
============================================================
  FILE AUTOMATOR — DRY-RUN SIMULATION REPORT
============================================================
  Total files scanned : 5
  Files moved         : 5
  Files skipped       : 0
  Errors encountered  : 0
  Duplicates renamed  : 0
  Duplicates replaced : 0

  Categories populated:
    • Archives              1 file(s)
    • Code                  1 file(s)
    • Images                1 file(s)
    • PDFs                  1 file(s)
    • Videos                1 file(s)
============================================================

# After (actual run without --dry-run)
Downloads/
├── Archives/   archive.zip
├── Code/       script.py
├── Images/     photo_holiday.JPG
├── PDFs/       report_Q3.pdf
└── Videos/     video_clip.mp4
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/file-automator.git
cd file-automator
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
# Runtime only (zero deps — nothing to install!)
# For development + testing:
pip install -r requirements.txt
```

### 4. (Optional) Install as a CLI command

```bash
pip install -e .
# Now available globally:
file-automator --help
```

---

## Usage

### Basic usage

```bash
# Organise files in ~/Downloads (in-place)
python main.py ~/Downloads

# Organise into a separate target directory
python main.py ~/Downloads --target ~/Organised

# Use a custom config file
python main.py ~/Downloads --config my_config.json
```

### Dry-run mode (recommended first step)

```bash
# Preview all actions without moving anything
python main.py ~/Downloads --dry-run
```

### Logging control

```bash
# Change log verbosity
python main.py ~/Downloads --log-level DEBUG

# Save logs to a custom file
python main.py ~/Downloads --log-file /var/log/file_automator.log
```

### Full flag reference

```
usage: file-automator [-h] [--target TARGET_DIR] [--config CONFIG_FILE]
                      [--dry-run] [--log-level LEVEL] [--log-file LOG_FILE]
                      [--version]
                      SOURCE_DIR

positional arguments:
  SOURCE_DIR            Directory to scan and organise.

options:
  --target TARGET_DIR   Root directory for organised folders. Defaults to SOURCE_DIR.
  --config CONFIG_FILE  Path to a custom JSON configuration file.
  --dry-run             Simulate without moving files.
  --log-level LEVEL     DEBUG | INFO | WARNING | ERROR
  --log-file LOG_FILE   Override the log file path.
  --version             Show version and exit.
```

---

## Configuration

The tool ships with a default `config/config.json`. You can override any section:

```json
{
  "folder_mappings": {
    "Images":      [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Videos":      [".mp4", ".avi", ".mov", ".mkv", ".wmv"],
    "PDFs":        [".pdf"],
    "Documents":   [".doc", ".docx", ".txt", ".md", ".csv", ".xls", ".xlsx"],
    "Archives":    [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Audio":       [".mp3", ".wav", ".flac", ".aac"],
    "Code":        [".py", ".js", ".ts", ".html", ".css", ".java", ".go"],
    "Misc":        []
  },
  "rename_options": {
    "add_timestamp": false,
    "lowercase":     false,
    "replace_spaces": true,
    "space_replacement": "_"
  },
  "duplicate_strategy": "rename",
  "log_level": "INFO",
  "log_file":  "logs/file_automator.log"
}
```

### Rename options

| Option | Type | Description |
|---|---|---|
| `add_timestamp` | bool | Prepend `YYYYMMDD_HHMMSS_` to each filename |
| `lowercase` | bool | Convert filename stem to lowercase |
| `replace_spaces` | bool | Replace spaces in filenames |
| `space_replacement` | string | Character to use (`_` or `-`) |

### Duplicate strategies

| Strategy | Behaviour |
|---|---|
| `rename` | Append `_1`, `_2`, … until a free name is found |
| `skip` | Leave the file in place if any file with that name exists at the target |
| `overwrite` | Always replace the destination file |

> **Exact duplicates** (same MD5 hash) are always skipped regardless of strategy.

---

## Architecture Overview

```
┌───────────────────────────────────────────────────────────┐
│                         CLI (cli.py)                      │
│   argparse → wires up ConfigManager + FileOrganizer       │
└────────────────────────┬──────────────────────────────────┘
                         │
          ┌──────────────▼─────────────┐
          │    FileOrganizer           │  Core engine
          │  (file_organizer.py)       │  - scan, categorise, move
          └──┬───────────┬─────────────┘
             │           │
   ┌──────────▼───┐  ┌───▼──────────────┐
   │ ConfigManager│  │   FileRenamer    │
   │(config_mgr.py│  │  (renamer.py)    │
   │ JSON → dict  │  │ transformation   │
   └──────────────┘  │    pipeline      │
                     └──────────────────┘
             │
   ┌──────────▼───────────┐
   │   OrganizationStats  │  Value objects (dataclasses)
   │   FileAction         │  (models.py)
   │   SkippedFile / Error│
   └──────────────────────┘
             │
   ┌──────────▼───────────┐
   │   Logger Setup       │  Rotating file + console
   │  (logger_setup.py)   │  (logger_setup.py)
   └──────────────────────┘
```

### Key design decisions

1. **OOP with clear separation of concerns** — Each class has exactly one job. `FileOrganizer` orchestrates; `FileRenamer` transforms names; `ConfigManager` owns all config I/O; `OrganizationStats` owns all reporting.

2. **Dataclasses as value objects** — `FileAction`, `SkippedFile`, and `OrganizationStats` are plain dataclasses. No hidden state, free `__repr__`, trivially serialisable.

3. **Thin CLI layer** — `cli.py` contains no business logic. This means the entire library is importable and testable without going through `argparse`.

4. **Zero runtime dependencies** — Only Python stdlib (`pathlib`, `shutil`, `hashlib`, `logging`, `argparse`, `json`). No pip installs required to run.

5. **Dry-run as first-class citizen** — The `dry_run` flag is threaded through `FileOrganizer` from construction so it never has to be checked in helpers; only `_execute_action` branches on it.

6. **MD5-based duplicate detection** — Content-addressable comparison prevents silently destroying unique files that share a name.

---

## Project Structure

```
file-automator/
├── src/
│   ├── __init__.py          # Public API surface
│   ├── cli.py               # argparse CLI entry point
│   ├── config_manager.py    # JSON config loader + validator
│   ├── file_organizer.py    # Core orchestration engine
│   ├── models.py            # Typed dataclasses (FileAction, Stats)
│   ├── renamer.py           # Filename transformation pipeline
│   └── logger_setup.py      # Rotating log file + console handler
├── tests/
│   ├── __init__.py
│   ├── test_config_manager.py
│   ├── test_renamer.py
│   ├── test_file_organizer.py
│   └── test_cli.py
├── config/
│   └── config.json          # Default configuration
├── logs/                    # Auto-created at runtime
├── docs/                    # (reserved for API docs)
├── main.py                  # Top-level entry point
├── setup.py                 # pip install support
├── pyproject.toml           # pytest + coverage config
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Running Tests

```bash
# Run all tests
pytest

# With coverage report
pytest --cov=src --cov-report=term-missing

# Run a specific test file
pytest tests/test_file_organizer.py -v

# Run tests matching a keyword
pytest -k "duplicate" -v
```

Expected output:
```
tests/test_cli.py            ........ [  8 tests ]
tests/test_config_manager.py ........ [  7 tests ]
tests/test_file_organizer.py ........ [ 14 tests ]
tests/test_renamer.py        ........ [ 10 tests ]
================================= 39 passed in 0.35s =================================
```

---

## Screenshots

> _Add terminal screenshots here after running the tool._

**Dry-run output**
```
[add screenshot: dry_run_output.png]
```

**Actual run output**
```
[add screenshot: run_output.png]
```

**Log file sample**
```
[add screenshot: log_output.png]
```

---

## Future Improvements

- [ ] **Recursive mode** (`--recursive`) to organise nested subdirectories
- [ ] **Watch mode** (`--watch`) using `watchdog` for real-time organisation
- [ ] **Undo support** — store a move manifest as JSON and replay in reverse
- [ ] **GUI frontend** — Tkinter or web-based drag-and-drop interface
- [ ] **YAML config support** alongside JSON
- [ ] **Plugin system** — allow custom categorisation functions via entry points
- [ ] **Cloud support** — S3 / Google Drive targets via pluggable storage backends
- [ ] **GitHub Actions CI** — automated test + lint pipeline on every push
- [ ] **Pre-commit hooks** — ruff + mypy + black on commit

---

## License

[MIT License](LICENSE) — use freely, attribution appreciated.

---

> Built with ❤️ using Python stdlib only. No magic, no bloat.
