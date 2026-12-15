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
)

missing = [name for name in REQUIRED_FILES if not (ROOT / name).is_file()]

if missing:
    print("NovaOS structure check failed:")
    for name in missing:
        print(f"  missing: {name}")
    sys.exit(1)

print("NovaOS structure check passed.")
