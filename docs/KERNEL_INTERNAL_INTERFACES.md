# Kernel Internal Interfaces Design

**Status:** design draft only — no stable kernel-internal interface or implementation exists.  
**Scope:** the contracts between NovaOS kernel subsystems, with emphasis on keeping architecture-specific code separate from shared NOVA code.

## 1. Design goals

Kernel interfaces should:
- Make ownership and lifetime explicit.
- Keep hardware-specific details behind narrow abstractions.
- Avoid circular dependencies between subsystems.
- Make failures explicit through documented result types.
- Be testable independently where possible.
- Remain compatible with NOVA's verified language and compiler capabilities.

This document defines responsibilities and contracts, not NOVA syntax or source code.

## 2. Layering

The kernel is organized conceptually into these layers:

1. **Architecture layer:** CPU startup, privileged instructions, page-table operations, context switching, interrupt entry, and low-level atomics.
2. **Core layer:** memory management, scheduler, synchronization, process model, and kernel object lifetime.
3. **Device layer:** device discovery, driver registration, resource assignment, and interrupt routing.
4. **Kernel services layer:** system-call dispatch, IPC primitives, timers, and diagnostics.
5. **User-space boundary:** validated requests and controlled handles exposed to processes.

Shared core code must not directly depend on a specific motherboard, controller, or firmware implementation.

## 3. Interface conventions

Every internal interface must document:
- Caller and callee responsibilities.
- Preconditions and postconditions.
- Ownership of passed objects and buffers.
- Whether the call may block or allocate memory.
- Which lock or execution context is required.
- Error conditions and recovery behavior.
- Whether the interface is stable, experimental, or architecture-private.

Avoid implicit global state. Dependencies should be passed through explicit subsystem objects or initialization context.

## 4. Initialization and dependency order

Subsystem initialization should use declared dependencies rather than incidental source-file order.

The initial dependency chain is:

1. Architecture entry and early diagnostics.
2. Boot-information validation.
3. Physical memory discovery and allocator.
4. Virtual memory and kernel mappings.
5. Interrupt and exception infrastructure.
6. Timer source and scheduler.
7. Kernel object and handle infrastructure.
8. Device model and essential drivers.
9. Process and user-mode support.
10. System-call and IPC interfaces.

A subsystem must publish readiness only after its invariants hold. Failed initialization must return a diagnosable error and prevent dependent subsystems from starting.

## 5. Memory and object ownership

- Kernel allocations have explicit owners and lifetimes.
- Physical pages and virtual mappings are distinct resources.
- Shared buffers require documented mapping and revocation rules.
- Kernel objects are referenced through typed internal references or validated handles at the user boundary.
- Reference counts, where used, must define overflow and final-release behavior.
- Interrupt context must not call operations that may block or perform unbounded allocation.

The exact ownership model must align with NOVA's real type, borrowing, and memory-management capabilities.

## 6. Synchronization and execution contexts

The kernel distinguishes:
- Thread context, where blocking may be permitted.
- Interrupt context, where work must remain bounded and non-blocking.
- Early-boot context, where scheduler and allocator services may not yet exist.

Each lock must document its permitted contexts and lock ordering. Subsystems should minimize nested locks and never wait for a thread while holding a lock that the thread may need.

Long-running work triggered by interrupts should be deferred to a worker or service context.

## 7. Error and panic policy

Recoverable subsystem failures use explicit error results. A panic is reserved for violated kernel invariants or unrecoverable corruption.

Diagnostics should include subsystem identity, error category, and relevant state without exposing secrets or user data unnecessarily.

The kernel must avoid continuing with partially initialized critical subsystems.

## 8. Architecture boundary

Architecture-specific operations are exposed through a small internal interface:
- CPU initialization.
- Interrupt controller setup and dispatch hooks.
- Page-table and address-space operations.
- Timer programming and clock reads.
- Context save/restore and thread switching.
- CPU-local storage and synchronization primitives.

The interface must not leak architecture register layouts into shared scheduler or memory-management policy unless explicitly required by a documented contract.

## 9. Testing strategy

- Unit tests for initialization dependency validation.
- Mock-backed tests for subsystem contracts.
- Ownership and lifetime tests for kernel objects.
- Lock-order and invalid-context assertions in debug builds.
- Fault-injection tests for subsystem initialization failures.
- Architecture conformance tests for each supported target.
- Build-time checks that shared modules do not import architecture-private interfaces.

## 10. Staged implementation

1. Inventory the actual NOVA language features needed by kernel modules.
2. Define stable result, ownership, and initialization patterns supported by NOVA.
3. Specify architecture interface v1 for x86-64.
4. Implement host-testable interface logic where feasible.
5. Add debug assertions for context and lock rules.
6. Integrate subsystems incrementally after the first NOVA kernel entry works.

## 11. Open decisions

- Which NOVA abstractions can express ownership and error propagation cleanly?
- How should per-CPU state be represented?
- Which synchronization primitives are available without runtime support?
- How should kernel modules be linked: one image or separately linked components?
- What minimum debug instrumentation is affordable in early boot?

Do not freeze these interfaces until the NOVA compiler and first kernel build can validate them.
