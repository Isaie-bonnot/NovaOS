# NovaOS — Interrupts and Exceptions Design

**Status:** design draft v0.1. This document defines the intended architecture and validation requirements. It does not claim that interrupt handling is implemented.

## 1. Purpose

NovaOS needs a predictable way to respond to processor exceptions, hardware interrupts, and (later) software-generated events.

The first implementation target is x86-64. Shared kernel interfaces must remain independent of x86-specific vector tables and controller registers so that AArch64 can be added later.

The eventual interrupt-management implementation is intended to be written in NOVA, with only the smallest necessary architecture-specific entry/exit assembly boundary.

## 2. Terminology

- **Exception:** an event raised by the CPU while executing an instruction or handling processor state.
- **Interrupt:** an event delivered asynchronously, commonly from a hardware device or timer.
- **Interrupt vector:** an architecture-defined index used to select an entry handler.
- **Interrupt controller:** hardware that routes external interrupt sources to a CPU.
- **Interrupt handler:** a bounded routine that acknowledges and records an event, then performs or schedules the appropriate work.
- **Deferred work:** processing postponed until it is safe to do more work outside the immediate interrupt context.

The architecture-specific meaning of each event must be documented. Do not assume that x86-64 vectors map directly to AArch64 exception classes.

## 3. Responsibilities and layers

### 3.1 Architecture entry layer

The architecture entry layer is responsible for:
- installing the processor's required exception/interrupt entry structures;
- preserving the processor state required by the selected ABI;
- switching to a known-good kernel stack when required;
- entering a small, well-defined kernel dispatch interface;
- restoring state and returning using the architecture-correct mechanism.

Entry stubs must have documented register-preservation rules, stack alignment, and error-code handling. The implementation must not call ordinary NOVA functions until the compiler's calling convention and stack requirements are verified.

### 3.2 Common dispatcher

The shared dispatcher receives a normalized event record containing only fields that are valid for the event and architecture.

It is responsible for:
- distinguishing exceptions from external interrupts;
- validating the event identifier and context;
- routing to a registered handler;
- recording unhandled or unexpected events;
- applying a documented policy for fatal exceptions;
- ensuring that external interrupt completion is coordinated with the interrupt-controller layer.

The common dispatcher must not read or write architecture-specific controller registers directly.

### 3.3 Interrupt-controller interface

The controller interface abstracts interrupt routing and completion.

For x86-64, the initial platform design must explicitly choose and document the supported controller configuration before implementation. Legacy PIC compatibility, local APIC configuration, and I/O APIC routing must not be mixed implicitly.

For AArch64, interrupt-controller support will use a separate architecture/platform implementation behind the same high-level contract.

### 3.4 Timer interface

Timer devices should be exposed through a platform-neutral clock-event interface.

The first timer source is a platform decision and must be selected based on the chosen emulator and firmware environment. Timer interrupts may later drive scheduler preemption and timekeeping, but neither behavior should be assumed in the first interrupt milestone.

## 4. Event context and handler contract

A normalized event context should describe, where applicable:
- architecture and event class;
- event/vector identifier;
- saved instruction pointer and processor status;
- stack pointer and privilege level when available;
- error code only when the architecture supplies one;
- interrupted register state according to the verified entry ABI;
- whether the event is synchronous or asynchronous.

Fields that are unavailable must be marked absent or represented explicitly as unavailable; they must not contain fabricated values.

Handler rules:
- keep immediate interrupt work short and bounded;
- do not block, sleep, or wait for ordinary locks in interrupt context;
- do not perform unbounded allocation in interrupt context;
- avoid logging through facilities that may themselves depend on interrupts;
- acknowledge an external interrupt through the controller abstraction when required;
- defer lengthy work to a later kernel execution context;
- define reentrancy and nesting policy before enabling nested interrupts.

The initial implementation should keep interrupt nesting disabled unless a reviewed design explicitly enables it.

## 5. Exceptions and fatal conditions

CPU exceptions must be classified according to the target architecture's official processor documentation.

The initial x86-64 implementation must distinguish at least:
- recoverable or reportable exceptions where recovery is explicitly supported;
- faults that indicate invalid kernel state;
- exceptions raised while already handling a fatal exception.

A kernel-mode exception that cannot be safely recovered from must enter a minimal panic path. The panic path must avoid allocation, blocking, and complex device dependencies. It should emit the most reliable diagnostic output available and halt safely.

User-mode exception policy belongs to the later process and security design. It must not be conflated with kernel panic behavior.

## 6. Registration and lifecycle

The design should provide a controlled registration interface with:
- event source or vector identifier;
- handler reference;
- ownership or registration token;
- documented execution context;
- explicit registration and removal rules.

Registration changes must be safe against concurrent dispatch. The exact synchronization mechanism remains open until the scheduler and memory model are defined.

Handlers must not be removed while they can still be executing. Device interrupt sources must be masked or quiesced according to the platform contract before handler teardown.

## 7. Diagnostics

The interrupt subsystem should expose diagnostic counters and records, including:
- event counts by class and source;
- unexpected or unhandled events;
- last fatal exception context;
- interrupt-controller initialization status;
- timer event counts once a timer is configured.

Diagnostics must be safe to access without assuming that normal user-space services are running.

## 8. Suggested implementation milestones

1. Document the x86-64 event-frame and entry ABI after the NOVA calling convention is available.
2. Implement host-side validation for normalized event records and dispatch policy.
3. Add architecture entry stubs with a minimal serial diagnostic path.
4. Initialize the selected x86-64 interrupt-controller configuration.
5. Install exception handlers and demonstrate controlled reporting of test exceptions in an emulator.
6. Add one timer source and verify stable event delivery.
7. Add deferred-work queues only after scheduler and synchronization primitives exist.
8. Define the AArch64 exception-entry and interrupt-controller adapters separately.

Hardware-dependent behavior must be tested in an emulator before being marked complete.

## 9. NOVA implementation requirements

Before the common dispatcher or handlers are implemented in NOVA, the toolchain must provide:
- a freestanding target and a verified calling convention;
- documented register and stack behavior at function boundaries;
- predictable structure layout and fixed-width integer types;
- a way to express or interoperate with architecture entry points;
- explicit control over runtime initialization;
- reliable behavior without heap allocation in early kernel paths.

Until those capabilities are verified, keep this work at the design and host-test level. Do not add pretend NOVA source or turn the architecture bridge into a permanent C implementation.

## 10. Open decisions

- Exact x86-64 entry-frame layout and register-save policy.
- Whether and when interrupt nesting will be enabled.
- Initial interrupt-controller configuration and supported emulator platform.
- Timer source and clock-event contract.
- Handler registration synchronization.
- Deferred-work mechanism.
- Panic output mechanism and fallback behavior.
- AArch64 event normalization details.

Record each decision in `docs/DECISIONS.md` when implementation evidence is available.

## 11. Completion criteria

This design becomes an implementation only when:
- entry/exit ABI is documented and tested;
- expected exception classes are correctly identified;
- unhandled events reach a deterministic diagnostic path;
- external interrupts are correctly acknowledged;
- timer delivery is repeatable in an emulator;
- invalid handler registrations and teardown races are covered by tests.
