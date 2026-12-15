# IPC Protocol Design

**Status:** design draft, not implemented  
**Version:** 0.1  
**Scope:** communication between isolated NovaOS processes and system services

## 1. Goals

The inter-process communication (IPC) layer must provide a small, auditable contract for:
- request/response calls between processes;
- asynchronous events and notifications;
- service discovery without exposing arbitrary kernel internals;
- explicit authority through handles and capabilities;
- bounded resource use and predictable failure behavior.

IPC is a transport and security boundary. It is not a promise that any service or syscall already exists.

## 2. Architectural placement

The kernel owns endpoint creation, message transfer, waiting, wakeups, and capability checks. User-space libraries may provide convenient NOVA-level wrappers, while system services implement their own message schemas.

The kernel should not understand application-specific payloads. It validates transport metadata and memory ownership; the receiving service validates its payload.

## 3. Endpoint model

An endpoint is a kernel-managed communication object. A process accesses it through a process-local handle rather than a global numeric identifier.

A handle must be:
- scoped to the owning process;
- unforgeable outside that process;
- associated with explicit rights;
- revocable when its authority is withdrawn or its owning process exits.

Initial rights should be narrow: send, receive, transfer, and manage. A process receives only the rights required for its role.

## 4. Message envelope

The transport envelope is versioned and length-delimited. The conceptual fields are:

| Field | Purpose |
| --- | --- |
| protocol_version | Envelope version |
| message_kind | Request, response, event, or control |
| flags | Reserved, defined transport options |
| correlation_id | Matches a response to its request |
| interface_id | Identifies the service interface |
| operation_id | Identifies the operation within that interface |
| payload_length | Exact payload size |
| payload | Opaque bytes owned by the message |

This table describes a logical schema, not a finalized binary layout. Integer widths, alignment, endianness, and maximum sizes must be fixed in an ABI specification before implementation.

Unknown mandatory versions or flags must fail closed. Receivers must reject truncated, oversized, malformed, or internally inconsistent envelopes before dispatch.

## 5. Request and response

A request carries a correlation identifier. A response echoes it and reports either a result payload or a structured error.

A caller must not assume that a timed-out request was never processed. Operations that may be retried should define idempotency behavior or an operation token to prevent accidental duplication.

A response must be delivered to the originating endpoint or rejected. It must not be redirected based only on an untrusted correlation identifier.

## 6. Asynchronous events

Events are one-way messages with no response expectation. They may be coalesced or dropped only when the interface contract explicitly permits it.

Events that represent durable state changes should include a sequence number or require the subscriber to query the authoritative service state after reconnecting.

A slow receiver must not be allowed to consume unbounded kernel memory. Each endpoint needs bounded queues and a documented overflow policy.

## 7. Payload ownership and limits

The first implementation should favor bounded copied messages because their ownership rules are easier to audit. Shared-memory transfer can be added later for large buffers, with explicit mapping rights, lifetime rules, and revocation behavior.

All payload lengths must be checked for overflow and against per-message and per-endpoint limits. User pointers must be validated and copied or mapped through safe kernel routines; the kernel must never trust a user-provided address.

The exact limits remain implementation parameters and must be selected from measured memory budgets, not guessed in this design draft.

## 8. Waiting, timeout, and cancellation

The API should support non-blocking send/receive and blocking receive with an optional deadline. Timeout means only that the caller stopped waiting.

Cancellation is cooperative unless an operation contract explicitly guarantees cancellation. The transport must distinguish timeout, cancellation request, endpoint closure, and peer failure.

## 9. Service discovery

Services should register a stable interface identity and a version range with a service manager. Clients request an interface by identity and required version, then receive a capability-limited endpoint handle.

Discovery must not grant authority merely because a service name is known. Access policy is evaluated before the handle is issued.

Service restarts must invalidate stale endpoint handles. Clients should be able to detect disconnection and perform an explicit rediscovery flow.

## 10. Errors

The transport should expose a small stable error set, including:
- invalid handle or insufficient rights;
- malformed message or unsupported version;
- message too large or queue full;
- timeout or cancellation;
- peer or endpoint closed;
- resource exhaustion.

Service-specific failures belong in the service response schema and must not be confused with transport failures.

## 11. Security requirements

- Validate every handle, right, length, and user-memory range.
- Avoid ambient authority and globally guessable endpoint identifiers.
- Prevent one client from exhausting another client's queue or shared resource budget.
- Do not expose kernel pointers or internal object addresses in messages.
- Treat all payloads as untrusted, including messages from privileged services.
- Audit capability transfer and revocation paths.
- Keep service-specific authorization in the service as well as transport-level handle checks.

## 12. NOVA integration requirements

The NOVA system library should eventually expose typed wrappers over the stable transport ABI. The compiler and runtime must define how message records, byte buffers, handles, errors, and asynchronous waiting are represented.

No NOVA syntax is specified here. The interface must be mapped only after the NOVA compiler's actual type, memory, and ABI rules are documented and tested.

## 13. Implementation stages

1. Specify the exact envelope layout, limits, and error numbers.
2. Implement kernel endpoint objects and process-local handles.
3. Add bounded copied-message send/receive.
4. Add request/response correlation and safe waiting.
5. Add capability transfer and revocation.
6. Implement service registration and discovery.
7. Add event delivery and later shared-memory transport.
8. Add NOVA library wrappers after the freestanding toolchain and ABI are stable.

## 14. Validation plan

Tests must cover malformed lengths, integer overflow, invalid handles, rights escalation attempts, queue exhaustion, peer termination, timeout races, duplicate requests, stale handles after service restart, and incompatible protocol versions.

Stress tests should measure queue memory bounds and fairness between clients. Fuzzing should target envelope parsing and service payload decoders.

## 15. Open decisions

The exact binary layout, queue limits, scheduling interaction, cancellation guarantees, and shared-memory design remain open. Resolve them with implementation constraints and tests before declaring an IPC ABI stable.
