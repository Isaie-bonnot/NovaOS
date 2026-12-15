# NovaOS — Engineering Decisions

This file records decisions that affect the project's long-term structure.

## DEC-001 — Build from scratch

**Decision:** NovaOS is an independent operating-system implementation, not a Linux distribution or desktop theme.

**Reason:** The project goal is to develop the boot process, kernel, system services, runtime, and native applications as NovaOS components.

## DEC-002 — Hybrid kernel

**Decision:** Use a hybrid-kernel design.

**Reason:** Keep essential privileged mechanisms in the kernel while moving suitable higher-level services into isolated user-space processes.

## DEC-003 — UEFI firmware interface

**Decision:** Use UEFI as the firmware boot interface.

**Reason:** It provides a defined modern firmware interface for the planned x86-64 and AArch64 targets.

## DEC-004 — Two CPU architectures, staged implementation

**Decision:** Plan for x86-64 and ARM64, but implement x86-64 first.

**Reason:** A staged approach makes the first boot pipeline easier to debug while preserving architecture separation from the start.

## DEC-005 — NOVA is the primary system language

**Decision:** NOVA is the intended primary language for the kernel, HAL, system services, runtime, desktop, and native applications.

**Reason:** Building an operating system around the user's own language is a core project requirement. The NOVA compiler and runtime must therefore gain freestanding output, a documented ABI, predictable data layout, and low-level interoperability.

**Bootstrap exception:** The earliest UEFI bridge may use minimal C and assembly until NOVA can compile and link suitable freestanding binaries. This exception must not expand into writing the kernel and services in C.

## DEC-006 — Real milestones over empty scaffolding

**Decision:** A folder or placeholder file does not count as an implemented subsystem.

**Reason:** Progress must be measurable through working code, builds, and tests.

## DEC-007 — Language-neutral boot interface

**Decision:** The boot handoff is a versioned binary protocol independent of C or NOVA syntax.

**Reason:** The loader and eventual NOVA kernel must interoperate through stable fixed-width fields and explicit validation rules.

## How to change a decision

When changing a decision, add its replacement below with:
- The date
- The new decision
- The reason
- The impact on existing code

Do not silently rewrite an architectural decision after other components depend on it.
