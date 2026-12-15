# NovaOS

**NovaOS** is an independent operating-system project built from scratch, with the long-term goal of using the **NOVA** programming language across its system software.

> **Project status:** early architecture and bootstrap stage. NovaOS is not yet a bootable operating system.

## Vision

- A hybrid kernel: a small privileged core with services moved to user space where practical.
- UEFI boot support.
- Planned CPU targets: x86-64 first, then AArch64 (ARM64).
- Native applications and system services.
- NOVA as the intended system-level language, introduced progressively as its compiler and runtime become usable.

## Important implementation rule

The first boot and kernel components will use a small C bootstrap layer. NOVA cannot safely replace that layer until a working compiler, ABI, runtime, and low-level toolchain exist. The project will progressively move suitable components to NOVA rather than claiming self-hosting prematurely.

## Repository map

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

**M0 — repository and UEFI bootstrap preparation**

The first executable milestone is a minimal x86-64 UEFI application that can be built with a suitable GNU-EFI toolchain and launched by UEFI firmware or a virtual machine. This is a firmware test program, not yet a kernel.

See:
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Engineering decisions](docs/DECISIONS.md)
- [UEFI bootstrap notes](boot/uefi/README.md)

## Development

The build files currently target Linux with GNU-EFI installed. See the UEFI README for dependencies and limitations.

## Project principles

1. Keep the code readable and documented.
2. Make each milestone buildable and testable before adding complexity.
3. Do not confuse directory scaffolding with implemented features.
4. Keep architecture-independent code separate from CPU-specific code.
5. Document design decisions before they become difficult to change.

## Related project

The NOVA language specification and implementation live in the separate [NOVA repository](https://github.com/Isaie-bonnot/NOVA).
