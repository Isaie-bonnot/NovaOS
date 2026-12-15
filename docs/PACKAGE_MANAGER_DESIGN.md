# Package Manager Design

**Status:** design draft only — no package manager or package format is implemented yet.  
**Scope:** trusted distribution, installation, update, and removal of NovaOS applications and system components.

## 1. Goals and principles

The package manager should make software installation predictable, auditable, and recoverable.

Principles:
- Packages are identified by stable names and explicit versions.
- Repository metadata and package archives are authenticated.
- Dependency resolution is deterministic for a given repository snapshot.
- Installation and removal are transactional.
- Applications run as users, not as package-manager or kernel privileges.
- Package contents are data; they are never trusted merely because they are installable.
- The first implementation favors a small feature set and safe defaults.

## 2. Package identity and metadata

Each package manifest should define at least:
- Canonical package identifier.
- Human-readable name and summary.
- Version and release.
- Target architecture.
- Minimum compatible NovaOS ABI or system version.
- Package format version.
- Installed file list and file hashes.
- Dependencies and version constraints.
- Conflicts and replacement relationships.
- Declared application entry points.
- Required capabilities, if any.
- License and publisher information.

Metadata must have a strict schema, bounded field lengths, and a parser that rejects malformed or ambiguous values. Package names should use a documented canonical character set and comparison rule.

## 3. Versions and compatibility

Use a documented version scheme with explicit comparison semantics. The resolver must not compare version strings lexicographically.

Compatibility is checked against:
- CPU architecture and executable format.
- NovaOS system ABI.
- Required system services and API versions.
- NOVA runtime or standard-library ABI, when applicable.

A package that does not match the target architecture or ABI must be rejected before installation.

## 4. Repository model

A repository publishes:
- A signed repository descriptor.
- A versioned metadata index.
- Package records containing hashes, sizes, versions, and dependency metadata.
- Package archives addressed by immutable content identity.

The client verifies the repository signature and metadata before trusting package records. HTTPS protects transport but does not replace signature verification.

Repository configuration should be explicit and user-visible. The initial system should support a small number of configured repositories and a clear way to disable one.

## 5. Trust and signatures

The trust model must specify:
- Trusted root keys distributed with the OS or added through an explicit administrator action.
- Repository signing keys and key-rotation procedures.
- Signature algorithms and key sizes selected through a documented cryptographic policy.
- Expiration and rollback rules for repository metadata.
- Revocation handling and recovery when a signing key is compromised.

A package archive is accepted only when its hash matches authenticated metadata. A package from an unknown or revoked signing key is rejected by default.

## 6. Dependency resolution

The resolver constructs a dependency graph and checks:
- Required package versions.
- Architecture and ABI compatibility.
- Conflicts and mutually exclusive packages.
- Cycles and unsatisfiable constraints.
- Disk-space requirements.
- Whether a proposed change removes packages required by installed software.

Before applying changes, the package manager displays a transaction plan listing packages to install, upgrade, downgrade, or remove. The user must be able to cancel before filesystem changes begin.

The resolver should be deterministic for the same installed state and repository snapshot.

## 7. Transactional installation

An installation transaction should follow this sequence:

1. Resolve dependencies and produce a plan.
2. Download required archives to a staging area.
3. Verify signatures, hashes, sizes, and manifests.
4. Check disk space and destination policy.
5. Extract into a private staging tree while rejecting path traversal, duplicate paths, and unsafe file types.
6. Validate file ownership conflicts and permissions.
7. Commit the new file set atomically where filesystem support permits.
8. Update the installed-package database.
9. Record a transaction log and recovery information.

If any pre-commit step fails, the live installation remains unchanged. If a failure occurs during commit, recovery must restore a consistent prior state.

## 8. Removal and rollback

Removal must delete only files recorded as owned by that package and must not remove files modified or owned by another package without an explicit conflict-resolution policy.

Configuration data should be distinguished from package-managed program files. User data must not be silently deleted during package removal.

The system should retain enough transaction metadata to:
- Identify the previous package version.
- Restore replaced files where possible.
- Recover from an interrupted update.
- Explain what was changed.

Rollback is not guaranteed to reverse application-level changes to user data; this limitation must be stated clearly.

## 9. Scripts and installation-time execution

The initial package format should not support arbitrary install or uninstall scripts running with administrator privileges.

If lifecycle hooks are ever introduced, they require a separate security design:
- Narrow, declared operations rather than unrestricted shell execution.
- Explicit execution identity and capability limits.
- Deterministic inputs and bounded runtime.
- Auditable logs and failure recovery.
- No implicit network access.

Packages must never be able to request elevated execution merely by placing a script in an archive.

## 10. File ownership and permissions

The installed database tracks every package-owned path, its hash, type, and intended permissions.

Extraction must reject:
- Absolute paths and parent-directory traversal.
- Device nodes and unexpected special files.
- Unsafe symbolic-link targets.
- Set-user-ID or set-group-ID bits unless a future reviewed policy explicitly permits them.
- Paths that collide under the target filesystem's normalization rules.

Application data belongs in per-user data locations, not in package-owned program directories.

## 11. User interface and administrative boundary

The package manager may expose both a command-line client and a graphical front end. Both must use the same transaction service and policy engine.

Normal users may browse package metadata. Installing system-wide packages, changing trusted repositories, or modifying system components requires authorization through the system's privilege service.

The interface must show publisher, version, source repository, requested capabilities, disk impact, and planned removals before confirmation.

## 12. NOVA and executable format dependency

NovaOS intends to use NOVA as its primary system and application language. The package design therefore depends on a stable NOVA executable format, linker behavior, runtime contract, and system ABI.

The package manager must not assume these details before they are specified by the NOVA toolchain and NovaOS ABI documents. It should treat executable metadata as validated package content, not as proof that an executable is safe.

## 13. Testing strategy

- Manifest parser tests, including malformed input and oversized fields.
- Version-comparison and dependency-solver tests.
- Signature, key-rotation, expiry, and revoked-key tests.
- Archive extraction tests for traversal, links, duplicate paths, and special files.
- Transaction interruption and rollback tests.
- File ownership and modified-file conflict tests.
- ABI and architecture rejection tests.
- Permission tests for ordinary users and administrators.
- Reproducibility tests for identical repository snapshots.

## 14. Staged implementation

1. Freeze the manifest schema and package identity rules.
2. Define repository metadata and signature formats.
3. Implement a read-only repository index client.
4. Implement package verification and safe archive inspection.
5. Implement dependency resolution and dry-run transaction plans.
6. Implement transactional installation and removal.
7. Add rollback and recovery tooling.
8. Add CLI and graphical front ends.
9. Add repository publishing and key-rotation tooling.

## 15. Open decisions

- Which archive format best fits the initial implementation and its safety requirements?
- Which signature and metadata standards should be adopted?
- Should the initial release support one repository format only?
- What filesystem primitives are available for atomic replacement?
- How should system snapshots and package rollback interact?
- What is the stable NOVA executable and ABI contract?

These decisions must be resolved before implementing package installation.
