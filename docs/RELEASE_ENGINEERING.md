# Release Engineering Design

Status: design draft, not implemented as a release pipeline.
Scope: repeatable development builds and release artifacts for NovaOS.

## 1. Goals

Release engineering must make it possible to identify exactly what source, compiler, dependencies, and test results produced an artifact. A release must never imply that a design document or an untested firmware application is a complete operating system.

The initial release process is intentionally conservative:
- development builds are clearly distinguished from tested milestones;
- artifacts are reproducible where the toolchain permits;
- each artifact is associated with a commit and build environment;
- failed required checks prevent a release from being marked verified;
- recovery instructions accompany anything that can alter a boot configuration or disk.

## 2. Release channels

### Continuous integration artifacts

Produced from commits or pull requests for debugging and review. They are temporary and are not stable user releases.

### Development snapshots

Produced from an explicitly selected commit after applicable checks pass. They may contain incomplete functionality and must display their limitations.

### Milestone releases

Produced only after the roadmap milestone's acceptance criteria are met. The release notes identify supported architectures, verified firmware/emulators, implemented subsystems, and known limitations.

A version label alone is not evidence of quality or compatibility.

## 3. Versioning

Use semantic versioning for public milestone releases once the project has a stable user-facing interface. Before that point, use clearly marked development identifiers tied to a commit.

Versioned interfaces must be tracked separately from the overall product version:
- boot handoff protocol;
- kernel and user-space ABI;
- NOVA compiler/runtime compatibility;
- package metadata and repository format.

Breaking changes to a versioned interface require an explicit version change and migration note. Do not promise ABI stability before the interface is implemented and tested.

## 4. Build provenance

Every retained artifact should have a provenance record containing:
- repository and full commit identifier;
- build date in UTC;
- target architecture and firmware mode;
- compiler, linker, and relevant tool versions;
- build command and configuration;
- applicable CI run identifier;
- test results and skipped stages;
- cryptographic digest of the artifact.

Build logs must not contain credentials or private signing material. Signing keys must never be stored in the repository or included in build artifacts.

## 5. Release gates

A release candidate must pass all checks applicable to its claimed functionality:
1. Repository structure and documentation validation.
2. Unit and host-side integration tests.
3. Target compilation and linker validation.
4. Emulator or firmware tests for boot-related claims.
5. Security and permission checks for features that cross trust boundaries.
6. Review of release notes and known limitations.

A check may be marked not applicable only with a written reason. Infrastructure failures must be distinguished from code failures. Retrying a failed job must not erase the original result.

## 6. Artifact handling

Artifacts should be named with product, version or development identifier, architecture, and format. Keep debug symbols separate when practical, but retain a way to match them to the exact binary.

For the early UEFI milestone, the EFI application is a test artifact, not an installer or a complete operating system image. Do not distribute disk-writing images until installation and recovery procedures have been tested.

## 7. Rollback and recovery

Any future installer or updater must:
- preserve a known-good boot option where feasible;
- validate the new artifact before switching the default entry;
- support a documented recovery path;
- avoid destructive disk operations without explicit user confirmation;
- record enough information to diagnose a failed update.

The first development releases should not perform automatic disk partitioning or unattended installation.

## 8. Release notes

Each release note must state:
- what changed;
- what was actually tested;
- supported and unsupported targets;
- known defects and incomplete components;
- how to reproduce the build;
- how to recover or return to a previous version, if relevant.

Do not describe planned features as available features.

## 9. Implementation sequence

1. Keep CI checks deterministic and visible.
2. Record toolchain versions for the UEFI proof-of-life build.
3. Publish development artifacts only after the build can be reproduced.
4. Add artifact digests and provenance metadata.
5. Introduce milestone tags after M1 is genuinely verified.
6. Add signed artifacts and update-channel security before any general distribution.

## 10. Related specifications

- ROADMAP.md
- TESTING_STRATEGY.md
- BUILDING.md
- INSTALLER_AND_UPDATE_DESIGN.md
- SECURITY_ARCHITECTURE.md
