# NovaOS — System Call Interface Design

**Status:** design draft v0.1. This document describes a proposed user/kernel boundary. No system-call entry path or user-space ABI is claimed to be implemented.

## 1. Purpose

System calls provide the controlled interface through which user applications request kernel services. They must remain stable enough for applications and system libraries while allowing internal kernel implementation to evolve.

The design targets x86-64 first. Architecture-specific entry and return code must be isolated behind a common syscall dispatcher. NOVA is the intended primary implementation language once its freestanding and ABI capabilities are verified.

## 2. Design principles

- Validate every argument crossing the privilege boundary.
- Never trust user pointers, lengths, handles, or identifiers.
- Copy or safely map user data using dedicated memory-management helpers.
- Keep the initial syscall surface small.
- Return explicit status values; do not hide failures.
- Do not expose kernel addresses or internal object pointers.
- Enforce process ownership and access rights for every handle.
- Version the user-space ABI deliberately.

## 3. Entry and dispatch

The architecture layer is responsible for entering the kernel from user mode, saving the required CPU state, switching to a trusted kernel execution context, and returning safely.

The generic dispatcher should:
1. identify the requested syscall number;
2. validate the calling context and ABI version where applicable;
3. validate argument count and scalar ranges;
4. resolve handles and permissions;
5. safely access user buffers;
6. invoke the relevant kernel service;
7. translate the result into a defined return convention.

Architecture-specific register assignments and entry instructions must be documented separately for each supported CPU architecture. They must not leak into generic service implementations.

## 4. Initial syscall groups

The first ABI should expose only services required by the first user-space programs.

### Process and thread
- create a process from a validated executable format;
- terminate the calling process;
- yield or wait for scheduling;
- query process/thread identifiers where permitted.

Creation details depend on the executable loader and scheduler designs and must not be exposed before those subsystems exist.

### Memory
- request or release a process virtual-memory region;
- map an approved shared object when supported;
- query permitted memory information.

The kernel must enforce address-space boundaries, alignment, permissions, and overflow-safe range calculations.

### Files and I/O
- open and close a file through a VFS path or directory capability;
- read and write through a validated file handle;
- query metadata and enumerate directories.

Write operations must return a read-only error when the mounted filesystem or device does not support writes.

### Events and waiting
- wait for an event or object;
- receive normalized input events through an authorized handle;
- use timeout values with defined units and overflow checks.

### System information
- retrieve a limited version/build description;
- query monotonic time through a defined clock interface;
- request diagnostic information that is safe for user space.

## 5. Handles and capabilities

User applications must never receive raw kernel pointers. Kernel objects are referenced through process-scoped handles.

A handle record should define:
- object type;
- rights granted;
- owning process or sharing policy;
- generation or stale-handle protection;
- lifecycle state.

The kernel must reject invalid, stale, wrong-type, or unauthorized handles. Handle values should not reveal object addresses or allow a process to guess another process's resources.

A future capability model may make rights transferable in a controlled way. Transfer semantics are not part of the initial ABI.

## 6. User memory validation

All user-memory access must pass through explicit helpers.

For every buffer:
- validate address and length without integer overflow;
- verify the full range belongs to the calling process;
- verify the requested read/write permission;
- handle page-boundary crossings safely;
- define behavior if the buffer becomes unavailable;
- impose sensible maximum lengths.

Do not dereference user pointers directly in generic syscall handlers. For small inputs, copying into kernel-owned memory may be simpler and safer. Larger transfers need a documented pinning or mapping model.

## 7. Errors and return values

The ABI should use a consistent result convention containing either a successful value or a stable error code.

Initial error categories may include:
- invalid argument;
- invalid or stale handle;
- permission denied;
- not found;
- unsupported operation;
- resource exhausted;
- interrupted or timed out;
- I/O failure;
- process or device unavailable.

The exact numeric assignments should be reserved in a central ABI definition and documented before user programs depend on them.

## 8. ABI stability and versioning

The syscall ABI should have an explicit version and documented compatibility policy.

Rules:
- do not silently change the meaning of an existing syscall number;
- add new operations without reinterpreting old arguments;
- define structure sizes and alignment;
- include size/version fields in extensible structures;
- reject unsupported versions cleanly;
- document architecture-specific differences.

The first version may be experimental, but it should still be internally consistent and versioned.

## 9. Security and reliability

- Apply least privilege to every operation.
- Validate all scalar and pointer arguments.
- Avoid time-of-check/time-of-use gaps when resolving paths and handles.
- Bound work performed during a syscall.
- Do not allow blocking operations in interrupt context.
- Ensure process termination releases or invalidates owned handles.
- Avoid returning sensitive kernel diagnostics to unprivileged processes.

Syscall handlers should call kernel services through defined interfaces rather than directly manipulating unrelated subsystem internals.

## 10. Testing strategy

Before the ABI is considered usable, test:
1. valid calls and documented return values;
2. unknown syscall numbers;
3. invalid scalar arguments and integer-overflow cases;
4. null, unmapped, read-only, and boundary-crossing user buffers;
5. stale, wrong-type, and unauthorized handles;
6. process exit while resources remain open;
7. ABI version and structure-size mismatches;
8. service failures and timeout behavior.

Host-side tests should cover pure validation and ABI encoding helpers. Emulator tests are required for the actual privilege transition and return path.

## 11. Implementation order

1. Finalize process, memory, VFS, and event object ownership contracts.
2. Define stable result and error types.
3. Define process-scoped handles and rights.
4. Implement host-testable argument and range validation.
5. Implement architecture-specific entry/return code.
6. Add a minimal dispatcher with one harmless diagnostic call.
7. Add process termination and basic waiting.
8. Add file and memory calls only when their subsystems are functional.
9. Add ABI conformance tests and version documentation.

## 12. NOVA implementation requirements

Before implementing the syscall layer in NOVA, the toolchain must support:
- freestanding compilation and a documented ABI;
- fixed-width integer types and predictable structure layout;
- controlled architecture-specific entry stubs or intrinsics;
- explicit pointer and memory access semantics;
- compiler behavior suitable for privileged code;
- host-testable shared ABI definitions.

No NOVA syntax or compiler feature is assumed by this document. Do not publish placeholder handlers as functional system calls.

## 13. Open decisions

- Exact x86-64 syscall entry mechanism and register convention.
- User-space calling convention and return-value representation.
- Initial syscall number allocation.
- Handle encoding and generation strategy.
- Path-based open versus directory-capability-first access.
- Shared-memory and buffer-pinning policy.
- ABI compatibility policy during early development.
- How architecture-specific entry code is integrated with NOVA.

## 14. Completion criteria

The syscall interface is implemented only when:
- user mode can enter and return from the kernel safely;
- invalid syscall numbers are rejected;
- user buffers are validated without direct unsafe dereferences;
- process-scoped handles enforce type and rights;
- at least one documented syscall passes emulator tests;
- ABI versioning and error behavior are documented and tested.
