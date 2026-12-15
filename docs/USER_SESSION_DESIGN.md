# NovaOS — Users and Session Management Design

**Status:** design draft v0.1. This document describes the intended identity and session model. It does not claim that account storage, login, logout, or session management is implemented.

## 1. Goals

NovaOS needs a clear model for who owns a process, which resources it may access, and how an interactive desktop session is started and ended.

The first usable system should remain simple: one local interactive session with a restricted default identity. Multi-user switching and remote login are later features.

## 2. Identity model

Keep these concepts distinct:

- **User:** a persistent identity used for ownership and policy.
- **Group:** an optional collection used to assign shared permissions.
- **Process:** a running execution context with a kernel-managed security context.
- **Session:** an interactive login environment associated with a user.
- **Service identity:** a restricted identity assigned to a system service.

Names are for display and administration. Authorization must use stable internal identifiers, not mutable usernames.

## 3. Account records

An eventual account database may contain:
- stable user identifier;
- display name and login name;
- account state (enabled, disabled, locked);
- group memberships;
- credential verifier reference;
- home directory identifier;
- policy flags.

It must not store plaintext passwords. Credential format and hashing parameters must be selected using reviewed cryptographic guidance during implementation.

The account database requires integrity checks, versioning, and a recovery procedure. A corrupt database must not cause the system to silently grant administrative access.

## 4. Initial boot identity

Before interactive authentication exists, the system may start one restricted local session.

This identity should:
- have access only to the minimum files and devices required for the initial desktop;
- not receive unrestricted administrative capabilities;
- not be treated as an authenticated personal account;
- be clearly documented as a development-mode behavior.

Administrative maintenance should use a separate, explicit path rather than silently elevating the default session.

## 5. Session lifecycle

A session may have these states:
- **Starting:** core services are being initialized.
- **Active:** the user environment is available.
- **Locked:** interactive access is blocked pending authentication.
- **Ending:** applications and session services are being stopped.
- **Ended:** session-scoped resources have been revoked.

Transitions must be explicit and recoverable. A session manager should not mark a session active until required services report readiness.

## 6. Process association

Processes started by a session should inherit the session identity and only the capabilities intended for their role.

System services should use their own restricted identities rather than inheriting the interactive user's full authority.

When a session ends:
- session-owned applications should be notified and then terminated according to policy;
- session-scoped handles should be revoked;
- temporary resources should be cleaned up;
- persistent user data should remain intact.

## 7. Login and authentication

Interactive login is a future milestone. Its design must include:
- a trusted authentication component;
- generic failure messages that do not disclose whether an account exists;
- rate limiting and lockout policy that avoids easy denial-of-service;
- protected credential verification;
- session creation only after successful authentication;
- secure handling of secrets in memory.

Password reset and account recovery require a separate threat model. Remote login is out of scope for the initial system.

## 8. Home directories and ownership

Each user should have a designated home directory resolved through the VFS. Ownership and permissions must be enforced by the kernel or a trusted filesystem service, not by desktop applications alone.

The initial development environment may use a single home directory, but its ownership model should still be explicit so that multi-user support does not require redesigning every file API.

## 9. Administration

Administrative operations should require an explicit administrative capability or a trusted maintenance session.

The system should distinguish:
- ordinary user actions;
- service-management actions;
- system configuration changes;
- account-management actions.

An application must not gain administrative rights merely by requesting them or by displaying an authorization dialog itself.

## 10. Testing strategy

1. Test stable identity lookup independently of display names.
2. Test that processes receive only intended session credentials.
3. Test that services do not inherit interactive-user privileges.
4. Test session teardown and handle revocation.
5. Test corrupt or missing account database recovery.
6. Test authentication rate limiting when login is implemented.
7. Test that disabled or locked identities cannot start new sessions.

## 11. Implementation order

1. Define stable user, group, process, and session identifiers.
2. Connect process security contexts to the identity model.
3. Implement a restricted development session.
4. Implement session startup and teardown without password login.
5. Add home-directory ownership and permission enforcement.
6. Design the account database and recovery path.
7. Implement authentication and lock-screen flows.
8. Add multi-user switching only after revocation and isolation tests pass.

## 12. NOVA implementation requirements

Implementation in NOVA depends on a verified freestanding compiler, ABI, memory model, and test workflow. No language syntax or credential-storage algorithm is assumed here.

## 13. Open decisions

- Stable identifier format.
- Group semantics and whether groups are needed in the first release.
- Account database location and format.
- Development-session policy.
- Home-directory layout.
- Authentication component placement.
- Lockout and recovery policy.
- Administrative maintenance workflow.

## 14. Completion criteria

The identity and session model is implemented only when:
- process credentials are kernel-controlled;
- a restricted local session starts and ends predictably;
- session teardown revokes session-scoped resources;
- home-directory permissions are enforced;
- authentication failures cannot grant access;
- account recovery does not silently elevate privileges.
