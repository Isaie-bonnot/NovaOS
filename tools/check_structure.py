#!/usr/bin/env python3
"""Check that the initial NovaOS source tree contains its required files."""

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
    "tools/check_docs.py",
    "tests/test_check_docs.py",
    "docs/BOOT_MANAGER_DESIGN.md",
    "docs/TESTING_STRATEGY.md",
    "docs/BOOT_TEST_MATRIX.md",
    "docs/RELEASE_ENGINEERING.md",
)

missing = [name for name in REQUIRED_FILES if not (ROOT / name).is_file()]

if missing:
    print("NovaOS structure check failed:")
    for name in missing:
        print(f"  missing: {name}")
    sys.exit(1)

print("NovaOS structure check passed.")
