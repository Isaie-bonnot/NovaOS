"""Unit tests for the Markdown link checker."""

import unittest
from pathlib import Path

from tools.check_docs import local_target


class LocalTargetTests(unittest.TestCase):
    def setUp(self):
        self.source = Path("/repo/docs/guide.md")

    def test_resolves_relative_markdown_link(self):
        self.assertEqual(
            local_target(self.source, "../README.md#overview"),
            Path("/repo/README.md"),
        )

    def test_ignores_external_link(self):
        self.assertIsNone(local_target(self.source, "https://example.com/docs"))

    def test_ignores_anchor_only_link(self):
        self.assertIsNone(local_target(self.source, "#section"))

    def test_decodes_url_escaped_path(self):
        self.assertEqual(
            local_target(self.source, "../docs/Getting%20Started.md"),
            Path("/repo/docs/Getting Started.md"),
        )


if __name__ == "__main__":
    unittest.main()
