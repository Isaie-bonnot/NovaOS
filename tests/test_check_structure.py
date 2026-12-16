"""Unit tests for required repository structure validation."""

import tempfile
import unittest
from pathlib import Path

from tools.check_structure import REQUIRED_FILES, find_missing_files


class FindMissingFilesTests(unittest.TestCase):
    def test_reports_all_required_files_for_empty_root(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(find_missing_files(Path(directory)), list(REQUIRED_FILES))

    def test_passes_when_all_required_files_exist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in REQUIRED_FILES:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("test", encoding="utf-8")
            self.assertEqual(find_missing_files(root), [])

    def test_reports_only_the_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for relative in REQUIRED_FILES[:-1]:
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("test", encoding="utf-8")
            self.assertEqual(find_missing_files(root), [REQUIRED_FILES[-1]])


if __name__ == "__main__":
    unittest.main()
