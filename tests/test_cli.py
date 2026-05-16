"""
test_cli.py
-----------
Tests for the CLI argument parser and main() entry point.
"""

import json
import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cli import build_parser, main


class TestArgumentParser:
    def setup_method(self):
        self.parser = build_parser()

    def test_source_required(self):
        with pytest.raises(SystemExit):
            self.parser.parse_args([])

    def test_source_parsed_correctly(self):
        args = self.parser.parse_args(["/some/dir"])
        assert args.source == "/some/dir"

    def test_target_defaults_to_none(self):
        args = self.parser.parse_args(["/src"])
        assert args.target is None

    def test_target_parsed(self):
        args = self.parser.parse_args(["/src", "--target", "/dst"])
        assert args.target == "/dst"

    def test_dry_run_default_false(self):
        args = self.parser.parse_args(["/src"])
        assert args.dry_run is False

    def test_dry_run_flag_sets_true(self):
        args = self.parser.parse_args(["/src", "--dry-run"])
        assert args.dry_run is True

    def test_log_level_choices(self):
        for level in ["DEBUG", "INFO", "WARNING", "ERROR"]:
            args = self.parser.parse_args(["/src", "--log-level", level])
            assert args.log_level == level

    def test_invalid_log_level_exits(self):
        with pytest.raises(SystemExit):
            self.parser.parse_args(["/src", "--log-level", "VERBOSE"])

    def test_config_flag(self):
        args = self.parser.parse_args(["/src", "--config", "my.json"])
        assert args.config == "my.json"


class TestMainFunction:
    def _make_config(self, tmp_path: Path) -> str:
        data = {
            "folder_mappings": {"Images": [".jpg"], "Misc": []},
            "rename_options": {"add_timestamp": False, "lowercase": False,
                               "replace_spaces": True, "space_replacement": "_"},
            "duplicate_strategy": "rename",
            "log_level": "WARNING",
            "log_file": str(tmp_path / "test.log"),
        }
        cfg = tmp_path / "cfg.json"
        cfg.write_text(json.dumps(data))
        return str(cfg)

    def test_returns_zero_on_success(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "photo.jpg").write_text("img")
        cfg = self._make_config(tmp_path)

        exit_code = main([str(src), "--config", cfg])
        assert exit_code == 0

    def test_returns_one_on_missing_source(self, tmp_path):
        cfg = self._make_config(tmp_path)
        exit_code = main([str(tmp_path / "nope"), "--config", cfg])
        assert exit_code == 1

    def test_dry_run_leaves_files_in_place(self, tmp_path):
        src = tmp_path / "src"
        src.mkdir()
        (src / "photo.jpg").write_text("img")
        cfg = self._make_config(tmp_path)

        main([str(src), "--dry-run", "--config", cfg])
        assert (src / "photo.jpg").exists()
        assert not (src / "Images" / "photo.jpg").exists()

    def test_returns_one_on_bad_config(self, tmp_path):
        exit_code = main([str(tmp_path), "--config", str(tmp_path / "missing.json")])
        assert exit_code == 1
