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

## DEC-005 — NOVA as the intended system language

**Decision:** NOVA is the intended language for system software and native applications over time.

**Reason:** It is a core goal of the project. However, the compiler, ABI, freestanding support, and runtime must mature before NOVA can replace bootstrap C and assembly.

## DEC-006 — Real milestones over empty scaffolding

**Decision:** A folder or placeholder file does not count as an implemented subsystem.

**Reason:** Progress must be measurable through working code, builds, and tests.

## How to change a decision

When changing a decision, add its replacement below with:
- The date
- The new decision
- The reason
- The impact on existing code

Do not silently rewrite an architectural decision after other components depend on it.
