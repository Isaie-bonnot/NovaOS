#!/usr/bin/env python3
"""Validate local Markdown links and roadmap document references."""

from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
ROADMAP_REFERENCES = re.compile(r"docs/[A-Z0-9_./-]+\.md")


def markdown_files(root=ROOT):
    """Return all project Markdown files covered by the link checker."""
    candidates = [root / "README.md", root / "CONTRIBUTING.md"]
    candidates.extend((root / "docs").rglob("*.md"))
    candidates.extend((root / "boot").rglob("*.md"))
    return sorted(path for path in candidates if path.is_file())


def local_target(source, raw_target):
    """Resolve a local Markdown target, ignoring external and anchor-only links."""
    target = raw_target.strip().split()[0].strip("<>")
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    decoded = unquote(parsed.path)
    return (source.parent / decoded).resolve()


def validate_repository(root=ROOT):
    """Return (errors, checked_link_count) for the documentation under root."""
    root = root.resolve()
    errors = []
    checked_links = 0

    for source in markdown_files(root):
        text = source.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(text):
            raw_target = match.group(1)
            target = local_target(source, raw_target)
            if target is None:
                continue
            checked_links += 1
            try:
                target.relative_to(root)
            except ValueError:
                relative = source.relative_to(root)
                errors.append(f"{relative}: local link escapes repository: {raw_target}")
                continue
            if not target.is_file():
                relative = source.relative_to(root)
                errors.append(f"{relative}: missing local link target: {raw_target}")

    roadmap = root / "docs" / "ROADMAP.md"
    if roadmap.is_file():
        roadmap_text = roadmap.read_text(encoding="utf-8")
        for referenced in ROADMAP_REFERENCES.findall(roadmap_text):
            if not (root / referenced).is_file():
                errors.append(
                    f"docs/ROADMAP.md: referenced document does not exist: {referenced}"
                )

    return errors, checked_links


def main():
    errors, checked_links = validate_repository()
    if errors:
        print("NovaOS documentation check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"NovaOS documentation check passed ({checked_links} local links checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
