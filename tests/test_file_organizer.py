"""
test_file_organizer.py
----------------------
Integration tests for FileOrganizer using a temporary filesystem.

Design Decision:
    All tests use pytest's ``tmp_path`` fixture so they never touch the
    real filesystem and are fully isolated from each other.
"""

import json
import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager
from src.file_organizer import FileOrganizer


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_config(tmp_path: Path, overrides: dict | None = None) -> ConfigManager:
    """Write a minimal config JSON and return a ConfigManager for it."""
    data = {
        "folder_mappings": {
            "Images": [".jpg", ".png"],
            "Documents": [".txt", ".pdf"],
            "Code": [".py"],
            "Misc": [],
        },
        "rename_options": {
            "add_timestamp": False,
            "lowercase": False,
            "replace_spaces": True,
            "space_replacement": "_",
        },
        "duplicate_strategy": "rename",
    }
    if overrides:
        data.update(overrides)

    cfg_file = tmp_path / "config.json"
    cfg_file.write_text(json.dumps(data))
    return ConfigManager(config_path=str(cfg_file))


def create_file(directory: Path, name: str, content: str = "data") -> Path:
    path = directory / name
    path.write_text(content)
    return path


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestOrganizeBasic:
    def test_image_moved_to_images_folder(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "photo.jpg")

        config = make_config(tmp_path)
        organizer = FileOrganizer(config, dry_run=False)
        stats = organizer.organize(str(src))

        assert (src / "Images" / "photo.jpg").exists()
        assert stats.moved_count == 1

    def test_text_file_moved_to_documents(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "readme.txt")

        organizer = FileOrganizer(make_config(tmp_path))
        stats = organizer.organize(str(src))

        assert (src / "Documents" / "readme.txt").exists()
        assert stats.moved_count == 1

    def test_unknown_extension_goes_to_misc(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "weird.xyz")

        organizer = FileOrganizer(make_config(tmp_path))
        organizer.organize(str(src))

        assert (src / "Misc" / "weird.xyz").exists()

    def test_multiple_files_categorised_correctly(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "a.jpg")
        create_file(src, "b.txt")
        create_file(src, "c.py")

        organizer = FileOrganizer(make_config(tmp_path))
        stats = organizer.organize(str(src))

        assert (src / "Images" / "a.jpg").exists()
        assert (src / "Documents" / "b.txt").exists()
        assert (src / "Code" / "c.py").exists()
        assert stats.moved_count == 3

    def test_folders_auto_created(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "img.png")

        organizer = FileOrganizer(make_config(tmp_path))
        organizer.organize(str(src))

        assert (src / "Images").is_dir()


class TestDryRun:
    def test_dry_run_does_not_move_files(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "photo.jpg")

        organizer = FileOrganizer(make_config(tmp_path), dry_run=True)
        stats = organizer.organize(str(src))

        # File should still be in original location
        assert (src / "photo.jpg").exists()
        assert not (src / "Images" / "photo.jpg").exists()

    def test_dry_run_stats_still_recorded(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "photo.jpg")
        create_file(src, "doc.txt")

        organizer = FileOrganizer(make_config(tmp_path), dry_run=True)
        stats = organizer.organize(str(src))

        assert stats.moved_count == 2


class TestDuplicateHandling:
    def test_duplicate_file_renamed_with_counter(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        dest_dir = src / "Images"
        dest_dir.mkdir()

        # Place an existing file at the destination
        (dest_dir / "photo.jpg").write_text("original")
        # Place a different file with same name at source
        create_file(src, "photo.jpg", content="new content")

        organizer = FileOrganizer(make_config(tmp_path))
        organizer.organize(str(src))

        assert (dest_dir / "photo_1.jpg").exists()

    def test_exact_duplicate_is_skipped(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        dest_dir = src / "Images"
        dest_dir.mkdir()

        content = "identical content"
        (dest_dir / "photo.jpg").write_text(content)
        create_file(src, "photo.jpg", content=content)

        organizer = FileOrganizer(make_config(tmp_path))
        stats = organizer.organize(str(src))

        assert stats.skipped_count == 1
        assert not (dest_dir / "photo_1.jpg").exists()

    def test_overwrite_strategy_replaces_file(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        dest_dir = src / "Images"
        dest_dir.mkdir()

        (dest_dir / "photo.jpg").write_text("old")
        create_file(src, "photo.jpg", content="new")

        config = make_config(tmp_path, overrides={"duplicate_strategy": "overwrite"})
        organizer = FileOrganizer(config)
        organizer.organize(str(src))

        assert (dest_dir / "photo.jpg").read_text() == "new"

    def test_skip_strategy_leaves_original(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        dest_dir = src / "Images"
        dest_dir.mkdir()

        (dest_dir / "photo.jpg").write_text("original")
        create_file(src, "photo.jpg", content="different")

        config = make_config(tmp_path, overrides={"duplicate_strategy": "skip"})
        organizer = FileOrganizer(config)
        stats = organizer.organize(str(src))

        assert (dest_dir / "photo.jpg").read_text() == "original"
        assert stats.skipped_count == 1


class TestTargetDirectory:
    def test_separate_target_directory_used(self, tmp_path):
        src = tmp_path / "source"
        target = tmp_path / "organised"
        src.mkdir()

        create_file(src, "image.jpg")

        organizer = FileOrganizer(make_config(tmp_path))
        organizer.organize(str(src), target_dir=str(target))

        assert (target / "Images" / "image.jpg").exists()
        assert not (src / "Images").exists()


class TestErrorHandling:
    def test_nonexistent_source_raises(self, tmp_path):
        organizer = FileOrganizer(make_config(tmp_path))
        with pytest.raises(FileNotFoundError):
            organizer.organize(str(tmp_path / "nonexistent"))

    def test_file_as_source_raises(self, tmp_path):
        file_path = tmp_path / "file.txt"
        file_path.write_text("x")
        organizer = FileOrganizer(make_config(tmp_path))
        with pytest.raises(NotADirectoryError):
            organizer.organize(str(file_path))


class TestStats:
    def test_total_files_count_correct(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        for i in range(5):
            create_file(src, f"file{i}.txt")

        organizer = FileOrganizer(make_config(tmp_path))
        stats = organizer.organize(str(src))

        assert stats.total_files == 5

    def test_categories_used_populated(self, tmp_path):
        src = tmp_path / "source"
        src.mkdir()
        create_file(src, "img.jpg")
        create_file(src, "doc.txt")

        organizer = FileOrganizer(make_config(tmp_path))
        stats = organizer.organize(str(src))

        assert "Images" in stats.categories_used
        assert "Documents" in stats.categories_used
