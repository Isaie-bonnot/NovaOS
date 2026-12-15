# NovaOS — Architecture

**Status:** proposed baseline, subject to change through documented decisions.

## 1. System overview

NovaOS is designed as a from-scratch operating system with a hybrid kernel and a native application model. NOVA is the intended primary language for the operating system itself.

The high-level layers are:

1. **Firmware:** UEFI initializes the platform and launches the NovaOS EFI application.
2. **Boot layer:** validates the environment, gathers firmware information, and loads the kernel.
3. **Kernel:** owns privileged CPU state, memory management, scheduling, interrupts, and core IPC mechanisms. Its intended implementation language is NOVA.
4. **HAL:** provides controlled interfaces to architecture and device-specific functionality, primarily in NOVA with narrowly scoped assembly.
5. **User space:** hosts services such as storage, networking, device management, and the graphical session, intended to be written in NOVA.
6. **NOVA runtime:** provides language runtime and system integration.
7. **Desktop and applications:** native user-facing environment, intended to use NOVA.

## 2. Kernel model

The selected direction is a **hybrid kernel**.

The kernel will retain mechanisms that require privileged execution or very low-latency coordination. Higher-level services should run in isolated user-space processes when practical.

Potential kernel responsibilities:
- CPU and interrupt initialization
- Physical and virtual memory management
- Thread scheduling
- Process and address-space management
- Inter-process communication primitives
- Capability and access-control enforcement

Potential user-space services:
- Filesystem servers
- Network stack services
- Device-management services
- Audio services
- Session and desktop services

This is a target design, not a claim that these subsystems exist yet.

## 3. Boot and firmware

- Firmware interface: UEFI.
- Initial target: x86-64 UEFI.
- Planned second target: AArch64 (ARM64) UEFI.
- The first milestone is a UEFI application that can be launched by firmware.
- A later milestone defines a stable, versioned boot handoff and loads a separate kernel image.

The earliest firmware bridge may use minimal C and architecture-specific assembly while the NOVA compiler gains freestanding and ABI support. This bridge is temporary and must remain small.

## 4. CPU support strategy

The project intends to support both x86-64 and ARM64, but implementation will be staged:

- **First:** x86-64, to establish the build and boot pipeline.
- **Next:** AArch64, after architecture-independent interfaces have stabilized.

Shared code must not assume x86-specific page tables, interrupt controllers, registers, or calling conventions.

## 5. NOVA language requirement

NOVA is the intended primary language for the kernel, HAL, system services, runtime, desktop, and native applications.

The NOVA toolchain must provide a freestanding target, object-file output, a documented ABI, predictable data layout, fixed-width integer types, runtime initialization control, and explicit hardware/assembly interoperability.

See [NOVA system-language plan](NOVA_FREESTANDING.md) for the requirements and migration stages.

The compiler and ABI are maintained in the separate [NOVA repository](https://github.com/Isaie-bonnot/NOVA). The boot protocol must remain language-neutral so the eventual NOVA kernel can consume it without depending on C-specific structures.

## 6. Repository boundaries

- `boot/`: firmware entry and future loader.
- `kernel/`: privileged core and CPU-specific implementation.
- `hal/`: hardware abstraction interfaces.
- `system/`: user-space services and system APIs.
- `runtime/`: NOVA runtime and system integration.
- `desktop/`: compositor, window manager, and shell.
- `apps/`: first-party native applications.
- `sdk/`: headers, libraries, and developer tools.
- `tests/`: unit, integration, and emulator tests.
- `tools/`: build helpers and developer utilities.
- `docs/`: architecture, roadmap, and engineering decisions.

## 7. Design constraints

- No subsystem is considered implemented solely because its directory exists.
- Interfaces should be documented before multiple components depend on them.
- Privileged code should remain small and auditable.
- Hardware access must be isolated behind architecture or device interfaces.
- Every milestone should include a reproducible test procedure.
- C is a bootstrap/interoperability tool only, not the intended language for the kernel or system services.
