"""Unit tests for Markdown link and roadmap validation."""

import tempfile
import unittest
from pathlib import Path

from tools.check_docs import local_target, validate_repository


class LocalTargetTests(unittest.TestCase):
    def setUp(self):
        self.source = Path("/repo/docs/guide.md")

    def test_resolves_relative_markdown_link(self):
        self.assertEqual(local_target(self.source, "../README.md#overview"), Path("/repo/README.md"))

    def test_ignores_external_link(self):
        self.assertIsNone(local_target(self.source, "https://example.com/docs"))

    def test_ignores_anchor_only_link(self):
        self.assertIsNone(local_target(self.source, "#section"))

    def test_decodes_url_escaped_path(self):
        self.assertEqual(
            local_target(self.source, "../docs/Getting%20Started.md"),
            Path("/repo/docs/Getting Started.md"),
        )


class RepositoryValidationTests(unittest.TestCase):
    def make_repository(self, root):
        (root / "docs").mkdir()
        (root / "README.md").write_text(
            "[Guide](docs/guide.md) and [external](https://example.com).",
            encoding="utf-8",
        )
        (root / "docs" / "guide.md").write_text("Guide.", encoding="utf-8")

    def test_accepts_existing_local_links(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository(root)
            errors, checked = validate_repository(root)
            self.assertEqual(errors, [])
            self.assertEqual(checked, 1)

    def test_reports_missing_local_link(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository(root)
            (root / "README.md").write_text("[Missing](docs/missing.md)", encoding="utf-8")
            errors, checked = validate_repository(root)
            self.assertEqual(checked, 1)
            self.assertTrue(any("missing local link target" in error for error in errors))

    def test_rejects_links_escaping_repository(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository(root)
            (root / "README.md").write_text("[Outside](../outside.md)", encoding="utf-8")
            errors, checked = validate_repository(root)
            self.assertEqual(checked, 1)
            self.assertTrue(any("escapes repository" in error for error in errors))

    def test_checks_roadmap_document_references(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.make_repository(root)
            (root / "docs" / "ROADMAP.md").write_text(
                "- [x] Draft (design only: docs/NOT_PRESENT.md).",
                encoding="utf-8",
            )
            errors, _ = validate_repository(root)
            self.assertTrue(any("NOT_PRESENT.md" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
