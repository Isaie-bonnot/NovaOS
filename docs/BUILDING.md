# Building NovaOS

## Current support

The current target is a minimal x86-64 UEFI application. NovaOS is not yet a complete operating system and does not load a kernel.

## Dependencies

On Debian/Ubuntu:

```sh
sudo apt update
sudo apt install build-essential gnu-efi binutils make python3 qemu-system-x86 ovmf
```

## Validate the repository

```sh
make check
```

This runs:
- required-file and repository-structure checks;
- local Markdown link and roadmap-reference validation;
- unit tests for the documentation-link checker and repository structure checker.

To run only the tooling unit tests:

```sh
make test
```

These checks validate repository tooling and documentation. The GitHub Actions workflow also installs GNU-EFI and attempts a real x86-64 EFI build on every push and pull request. It checks that the result is a PE32+ x86-64 EFI application, then separately launches a test-only build under QEMU + OVMF to verify firmware-to-application execution. It uploads the normal EFI file with a provenance manifest (commit, run ID, build time, tool versions, and SHA-256 digest) for seven days. These checks do not prove that the normal application has been visually inspected on a physical display or that NovaOS loads a kernel.

## Build the UEFI application

```sh
make efi-x86_64
```

The EFI executable is written to `build/x86_64/BOOTX64.EFI`.

If GNU-EFI files are installed in non-standard locations, override the corresponding Make variables. For example:

```sh
make efi-x86_64 EFI_CRT=/path/to/crt0-efi-x86_64.o EFI_LDS=/path/to/elf_x86_64_efi.lds
```

## Run the firmware test

```sh
make run-uefi-x86_64
```

The helper uses QEMU and OVMF, puts the executable at the standard removable-media path, and starts the virtual machine without networking. If the OVMF files are not in common Debian/Ubuntu locations, set `OVMF_CODE` and `OVMF_VARS` to their paths. See [the UEFI notes](../boot/uefi/README.md).

## Automated firmware execution smoke test

```sh
make test-uefi-qemu
```

This builds a separate test-only EFI application and launches it with QEMU + OVMF. The test variant writes to QEMU's `isa-debug-exit` device after library initialization and firmware-console output; the normal `BOOTX64.EFI` does not contain this test hook. A successful test therefore verifies that firmware reached the NovaOS application, but does not yet verify visible console output on a physical display.

The QEMU test uses the emulator's `max` CPU model so it exposes the instruction features used by the distribution-provided GNU-EFI libraries. This is a test-environment setting, not a finalized minimum CPU requirement for NovaOS hardware support.

## Clean

```sh
make clean
```

## Not implemented yet

- A separate kernel image and kernel loading
- Memory-map and framebuffer handoff
- Kernel linker script and entry point
- Interrupt, memory-management, or scheduler initialization
- ARM64 boot
- NOVA compilation inside NovaOS
