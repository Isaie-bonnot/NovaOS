# NovaOS — Architecture

**Status:** proposed baseline, subject to change through documented decisions.

## 1. System overview

NovaOS is designed as a from-scratch operating system with a hybrid kernel and a native application model.

The high-level layers are:

1. **Firmware:** UEFI initializes the platform and launches the NovaOS boot application.
2. **Boot layer:** validates the environment, gathers firmware information, and will eventually load the kernel.
3. **Kernel:** owns privileged CPU state, memory management, scheduling, interrupts, and core IPC mechanisms.
4. **HAL:** provides controlled interfaces to architecture and device-specific functionality.
5. **User space:** hosts services such as storage, networking, device management, and the graphical session.
6. **NOVA runtime:** makes the NOVA language usable for system and application development once its ABI and runtime are defined.
7. **Desktop and applications:** native user-facing environment.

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
- A later milestone will define a stable boot handoff structure and load a freestanding kernel image.

The x86-64 and AArch64 implementations must remain separated where their boot protocols, CPU setup, or calling conventions differ.

## 4. CPU support strategy

The project intends to support both x86-64 and ARM64, but implementation will be staged:

- **First:** x86-64, to establish the build and boot pipeline.
- **Next:** AArch64, after architecture-independent interfaces have stabilized.

Shared code must not assume x86-specific page tables, interrupt controllers, registers, or calling conventions.

## 5. NOVA language integration

NOVA is the intended system-level language. Its integration depends on technical prerequisites:

- A documented compiler output format and calling convention
- A stable ABI
- Freestanding compilation support
- A defined memory model
- Runtime initialization rules
- Access to hardware and kernel interfaces through explicit APIs

Until those exist, low-level bootstrap code will use C and architecture-specific assembly where required. NOVA components can be introduced incrementally after the compiler can produce and link suitable binaries.

**Self-hosting is a long-term milestone, not an initial assumption.**

## 6. Repository boundaries

- `boot/`: firmware entry and future loader.
- `kernel/`: privileged core and CPU-specific implementation.
- `hal/`: hardware abstraction interfaces.
- `system/`: user-space services and system APIs.
- `runtime/`: NOVA runtime and language bindings.
- `desktop/`: compositor, window manager, and shell.
- `apps/`: first-party native applications.
- `sdk/`: headers, libraries, and developer tools.
- `tests/`: unit, integration, and emulator tests.
- `tools/`: build helpers and developer utilities.

## 7. Design constraints

- No subsystem is considered implemented solely because its directory exists.
- Interfaces should be documented before multiple components depend on them.
- Privileged code should remain small and auditable.
- Hardware access must be isolated behind architecture or device interfaces.
- Every milestone should include a reproducible test procedure.
