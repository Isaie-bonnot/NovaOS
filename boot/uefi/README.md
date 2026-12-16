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

The GNU-EFI compilation, EFI artifact-format check, and a test-only QEMU/OVMF firmware launch run automatically in GitHub Actions. The automated launch test has passed. The normal interactive QEMU run remains useful for visually checking the console text, which CI does not assert.

## Automated QEMU execution check

The CI workflow also runs `make test-uefi-qemu`. This builds a separate test-only copy of the EFI application and uses QEMU's `isa-debug-exit` device as an execution marker. The marker is compiled only when `NOVAOS_QEMU_TEST` is defined; it is not present in the normal EFI application. This checks that OVMF reaches the application and that the initialization and console-output calls complete. It does not assert the exact text rendered on a physical display.

QEMU uses the emulator's `max` CPU model so it exposes the instruction features used by the distribution-provided GNU-EFI libraries. This is a test-environment setting, not a finalized minimum CPU requirement for NovaOS hardware support.

## Scope

The automated milestone verifies firmware launch and completion of the firmware-console API calls. Visual confirmation of the displayed text remains a manual check. Kernel loading, memory-map handoff, and hardware initialization are future work.
