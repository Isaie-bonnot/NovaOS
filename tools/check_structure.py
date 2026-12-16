#!/usr/bin/env python3
"""Check that the NovaOS source tree contains its required foundation files."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = (
    "README.md",
    "Makefile",
    "docs/ARCHITECTURE.md",
    "docs/ROADMAP.md",
    "docs/DECISIONS.md",
    "boot/uefi/main.c",
    "boot/uefi/README.md",
    "tools/run_uefi_qemu.sh",
    "tools/test_uefi_qemu.sh",
    "tools/check_docs.py",
    "tests/test_check_docs.py",
    "tests/test_check_structure.py",
    "docs/BOOT_MANAGER_DESIGN.md",
    "docs/TESTING_STRATEGY.md",
    "docs/BOOT_TEST_MATRIX.md",
    "docs/RELEASE_ENGINEERING.md",
)


def find_missing_files(root=ROOT):
    """Return required repository paths that are absent under root."""
    return [name for name in REQUIRED_FILES if not (root / name).is_file()]


def main():
    missing = find_missing_files()
    if missing:
        print("NovaOS structure check failed:")
        for name in missing:
            print(f"  missing: {name}")
        return 1

    print("NovaOS structure check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
