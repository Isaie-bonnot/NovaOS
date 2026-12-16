# UEFI bootstrap — x86-64

The source in this directory is a minimal UEFI application. It is **not** a kernel loader and does not load a NovaOS kernel yet.

## Build requirements

On Debian/Ubuntu:

```sh
sudo apt update
sudo apt install build-essential gnu-efi binutils make qemu-system-x86 ovmf
```

Build from the repository root:

```sh
make efi-x86_64
```

Expected output: `build/x86_64/BOOTX64.EFI`.

GNU-EFI paths vary by distribution. Override `EFI_CRT`, `EFI_LDS`, `EFI_LIBDIR`, `EFI_INC`, or `EFI_ARCH_INC` if needed.

## Run in QEMU with OVMF

After building:

```sh
make run-uefi-x86_64
```

The helper script:
1. Finds the OVMF code and variable templates in common Debian/Ubuntu locations.
2. Copies the EFI application to the removable-media path `EFI/BOOT/BOOTX64.EFI`.
3. Copies the variable template into `build/` so the installed template is not modified.
4. Starts a QEMU x86-64 virtual machine with networking disabled.

If OVMF is installed elsewhere, provide the paths:

```sh
OVMF_CODE=/path/to/OVMF_CODE.fd OVMF_VARS=/path/to/OVMF_VARS.fd make run-uefi-x86_64
```

A successful run should display:

- NovaOS UEFI bootstrap
- Firmware entry: OK
- Kernel loading: not implemented yet

The GNU-EFI compilation and EFI artifact-format check run automatically in GitHub Actions. The QEMU/OVMF launch remains a separate manual test; it is **not claimed as passed** until the firmware has actually launched the application and its output has been observed.

## Scope

This milestone verifies only that UEFI can launch the NovaOS EFI application and that the firmware console works. Kernel loading, memory-map handoff, and hardware initialization are future work.
