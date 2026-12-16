# NovaOS

[![NovaOS quality checks](https://github.com/Isaie-bonnot/NovaOS/actions/workflows/quality.yml/badge.svg)](https://github.com/Isaie-bonnot/NovaOS/actions/workflows/quality.yml)

**NovaOS** is an independent operating-system project built from scratch, with the long-term goal of using the **NOVA** programming language across its system software.

> **Project status:** early bootstrap stage. The x86-64 UEFI application compiles successfully, and a test-only build has been launched successfully by QEMU + OVMF in CI. The normal application has not yet had its visible console output manually checked, and NovaOS is not a bootable operating system.

## Vision

- A hybrid kernel: a small privileged core with services moved to user space where practical.
- UEFI boot support.
- Planned CPU targets: x86-64 first, then AArch64 (ARM64).
- Native applications and system services.
- NOVA as the intended system-level language, introduced progressively as its compiler and runtime become usable.

## Important implementation rule

The first boot and kernel components will use a small C bootstrap layer. NOVA cannot safely replace that layer until a working compiler, ABI, runtime, and low-level toolchain exist. The project will progressively move suitable components to NOVA rather than claiming self-hosting prematurely.

## Planned repository layout

The following directories describe the intended architecture; not all are implemented yet.

| Path | Purpose |
|---|---|
| `boot/` | Firmware entry and boot protocol |
| `kernel/` | Kernel core and architecture-specific code |
| `hal/` | Hardware abstraction |
| `system/` | User-space services and system interfaces |
| `runtime/` | NOVA runtime and system integration |
| `desktop/` | Window management and graphical environment |
| `apps/` | First-party applications |
| `sdk/` | Developer headers and tools |
| `tests/` | Automated and low-level tests |
| `tools/` | Build and development utilities |
| `docs/` | Architecture, roadmap, and engineering decisions |

## Current milestone

**M1 — x86-64 UEFI proof of life**

- [x] Minimal EFI application source.
- [x] GNU-EFI compilation verified in GitHub Actions.
- [x] Output checked as a PE32+ x86-64 EFI application.
- [x] Build artifact uploaded by CI for seven days.
- [x] Launch a test-only build under QEMU + OVMF and reach the application marker (CI smoke test).
- [ ] Visually verify the firmware-console message and normal return to firmware.

The EFI program does not load a kernel. The boot protocol, boot manager, kernel, memory management, and desktop are still design or future implementation work.

See:
- [Architecture](docs/ARCHITECTURE.md)
- [NOVA kernel integration gate](docs/NOVA_KERNEL_INTEGRATION.md)
- [Roadmap](docs/ROADMAP.md)
- [Engineering decisions](docs/DECISIONS.md)
- [UEFI bootstrap notes](boot/uefi/README.md)
- [Build instructions](docs/BUILDING.md)
- [Boot test matrix](docs/BOOT_TEST_MATRIX.md)

## Development

The initial build currently targets Linux with GNU-EFI installed. Run `make check` for repository checks, `make efi-x86_64` to build the normal EFI application, and `make test-uefi-qemu` to run the test-only firmware execution check. See the build instructions for dependencies and limitations.

## Project principles

1. Keep the code readable and documented.
2. Make each milestone buildable and testable before adding complexity.
3. Do not confuse directory scaffolding with implemented features.
4. Keep architecture-independent code separate from CPU-specific code.
5. Document design decisions before they become difficult to change.

## Related project

The NOVA language specification and implementation live in the separate [NOVA repository](https://github.com/Isaie-bonnot/NOVA).
