#!/usr/bin/env python3
"""Validate local Markdown links and roadmap document references."""

from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
ROADMAP = ROOT / "docs" / "ROADMAP.md"


def markdown_files():
    candidates = [ROOT / "README.md", ROOT / "CONTRIBUTING.md"]
    candidates.extend((ROOT / "docs").rglob("*.md"))
    candidates.extend((ROOT / "boot").rglob("*.md"))
    return sorted(path for path in candidates if path.is_file())


def local_target(source, raw_target):
    target = raw_target.strip().split()[0].strip("<>")
    parsed = urlsplit(target)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    decoded = unquote(parsed.path)
    return (source.parent / decoded).resolve()


def main():
    errors = []
    checked_links = 0

    for source in markdown_files():
        text = source.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(text):
            target = local_target(source, match.group(1))
            if target is None:
                continue
            checked_links += 1
            if not target.is_file():
                relative = source.relative_to(ROOT)
                errors.append(f"{relative}: missing local link target: {match.group(1)}")

    if ROADMAP.is_file():
        roadmap_text = ROADMAP.read_text(encoding="utf-8")
        for referenced in re.findall(r"docs/[A-Z0-9_./-]+\.md", roadmap_text):
            if not (ROOT / referenced).is_file():
                errors.append(f"docs/ROADMAP.md: referenced document does not exist: {referenced}")

    if errors:
        print("NovaOS documentation check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(f"NovaOS documentation check passed ({checked_links} local links checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
