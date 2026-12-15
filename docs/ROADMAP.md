# NovaOS — Roadmap

This roadmap describes intended milestones. A milestone is complete only when its code, build instructions, and verification steps exist.

## M0 — Repository foundation
- [x] Establish repository structure and project documentation.
- [x] Record the kernel, firmware, and CPU-target decisions.
- [ ] Add continuous integration and coding conventions.
- [ ] Confirm the initial license.

## M1 — UEFI proof of life (x86-64)
- [ ] Build a minimal x86-64 UEFI application.
- [ ] Display a firmware-console message.
- [ ] Run it in a UEFI virtual machine.
- [ ] Document a repeatable test.

## M2 — Boot protocol
- [ ] Define a versioned boot information structure.
- [ ] Read the UEFI memory map.
- [ ] Define framebuffer and basic platform-information handoff.
- [ ] Load and validate a separate kernel image.

## M3 — First kernel entry
- [ ] Enter a freestanding x86-64 kernel.
- [ ] Establish a known CPU execution environment.
- [ ] Add serial logging and panic handling.
- [ ] Add a minimal emulator test.

## M4 — Kernel foundations
- [ ] Physical memory management.
- [ ] Virtual memory management.
- [ ] Interrupt and exception handling.
- [ ] Basic scheduler and threads.
- [ ] Initial IPC primitives.

## M5 — User space
- [ ] Define executable format and process ABI.
- [ ] Add user-mode transition.
- [ ] Launch a first user-space task.
- [ ] Add service communication.

## M6 — System services
- [ ] Storage and filesystem service.
- [ ] Device-management service.
- [ ] Networking architecture.
- [ ] Security and permissions model.

## M7 — NOVA integration
- [ ] Define NOVA's freestanding target and ABI.
- [ ] Compile and link a minimal NOVA program.
- [ ] Add NOVA runtime initialization.
- [ ] Write a first user-space system service in NOVA.
- [ ] Gradually migrate suitable components.

## M8 — AArch64 support
- [ ] Define AArch64 boot and platform interfaces.
- [ ] Add architecture-specific startup code.
- [ ] Boot the same kernel foundations on an ARM64 emulator.
- [ ] Keep shared kernel interfaces architecture-neutral.

## M9 — Desktop and native applications
- [ ] Framebuffer/display abstraction.
- [ ] Compositor and window management.
- [ ] Input and audio services.
- [ ] Native terminal, file manager, settings, and editor.

## M10 — Developer and release quality
- [ ] SDK and application build tools.
- [ ] Installer and update strategy.
- [ ] Security review and test coverage.
- [ ] Versioned development releases.

## Current focus

Work on **M1 only** until the UEFI proof of life is reproducible. Avoid implementing desktop, networking, or a full NOVA kernel before the boot and compiler foundations exist.
