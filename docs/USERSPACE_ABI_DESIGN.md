# NovaOS User-Space ABI Design

**Status:** design draft only — no stable NovaOS user-space ABI is implemented.  
**Scope:** the binary and behavioral contract between user-space programs, NOVA runtime components, and the NovaOS kernel.

## 1. Purpose

The Application Binary Interface (ABI) defines how compiled programs interact with the operating system. It must remain explicit and versioned so that a program built with one NOVA toolchain release can be checked against the target NovaOS system.

The ABI is distinct from NOVA source syntax and from the system-call implementation.

## 2. ABI layers

The contract is divided into layers:

1. **Machine ABI:** architecture, word size, endianness, register usage, stack alignment, and calling convention.
2. **Executable ABI:** file format, entry-point rules, relocation policy, and process initialization.
3. **System-call ABI:** syscall identifiers, argument transport, return values, and error reporting.
4. **IPC ABI:** message framing, endpoint identity, handle transfer, and protocol versioning.
5. **Library ABI:** stable user-space library interfaces and symbol compatibility.
6. **Runtime ABI:** NOVA initialization, panic/error behavior, thread-local state, and process termination.

A change in one layer must not silently change another layer's contract.

## 3. Initial target profile

The first target profile is intended to be x86-64 under UEFI boot. The exact calling convention and object-format details must be selected to match the NOVA compiler's verified capabilities.

The design should document:
- Target architecture identifier.
- Data model and primitive type widths.
- Required structure alignment and padding rules.
- Stack alignment at function boundaries and process entry.
- Register preservation rules.
- Symbol naming and linkage rules.
- Supported atomic operations and memory-order semantics.

No numeric ABI identifier should be assigned until the first profile is internally consistent and testable.

## 4. System-call boundary

System calls are the controlled entry from user mode into kernel services.

The ABI must define:
- A stable syscall-number namespace.
- Exact argument widths and signedness.
- How pointers and buffers are validated.
- Return-value and error conventions.
- Which calls may block.
- Cancellation and interruption behavior.
- Version negotiation for optional functionality.

User pointers are untrusted. The kernel must validate ranges and permissions for the duration required by each operation. A successful pointer-range check must not be treated as proof that the memory remains valid indefinitely.

System calls should expose narrow kernel mechanisms. Higher-level functionality belongs in user-space services.

## 5. Handles and capabilities

Kernel objects exposed to a process should be referenced through process-local handles rather than raw kernel addresses.

The contract must define:
- Handle representation and lifetime.
- Rights associated with each handle.
- Duplication and transfer rules.
- Close behavior.
- Invalid-handle errors.
- Revocation behavior where supported.

Possession of a handle grants only its documented rights. A process must not gain additional authority by guessing handle values.

## 6. IPC contract

IPC is the preferred mechanism for higher-level services. The ABI should specify:
- Message length and maximum size.
- Protocol and message version.
- Sender identity as supplied by the kernel.
- Endpoint and handle-transfer rules.
- Timeout and cancellation behavior.
- Error responses and service-disconnect behavior.

Service protocols should be independently versioned so that a compositor change does not require an unrelated syscall ABI change.

## 7. NOVA language and runtime contract

NOVA is the intended primary implementation language. Its compiler and runtime must provide a documented mapping to the machine ABI.

Required compiler/runtime evidence includes:
- Stable target and data layout.
- Function calling convention.
- Foreign-function interface for the small architecture boundary.
- Defined behavior for integer widths and alignment.
- Allocation and deallocation contract.
- Panic and error propagation policy.
- Thread-local storage strategy, if supported.
- Startup and shutdown hooks.
- Debug information usable by the selected debugger.

Language-level features must not be assumed to exist until verified in the NOVA implementation.

## 8. Versioning and compatibility

The ABI should use a major/minor compatibility policy:
- Major changes may break binary compatibility and require a rebuild.
- Minor additions must preserve existing behavior and use explicit feature detection.
- Removed or redefined identifiers must not be silently reused.
- Reserved fields must be initialized and validated according to the version rules.

The system should expose its ABI version and supported feature set through a documented query mechanism.

## 9. Error model

Errors must be stable, documented, and distinguish:
- Invalid arguments.
- Permission denied.
- Resource unavailable.
- Unsupported operation or feature.
- Interrupted or timed-out operation.
- Invalid handle.
- Out-of-memory or quota exhaustion.
- I/O and device failures.

The ABI should avoid exposing unstable kernel implementation details in error messages. Diagnostic logs may contain more context subject to privacy policy.

## 10. Security and isolation

- User-space pointers and lengths are untrusted.
- Kernel addresses are never exposed as ordinary handles.
- Each process has an isolated address space.
- Handle rights are checked on every privileged operation.
- IPC sender identity is kernel-authenticated.
- System-call input sizes are bounded.
- ABI compatibility does not imply trust or privilege.
- Kernel and user-space structures must not rely on compiler-specific implicit padding without an explicit layout contract.

## 11. Conformance tests

A NOVA toolchain and NovaOS release claiming an ABI version must pass:
- Compile-time data-layout assertions.
- Calling-convention tests across compiler and linker versions.
- System-call argument and error tests.
- Handle rights and lifetime tests.
- IPC framing and version-negotiation tests.
- Process-entry and clean-exit tests.
- Compatibility tests using previously built sample binaries.
- Negative tests for malformed inputs and invalid handles.

Test artifacts should be retained so regressions can be reproduced.

## 12. Staged implementation

1. Verify the NOVA compiler's current target and ABI capabilities.
2. Define the first x86-64 machine profile.
3. Align executable format and process-startup rules.
4. Define the syscall ABI and error namespace.
5. Define handles and IPC framing.
6. Build a host-side ABI conformance test suite.
7. Implement the kernel boundary and user-space support library.
8. Freeze ABI v1 only after cross-version tests pass.

## 13. Open decisions

- Which calling convention does the NOVA compiler currently support?
- Which executable format will be selected?
- What is the syscall argument transport mechanism?
- Which integer and pointer widths are guaranteed by NOVA?
- How should ABI feature negotiation be exposed?
- What compatibility window should stable NovaOS releases promise?

The ABI remains provisional until validated with real NOVA compiler output and a running NovaOS kernel.
