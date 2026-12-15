# Logging and Diagnostics Design

**Status:** design draft, not implemented  
**Version:** 0.1  
**Scope:** kernel and user-space logs, crash context, and diagnostic interfaces

## 1. Goals

NovaOS needs diagnostics that remain useful during early boot, kernel failures, service startup, and normal desktop operation. Logging must be bounded, structured, and safe to use from restricted execution contexts.

Diagnostics are observability mechanisms, not a substitute for error handling or security controls.

## 2. Diagnostic layers

- **Early boot output:** minimal firmware or serial output before the normal kernel services exist.
- **Kernel event log:** records kernel initialization, subsystem transitions, warnings, and failures.
- **Crash record:** captures a bounded snapshot when the kernel cannot continue safely.
- **User-space logging service:** collects records from services and applications after IPC is available.
- **Diagnostic tools:** query authorized logs, filter records, and export reports.

Each layer must function independently enough that failure of a later layer does not erase early boot evidence.

## 3. Structured record

A logical record should include:
- monotonic timestamp when available;
- severity;
- source subsystem or service identity;
- event code;
- process or thread identifier when meaningful;
- bounded message or structured fields;
- optional correlation identifier.

The final binary representation and timestamp units must be specified in the ABI before implementation. Free-form text may supplement stable event codes but should not be the only machine-readable signal.

## 4. Severity and event codes

Use a small stable severity scale: trace, debug, info, warning, error, and critical. Builds may disable low-severity records, but critical failure paths must retain a minimal reporting route.

Event codes should be stable enough for diagnostic tools to interpret across releases. Unknown codes must remain displayable as numeric identifiers.

## 5. Early boot and serial output

The earliest boot path should use a minimal, non-allocating output routine where possible. Serial output is a development diagnostic channel, not a guaranteed user-facing interface.

The kernel must not assume that firmware console services remain available after the boot handoff unless the boot contract explicitly guarantees them.

## 6. Bounded storage and backpressure

All log buffers must have explicit capacity limits. A full buffer must not block critical kernel work indefinitely.

The design should define separate policies for:
- low-priority records, which may be dropped under pressure;
- warnings and errors, which should be retained when feasible;
- crash records, which use a reserved bounded area.

Dropped-record counters should make loss visible to diagnostic tools. Logging must not recursively generate unbounded logs when the logger itself fails.

## 7. Crash records and panic path

The panic path must avoid dynamic allocation, blocking locks, complex formatting, and calls into potentially failed services.

A crash record may contain the failure reason, CPU identifier, execution context, selected register state, and a bounded stack trace when safely available. It must avoid exposing secrets or arbitrary memory contents.

A panic handler should stop or safely park other CPUs only through a defined architecture-specific mechanism. If that mechanism is unavailable or unsafe, the handler must prefer a bounded local report over a risky global operation.

## 8. User-space collection

After IPC and storage are available, a logging service may collect records from authorized producers. Producers should use bounded messages and stable event schemas.

Applications must not be able to impersonate kernel or other service identities. The collector should attach authenticated sender identity based on the IPC endpoint, not trust a claimed name in the payload.

## 9. Privacy and access control

Logs can contain usernames, file paths, network metadata, or application data. Define access rights for reading, exporting, and clearing logs.

Avoid logging passwords, authentication tokens, private keys, or full message payloads by default. Redaction should occur before persistence where practical.

## 10. Persistence and rotation

Persistent logs are a later-stage feature requiring a mounted filesystem and storage service. Rotation must enforce size and retention limits and tolerate interrupted writes.

The early kernel log should not depend on writable storage. Exporting logs to a host or removable medium must be an explicit, authorized action.

## 11. NOVA integration requirements

NOVA system libraries should eventually expose typed severity, event identifiers, and bounded structured fields. The kernel logging path must work before the full NOVA runtime and heap are initialized.

No NOVA syntax or unavailable runtime feature is assumed in this draft.

## 12. Implementation stages

1. Define stable severity and event-code conventions.
2. Add minimal early serial diagnostics.
3. Add a bounded in-memory kernel ring buffer.
4. Add a non-allocating panic report path.
5. Expose read-only authorized kernel log access.
6. Implement user-space collection over IPC.
7. Add persistent storage, rotation, and export.
8. Add automated crash-report parsing and regression tests.

## 13. Validation plan

Test buffer wraparound, concurrent writers, full-buffer behavior, timestamp ordering, malformed user records, sender identity spoofing, logger failure, panic-path lock avoidance, redaction, and interrupted persistence.

The diagnostic subsystem must be tested under memory pressure and during partial subsystem initialization.
