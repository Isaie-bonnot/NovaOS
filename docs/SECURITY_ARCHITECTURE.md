# NovaOS — Security and Permissions Architecture

**Status:** design draft v0.1. This document defines intended security boundaries. It does not claim that user accounts, access control, sandboxing, or a security policy engine are implemented.

## 1. Security goals

NovaOS should protect kernel memory, processes, files, devices, and user data from accidental misuse and unauthorized access.

The initial security model should prioritize:
- a small trusted kernel interface;
- process isolation;
- explicit ownership of kernel objects;
- least-privilege access to files and devices;
- validation of every user/kernel boundary;
- predictable failure behavior;
- auditable security decisions.

Security is a property of the whole system. A permission check in one subsystem must not be bypassable through another interface to the same resource.

## 2. Trust boundaries

The architecture distinguishes:
1. **Firmware and boot inputs:** external data that must be validated.
2. **Kernel:** privileged code responsible for memory, scheduling, and access enforcement.
3. **Privileged system services:** trusted only for the specific authority granted to them.
4. **User processes:** untrusted relative to the kernel and to one another.
5. **External devices and filesystems:** sources of untrusted data.
6. **Build and update artifacts:** trusted only after integrity and provenance checks.

A process must not gain privilege merely because it has a particular executable name or is stored in a particular directory.

## 3. Process identity and credentials

Each process should have a kernel-managed security context containing:
- a unique process identity;
- a user identity;
- group or role memberships if later required;
- granted capabilities;
- resource limits;
- lifecycle state.

The kernel owns this context. User applications may request changes through authorized services but must not directly edit their own privileged fields.

The initial system can use a small set of predefined identities. A full multi-user account manager is a later milestone.

## 4. Capabilities and object handles

Kernel objects should be referenced through process-scoped handles, not raw pointers.

A capability represents authority to perform specific operations on a specific object. Rights should be explicit and limited, such as:
- read;
- write;
- execute;
- enumerate;
- configure;
- administer.

A handle must include stale-reference protection and be validated for object type, lifecycle state, ownership, and requested rights on every operation.

Capability duplication or transfer must be explicit. There should be no implicit inheritance of powerful handles across process creation.

## 5. Filesystem permissions

The VFS should perform access checks using the process security context and the permissions attached to the target object.

The policy must define:
- owner and group semantics;
- read, write, and execute meaning;
- directory traversal and enumeration;
- creation, deletion, and rename permissions;
- behavior for read-only mounts;
- treatment of special files and links if introduced.

Path resolution and permission checks must be performed as one coherent operation to reduce time-of-check/time-of-use vulnerabilities. The initial filesystem may use a simplified permission model, but it must not silently grant write access to all processes.

## 6. Device permissions

Hardware devices should be owned by kernel drivers or designated system services. Ordinary applications should use class interfaces rather than direct hardware access.

Examples:
- audio capture requires explicit microphone permission;
- display access is mediated through graphics surfaces;
- raw block-device access is restricted to storage services;
- network access is controlled through socket and network policy;
- device configuration requires an administrative capability.

A device being present does not imply that every process may access it.

## 7. Privileged services

Privileged services should receive only the capabilities needed for their role.

Potential services include:
- storage and mount manager;
- audio service;
- graphics compositor;
- network configuration service;
- session manager;
- update manager.

Where possible, policy decisions should be centralized and logged. A compromised service should not automatically gain unrestricted kernel authority.

The first version may keep some services inside the kernel while interfaces stabilize. Moving services to user space requires IPC, memory isolation, and service recovery to be implemented first.

## 8. Authentication and sessions

Interactive login is a later feature. Before it exists, the boot process may start a single local session under a restricted default identity.

When authentication is introduced:
- secrets must not be stored in plaintext;
- authentication attempts must be rate-limited;
- session credentials must be created by a trusted component;
- lock and logout must revoke session-scoped handles;
- recovery behavior must be documented.

The choice of password hashing algorithm and credential storage format must be made during implementation using current, reviewed cryptographic guidance rather than invented here.

## 9. Secure boot and update integrity

UEFI Secure Boot integration may be considered after the boot chain is stable. The project must distinguish firmware signature verification from NovaOS's own update verification.

Updates should eventually use:
- signed manifests;
- authenticated package metadata;
- integrity checks before activation;
- rollback or recovery behavior;
- clear version and compatibility rules.

Do not claim secure boot or verified updates until the full chain of trust has been implemented and tested.

## 10. Audit and diagnostics

Security-relevant events may include:
- denied access;
- failed authentication;
- privileged configuration changes;
- service crashes;
- update verification failures;
- device permission changes.

Logs must avoid recording passwords, authentication secrets, private file contents, or unnecessary personal data. Logging itself must be bounded and must not allow an unprivileged process to erase another process's security history.

## 11. Threat model and limitations

The initial threat model includes buggy or malicious user applications, malformed filesystem images, malformed device responses, and accidental misuse of privileged interfaces.

Physical attacks, compromised firmware, sophisticated side-channel attacks, and hostile DMA devices require additional platform protections and are not solved by this document.

A security claim must identify its assumptions and tested boundary. “Secure” must never be used as a blanket claim based only on the presence of permissions.

## 12. Testing strategy

1. Test handle type, ownership, rights, and stale-reference rejection.
2. Test process address-space isolation.
3. Test file access under different identities and permissions.
4. Test device access denial for unauthorized processes.
5. Test capability revocation on process exit and logout.
6. Test malformed paths and metadata.
7. Test privileged service failure and restart behavior.
8. Test update signature and rollback logic when that subsystem exists.

Negative tests are essential: each denied operation must fail without modifying the protected resource.

## 13. Implementation order

1. Define process identity and security-context structures.
2. Define process-scoped handles and capability rights.
3. Enforce memory isolation and syscall validation.
4. Add VFS permission checks.
5. Add device-class access policy.
6. Restrict privileged system services.
7. Add audit events with bounded storage.
8. Design authentication and session management.
9. Add signed update verification and evaluate Secure Boot integration.

## 14. NOVA implementation requirements

Before security-critical code is implemented in NOVA, the compiler and runtime must provide a documented ABI, predictable data layout, checked arithmetic, explicit memory ownership, and reliable testing support.

Security-sensitive primitives require review and tests. No NOVA syntax, cryptographic implementation, or compiler guarantee is assumed by this document.

## 15. Open decisions

- Initial identity model and identifier format.
- Capability representation and transfer policy.
- File permission semantics.
- Privileged service boundaries.
- Audit event schema and retention limits.
- Authentication and credential storage design.
- Secure Boot support boundary.
- Update signing and recovery model.

## 16. Completion criteria

The security architecture is implemented only when:
- process memory isolation is tested;
- handles enforce object type, ownership, and rights;
- file and device permissions are enforced consistently;
- revocation works on process and session termination;
- security failures are observable without leaking secrets;
- update integrity claims are backed by end-to-end tests.
