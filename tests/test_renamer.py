"""
test_renamer.py
---------------
Unit tests for FileRenamer transformation pipeline.
"""

import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.renamer import FileRenamer


def make_renamer(**overrides) -> FileRenamer:
    """Helper: create a FileRenamer with all options disabled by default."""
    defaults = {
        "add_timestamp": False,
        "lowercase": False,
        "replace_spaces": False,
        "space_replacement": "_",
    }
    defaults.update(overrides)
    return FileRenamer(defaults)


class TestNoTransformations:
    def test_unchanged_when_all_disabled(self):
        r = make_renamer()
        assert r.rename("MyFile.txt") == "MyFile.txt"

    def test_extension_preserved(self):
        r = make_renamer()
        assert r.rename("report.PDF").endswith(".PDF")


class TestSpaceReplacement:
    def test_spaces_replaced_with_underscore(self):
        r = make_renamer(replace_spaces=True, space_replacement="_")
        assert r.rename("my file.txt") == "my_file.txt"

    def test_spaces_replaced_with_dash(self):
        r = make_renamer(replace_spaces=True, space_replacement="-")
        assert r.rename("my file.txt") == "my-file.txt"

    def test_no_replacement_when_disabled(self):
        r = make_renamer(replace_spaces=False)
        assert r.rename("my file.txt") == "my file.txt"

    def test_multiple_spaces_each_replaced(self):
        r = make_renamer(replace_spaces=True, space_replacement="_")
        assert r.rename("a b c.txt") == "a_b_c.txt"


class TestLowercase:
    def test_stem_lowercased(self):
        r = make_renamer(lowercase=True)
        assert r.rename("MyFile.TXT") == "myfile.TXT"  # only stem lowercased

    def test_no_change_when_disabled(self):
        r = make_renamer(lowercase=False)
        assert r.rename("MyFile.txt") == "MyFile.txt"


class TestTimestamp:
    def test_timestamp_prefix_added(self):
        r = make_renamer(add_timestamp=True)
        result = r.rename("file.txt")
        # Should match YYYYMMDD_HHMMSS_file.txt
        import re
        assert re.match(r"\d{8}_\d{6}_file\.txt", result)

    def test_no_timestamp_when_disabled(self):
        r = make_renamer(add_timestamp=False)
        assert r.rename("file.txt") == "file.txt"


class TestSanitisation:
    def test_illegal_characters_replaced(self):
        r = make_renamer()
        result = r.rename('fi<le>.txt')
        assert "<" not in result
        assert ">" not in result

    def test_colon_removed(self):
        r = make_renamer()
        result = r.rename("file:name.txt")
        assert ":" not in result

    def test_filename_without_extension(self):
        r = make_renamer(replace_spaces=True)
        assert r.rename("no ext") == "no_ext"


class TestCombinedTransformations:
    def test_spaces_and_lowercase(self):
        r = make_renamer(replace_spaces=True, lowercase=True)
        assert r.rename("My Document.pdf") == "my_document.pdf"
