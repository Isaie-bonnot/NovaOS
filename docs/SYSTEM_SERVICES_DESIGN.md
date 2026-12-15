# NovaOS — System Services Architecture

**Status:** design draft v0.1. This document describes the intended system-service model. It does not claim that service management, IPC, or the listed services are implemented.

## 1. Purpose

System services provide reusable operating-system functions above the kernel. They should keep policy and complex workflows out of low-level hardware drivers while using narrow, permission-checked kernel interfaces.

The first bootable milestones may keep selected functionality inside the kernel. Moving a component into a user-space service requires working process isolation, IPC, scheduling, and recovery behavior.

## 2. Kernel and service boundary

The kernel remains responsible for:
- CPU and memory protection;
- scheduling and process lifecycle;
- interrupt and device resource control;
- validated system-call entry;
- handle and capability enforcement;
- essential synchronization and timers.

Services may provide:
- storage mount policy;
- audio stream management;
- graphics composition;
- network configuration and name resolution;
- session and user management;
- logging and diagnostics;
- package and update workflows.

A service must not bypass kernel checks by receiving unrestricted device access.

## 3. Service model

Each service should have a manifest describing:
- stable service identifier;
- executable entry point;
- version and ABI requirements;
- required capabilities;
- dependencies;
- startup conditions;
- restart policy;
- health-check interface.

Manifests are declarative metadata, not executable scripts. The service manager must validate them before launch.

## 4. Lifecycle

A service may transition through:
- **Registered:** manifest is known and validated.
- **Waiting:** dependencies or startup conditions are not ready.
- **Starting:** process is being created and capabilities assigned.
- **Ready:** health check succeeded and clients may connect.
- **Stopping:** new requests are rejected while work is drained.
- **Failed:** startup or runtime failure occurred.
- **Restarting:** restart policy is being applied.
- **Disabled:** service is intentionally not started.

Transitions must be logged. Restart loops must be bounded and must not starve the system.

## 5. Dependency management

Dependencies should form a directed graph. The service manager must detect cycles and reject invalid dependency graphs.

Startup should follow dependency order. A service is not ready merely because its process exists; it must report readiness through a defined protocol.

Optional dependencies should not prevent unrelated services from starting. Required dependency failure must produce a clear degraded-system state.

## 6. Inter-process communication

IPC is required before services can safely move out of the kernel.

The initial IPC design should favor:
- typed message identifiers;
- bounded message sizes;
- explicit sender identity;
- handle/capability transfer rules;
- request identifiers and cancellation behavior;
- clear timeout and disconnection semantics.

Shared-memory IPC may be added later with explicit mapping rights and buffer ownership. No service should accept arbitrary kernel pointers from another process.

## 7. Initial service candidates

### Storage manager
Coordinates block devices, partitions, filesystem mounts, and mount policy. It must not bypass filesystem and device validation.

### Graphics compositor
Combines authorized application surfaces and presents frames through the display interface.

### Audio service
Manages playback streams, mixing, routing, and capture permissions.

### Network service
Manages interface configuration, DHCP, DNS, and network policy. Protocol parsing remains in the network stack.

### Session manager
Starts and ends interactive sessions, launches the desktop shell, and coordinates logout and lock behavior.

### Logging service
Collects bounded diagnostic events and applies retention policy. Security-sensitive records must not expose secrets.

### Update manager
Verifies package metadata and signatures, stages updates, and coordinates rollback/recovery. It must not activate unverified content.

These are planned roles, not existing executables.

## 8. Failure handling

The service manager should distinguish:
- expected shutdown;
- startup failure;
- crash;
- dependency loss;
- request timeout;
- protocol violation.

On service failure, dependent services should enter a defined degraded or stopped state. Restart must not duplicate exclusive device ownership or corrupt persistent data.

Kernel-critical operations must remain available even if a nonessential user-space service crashes.

## 9. Security

- Give each service only the capabilities required by its role.
- Validate service manifests and executable metadata.
- Authenticate IPC endpoints using kernel-provided process identity.
- Bound request sizes, queues, and concurrent clients.
- Rate-limit restart loops and repeated failed requests.
- Revoke service capabilities on termination.
- Keep service logs free of credentials and private payloads.

## 10. Testing strategy

1. Test manifest parsing and validation.
2. Test dependency ordering and cycle detection.
3. Test startup readiness and timeout handling.
4. Test capability assignment and revocation.
5. Test IPC sender identity and message bounds.
6. Test crash, restart, and dependent-service behavior.
7. Test that service failure does not crash unrelated kernel functions.

## 11. Implementation order

1. Define service identifiers and manifest format.
2. Define process capabilities and lifecycle events.
3. Implement a minimal service manager after process creation works.
4. Define and test local IPC.
5. Start one noncritical service in user space.
6. Add dependency ordering and health checks.
7. Add bounded restart policy and diagnostics.
8. Move subsystem services out of the kernel incrementally.

## 12. NOVA implementation requirements

Service executables and trusted system components are intended to use NOVA once the compiler supports the required executable format, ABI, runtime, IPC bindings, and freestanding compilation. No NOVA syntax or implementation is assumed in this design.

## 13. Open decisions

- Manifest format and signature policy.
- IPC transport and ABI.
- Service identity and capability assignment.
- Dependency and readiness protocol.
- Restart and crash-loop policy.
- Which services must remain kernel-resident initially.
- Logging format and retention limits.
- Update manager trust and rollback model.

## 14. Completion criteria

The service architecture is implemented only when:
- manifests are validated;
- dependencies start in a safe order;
- services receive least-privilege capabilities;
- IPC validates sender identity and message bounds;
- service failure and restart behavior are tested;
- a user-space service can operate without unrestricted kernel access.
