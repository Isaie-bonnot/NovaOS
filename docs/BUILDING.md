# Building NovaOS

## Current support

The current build target is a minimal **x86-64 UEFI application**. It is not yet a complete operating system and does not load a kernel.

The build instructions currently target a Linux development host with GCC, GNU-EFI, GNU binutils, Make, and Python 3.

## Dependencies

On Debian or Ubuntu:

```sh
sudo apt update
sudo apt install build-essential gnu-efi binutils make python3
```

## Validate the repository

From the repository root:

```sh
make check
```

This checks that the required foundation files are present.

## Build the UEFI application

```sh
make efi-x86_64
```

Expected output:

```text
build/x86_64/BOOTX64.EFI
```

If GNU-EFI files are installed in non-standard locations, override the corresponding Make variables. For example:

```sh
make efi-x86_64 EFI_CRT=/path/to/crt0-efi-x86_64.o EFI_LDS=/path/to/elf_x86_64_efi.lds
```

## Clean generated files

```sh
make clean
```

## What is not supported yet

- A separate NovaOS kernel image
- Loading a kernel from the EFI application
- Memory-map handoff
- A kernel linker script
- Interrupt, memory-management, or scheduler initialization
- ARM64 boot
- NOVA compilation inside the operating system

These are future milestones and should be implemented with explicit interfaces and tests.
