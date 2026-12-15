# Installer and Update Design

**Status:** design draft only — no installer or updater is implemented.  
**Scope:** installation of NovaOS onto a target device and safe delivery of operating-system updates.

## 1. Goals

The installer and updater must:
- Make destructive operations explicit and difficult to trigger accidentally.
- Verify every boot-critical and system package before it is trusted.
- Preserve a recoverable system state when an update is interrupted.
- Separate installation media, target storage, and the running environment.
- Explain hardware and compatibility limitations before modifying a disk.

The first release should support a narrow, documented hardware profile rather than claim compatibility with arbitrary computers.

## 2. Installation environment

The installer is a dedicated environment booted from removable media or a virtual disk. It should contain:
- Firmware and hardware discovery.
- Storage-device enumeration.
- A minimal display and input stack.
- Partition and filesystem tooling.
- Package verification and installation components.
- Diagnostics and logs export.

The installer must identify itself clearly and distinguish the source device from the target device.

## 3. Pre-install checks

Before writing to storage, the installer checks:
- Firmware mode and supported boot path.
- CPU architecture and required processor features.
- Available memory.
- Storage capacity and device health signals where available.
- Whether the target contains existing partitions or operating systems.
- Whether the selected NovaOS image matches the machine architecture.

Unsupported configurations must stop with a clear explanation. Warnings must not be presented as successful compatibility checks.

## 4. Disk and partition handling

The initial target should be a simple, documented partition layout suitable for UEFI systems. Exact partition sizes and filesystem choices remain open decisions.

Requirements:
- Show the selected physical disk by model and capacity.
- Require explicit confirmation before repartitioning or formatting.
- Never silently select a disk based only on enumeration order.
- Validate partition boundaries and alignment.
- Keep the EFI System Partition separate from the NovaOS system data partition.
- Record enough metadata to identify the installed system during recovery.

Dual-boot support should be treated as a later milestone after backup, boot-entry, and recovery behavior are tested.

## 5. Installation transaction

A safe installation flow is:

1. Select language, keyboard layout, and target device.
2. Run compatibility and storage checks.
3. Display the exact planned disk changes.
4. Require explicit confirmation for destructive changes.
5. Prepare partitions and filesystems.
6. Verify the signed system image and package metadata.
7. Install the base system into a staging or target root.
8. Generate system configuration and boot entries.
9. Validate required files and boot configuration.
10. Mark the installation complete and offer a reboot.

If installation fails, the installer must report which phase failed and avoid claiming the system is bootable.

## 6. Boot entries and recovery

The installer should create a clearly named UEFI boot entry when supported and provide a documented fallback path on the EFI System Partition.

Recovery requirements:
- Detect incomplete or invalid system installations.
- Preserve diagnostic logs when possible.
- Offer repair operations that do not reformat user data.
- Avoid deleting unknown EFI files or boot entries.
- Provide a manual recovery path if firmware boot-entry variables are unavailable.

## 7. Update model

Updates are delivered as authenticated repository metadata and signed packages, following the package-manager design.

The updater should distinguish:
- Application updates.
- System service and library updates.
- Kernel updates.
- Bootloader or firmware-facing updates.

Boot-critical updates require additional validation and a recovery plan. The first update implementation should avoid changing the active boot image in place.

## 8. Atomic system updates

Where storage and filesystem capabilities permit, updates should use two system slots or an equivalent staged deployment:

1. Verify update metadata and package signatures.
2. Check compatibility, dependencies, and available space.
3. Prepare the inactive system slot.
4. Install and validate all required files there.
5. Generate and validate the next boot configuration.
6. Mark the new slot as a one-time or trial boot target.
7. Boot the new system.
8. Confirm health only after essential services report readiness.
9. Promote the new slot to the active default after successful confirmation.

If the trial boot fails or health confirmation is not reached, firmware or the boot manager should select the previous known-good slot.

This design depends on a boot manager capable of tracking attempts and a reliable way for the running system to confirm health. It is not yet implemented.

## 9. User data and configuration

System updates must not overwrite user documents. Configuration migrations should be versioned and should retain a backup or recovery strategy.

An update must clearly state when a migration cannot be rolled back automatically. Applications must not silently use system-update privileges to modify unrelated user data.

## 10. Security requirements

- Verify signed metadata and package hashes before installation.
- Reject downgrade or replay attempts unless an explicit recovery policy permits them.
- Keep signing keys separate from build machines and release artifacts.
- Validate archive paths, file types, and permissions.
- Do not execute arbitrary package scripts as administrator.
- Log update identity, source, result, and failure phase.
- Restrict installer privileges to the installation environment and selected target.
- Never treat transport encryption alone as proof of authenticity.

## 11. NOVA and toolchain dependencies

The installer and updater are intended to use NOVA for native system components once the compiler, executable format, runtime, and system ABI are stable.

Until then, this document remains language-neutral. Any temporary implementation language must be explicitly scoped and must not become an accidental permanent dependency.

## 12. Testing strategy

- Virtual-machine installation tests on supported UEFI firmware.
- Tests proving the installer never modifies an unselected disk.
- Interrupted-installation tests at every transaction phase.
- Invalid signature, corrupt image, and incompatible architecture tests.
- Update interruption and rollback tests.
- Trial-boot failure and health-confirmation timeout tests.
- User-data preservation and configuration migration tests.
- Recovery tests with missing or damaged boot entries.

## 13. Staged implementation

1. Define the supported hardware profile and installation image format.
2. Implement read-only hardware and storage discovery.
3. Implement a dry-run partition plan.
4. Implement a verified base-system installer for virtual machines.
5. Add boot-entry creation and recovery diagnostics.
6. Define signed update metadata and integrate the package manager.
7. Implement staged system updates and trial boot.
8. Add tested rollback and user-data migration support.

## 14. Open decisions

- Which filesystem and partition layout should the first release support?
- Should the first installer target virtual machines only?
- Which boot manager owns trial-boot and rollback state?
- How should system slots be represented on disk?
- What health checks are required before promoting an update?
- How should recovery images and signing-key rotation be distributed?

These decisions must be resolved before implementing a production installer or updater.
