"""
test_config_manager.py
----------------------
Unit tests for ConfigManager.
"""

import json
import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager


class TestConfigManagerDefaults:
    """ConfigManager should work even without a config file."""

    def test_default_folder_mappings_present(self, tmp_path):
        cm = ConfigManager.__new__(ConfigManager)
        cm.__init__(config_path=None)
        mappings = cm.get_folder_mappings()
        assert "Images" in mappings
        assert "Videos" in mappings
        assert "PDFs" in mappings
        assert "Code" in mappings

    def test_default_duplicate_strategy_is_rename(self):
        cm = ConfigManager(config_path=None)
        assert cm.get_duplicate_strategy() == "rename"

    def test_default_log_level_is_info(self):
        cm = ConfigManager(config_path=None)
        assert cm.get_log_level() == "INFO"


class TestConfigManagerFromFile:
    """ConfigManager should correctly load and merge a JSON file."""

    def test_loads_custom_folder_mappings(self, tmp_path):
        config_data = {
            "folder_mappings": {
                "MyImages": [".png", ".jpg"],
                "Misc": [],
            },
            "duplicate_strategy": "skip",
        }
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps(config_data))

        cm = ConfigManager(config_path=str(config_file))
        assert "MyImages" in cm.get_folder_mappings()
        assert cm.get_duplicate_strategy() == "skip"

    def test_raises_on_missing_explicit_path(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            ConfigManager(config_path=str(tmp_path / "nonexistent.json"))

    def test_raises_on_invalid_json(self, tmp_path):
        bad_file = tmp_path / "bad.json"
        bad_file.write_text("{ not valid json }")
        with pytest.raises(json.JSONDecodeError):
            ConfigManager(config_path=str(bad_file))

    def test_partial_config_merges_with_defaults(self, tmp_path):
        """A config file with only some keys should merge, not replace, defaults."""
        partial = {"duplicate_strategy": "overwrite"}
        config_file = tmp_path / "partial.json"
        config_file.write_text(json.dumps(partial))

        cm = ConfigManager(config_path=str(config_file))
        # Custom key applied
        assert cm.get_duplicate_strategy() == "overwrite"
        # Default keys still present
        assert cm.get_log_level() == "INFO"
        assert "Images" in cm.get_folder_mappings()

    def test_extension_values_are_lowercase(self, tmp_path):
        """Extensions should already be lowercase in the default config."""
        cm = ConfigManager(config_path=None)
        for extensions in cm.get_folder_mappings().values():
            for ext in extensions:
                assert ext == ext.lower(), f"Extension not lowercase: {ext}"

    def test_raw_returns_dict(self):
        cm = ConfigManager(config_path=None)
        raw = cm.raw()
        assert isinstance(raw, dict)
        assert "folder_mappings" in raw
