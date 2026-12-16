# NovaOS — Roadmap

This roadmap describes intended milestones. A milestone is complete only when its code, build instructions, and verification steps exist.

## M0 — Repository foundation
- [x] Establish repository structure and project documentation.
- [x] Record the kernel, firmware, and CPU-target decisions.
- [x] Record NOVA as the primary system language.
- [x] Add local Markdown link validation to the developer and CI checks.
- [x] Add unit tests for repository validation tooling.
- [x] Unit-test required-file validation with temporary repository fixtures.
- [ ] Confirm the initial license.

## M1 — UEFI proof of life (x86-64)
- [x] Build a minimal x86-64 UEFI application (GNU-EFI build verified in GitHub Actions).
- [x] Generate a CI provenance manifest and retain the EFI artifact for seven days.
- [ ] Display a firmware-console message.
- [x] Run a test-only build under QEMU + OVMF and verify firmware-to-application execution (CI smoke test).
- [ ] Verify visible firmware-console output and normal return to firmware.
- [x] Document a repeatable test (build and QEMU runner documented; firmware execution still pending).
- [x] Draft a boot verification matrix (planning only: docs/BOOT_TEST_MATRIX.md).

## M2 — Boot protocol and kernel loading
- [x] Draft a versioned, language-neutral boot handoff specification.
- [ ] Freeze signature, record layout, and architecture identifiers.
- [ ] Read and normalize the UEFI memory map.
- [ ] Define framebuffer and platform-information records.
- [ ] Define kernel image format and entry ABI.
- [x] Draft boot manager lifecycle and validation requirements (design only: docs/BOOT_MANAGER_DESIGN.md).
- [ ] Load and validate a separate kernel image.
- [ ] Add host-side protocol validation tests.

## M3 — NOVA freestanding toolchain
- [ ] Confirm current compiler capabilities in the NOVA repository.
- [x] Define NovaOS-side NOVA compiler integration acceptance gates (design/checklist only: docs/NOVA_KERNEL_INTEGRATION.md).
- [ ] Define x86-64 freestanding target and object output.
- [ ] Specify and test ABI, data layout, and fixed-width types.
- [x] Add an interpreter-level NOVA prototype for explicit fixed-width byte swapping in network metadata (not native serialization).
- [x] Draft kernel internal interface contracts (design only: docs/KERNEL_INTERNAL_INTERFACES.md).
- [x] Draft user-space ABI requirements (design only: docs/USERSPACE_ABI_DESIGN.md).
- [ ] Compile and link a minimal NOVA freestanding program.
- [ ] Establish a reproducible compiler test in CI.

## M4 — First NOVA kernel entry
- [ ] Add a minimal architecture-specific entry bridge.
- [ ] Enter a NOVA kernel function using a tested ABI.
- [ ] Validate boot information from NOVA.
- [ ] Add serial logging and panic handling.
- [x] Draft logging and diagnostics architecture (design only: docs/LOGGING_AND_DIAGNOSTICS_DESIGN.md).

## M5 — Kernel foundations in NOVA
- [ ] Physical memory management.
- [ ] Virtual memory management.
- [ ] Interrupt and exception handling.
- [ ] Basic scheduler and threads.
- [ ] Initial IPC primitives.
- [x] Draft IPC protocol and service communication contract (design only: docs/IPC_PROTOCOL.md).
- [x] Draft device discovery and hardware registry architecture (design only: docs/DEVICE_DISCOVERY_DESIGN.md).

## M6 — User space and system services
- [ ] Define executable format and process ABI.
- [x] Draft executable format requirements (design only: docs/EXECUTABLE_FORMAT_DESIGN.md).
- [ ] Add user-mode transition.
- [ ] Launch a first user-space task.
- [ ] Add storage, device, and network services in NOVA.
- [x] Draft power management architecture (design only: docs/POWER_MANAGEMENT_DESIGN.md).
- [x] Draft driver interface contract (design only: docs/DRIVER_INTERFACE_CONTRACT.md).
- [ ] Define security and permissions model.

## M7 — NOVA runtime and native environment
- [ ] Add NOVA runtime initialization.
- [ ] Build system libraries and SDK.
- [ ] Implement desktop services and native applications in NOVA.
- [ ] Define application packaging and updates.
- [x] Draft desktop environment architecture (design only: docs/DESKTOP_ENVIRONMENT_DESIGN.md).
- [x] Draft package manager architecture (design only: docs/PACKAGE_MANAGER_DESIGN.md).

## M8 — AArch64 support
- [ ] Define AArch64 boot and platform interfaces.
- [ ] Add architecture-specific startup code.
- [ ] Boot shared NOVA kernel foundations on an ARM64 emulator.
- [ ] Keep shared kernel interfaces architecture-neutral.

## M9 — Developer and release quality
- [ ] Implement installer and update strategy.
- [x] Draft installer and update architecture (design only: docs/INSTALLER_AND_UPDATE_DESIGN.md).
- [ ] Security review and test coverage.
- [x] Draft layered testing strategy and CI acceptance criteria (design only: docs/TESTING_STRATEGY.md).
- [ ] Versioned development releases.
- [x] Draft release provenance and release-gate policy (design only: docs/RELEASE_ENGINEERING.md).
- [ ] Evaluate NOVA compiler self-hosting when technically viable.

## Current focus

Manually verify the normal EFI application's visible console output and return to firmware. A NOVA byte-order prototype now demonstrates explicit conversion of fixed-width network-header fields, but native serialization and NIC access remain unimplemented. In parallel, use docs/NOVA_KERNEL_INTEGRATION.md as the acceptance gate for the NOVA compiler; do not begin a kernel implementation until its freestanding target, object output, ABI, and data layout are demonstrated. Desktop, package-manager, installer, boot-manager, boot-test-matrix, testing, and release-engineering documents are planning/design drafts only; they are not implemented features. The boot protocol draft is also a design artifact, not working boot code.
