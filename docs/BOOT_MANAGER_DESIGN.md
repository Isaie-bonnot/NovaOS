# Boot Manager Design

Status: design draft, not implemented.
Target for the first implementation: x86-64 UEFI.
Primary system language: NOVA. Firmware-facing startup code may use a minimal architecture-specific bridge until the NOVA freestanding toolchain is verified.

## 1. Goals

The boot manager is responsible for selecting and starting an installed NovaOS kernel in a predictable, diagnosable way. It is not the kernel and must not silently take over responsibilities that belong to the kernel.

The first version should:
- start from UEFI removable media or an installed UEFI boot entry;
- locate a NovaOS boot configuration and candidate kernel image;
- validate basic image metadata and bounds before loading;
- collect the platform information required by the boot protocol;
- transfer control only through the documented boot handoff contract;
- provide a recoverable failure path when configuration or image validation fails.

Non-goals for the first version: graphical boot UI, network boot, secure-boot key management, multi-OS discovery beyond preserving firmware entries, and automatic update installation.

## 2. Startup stages

1. Firmware loads the EFI application and supplies the UEFI system table and image handle.
2. The boot manager initializes only the firmware services it needs.
3. It reads a bounded configuration file from the selected boot volume.
4. It resolves the configured kernel path relative to that volume; paths must not escape the selected root.
5. It reads the candidate image using bounded reads and validates its header, architecture, version, segment table, entry point, and all offset/size arithmetic.
6. It obtains the UEFI memory map and any supported framebuffer and platform metadata.
7. It prepares the boot information structure according to BOOT_PROTOCOL.md.
8. It performs the final memory-map retrieval and exits boot services using the firmware key associated with that map. If the key is stale, it retries the bounded sequence rather than using an invalid map.
9. It transfers control to the validated kernel entry using the exact architecture ABI defined by the boot protocol.

The precise image loading and relocation rules must be frozen with the executable-format specification before kernel loading is implemented.

## 3. Configuration

The initial configuration should be deliberately small and versioned. It should express:
- configuration format version;
- default entry identifier;
- a bounded list of boot entries;
- per entry: display label, kernel path, optional command-line string, and optional recovery marker.

Configuration parsing must reject unknown required versions, duplicate identifiers, unterminated strings, excessive entry counts, oversized fields, invalid paths, and integer overflow. Unknown optional fields may be ignored only when the format explicitly marks them as optional.

No executable code, shell commands, or arbitrary script expressions are allowed in configuration.

## 4. Kernel image validation

Before loading, the boot manager must validate:
- supported machine architecture and image format version;
- header and table sizes;
- segment count and every segment's file and memory ranges;
- alignment and overlap constraints;
- executable entry point membership in an executable loaded segment;
- destination memory availability and arithmetic overflow;
- image size limits.

Malformed images must fail closed. A checksum detects accidental corruption but is not a substitute for an authenticated signature. Secure Boot integration is a separate future design.

## 5. Memory ownership and handoff

The boot manager must distinguish firmware-owned, loader-owned, reserved, and kernel-reserved memory. It must not overwrite firmware or reserved regions. Every allocation that must survive handoff must be represented in the boot information structure or have a lifetime explicitly defined by the protocol.

After a successful ExitBootServices call, the boot manager must not call boot services. Runtime services are not assumed available unless the boot protocol explicitly describes their status and memory requirements.

## 6. Failure and recovery

Failures should have stable categories: configuration unavailable, unsupported format, image not found, image invalid, memory allocation failure, firmware handoff failure, and unsupported platform.

The first implementation can report these through the UEFI console and return to firmware when safe. It must not attempt to continue with partially validated state. A future recovery entry may boot a known-good previous kernel, but rollback policy belongs to the installer/update design.

## 7. Security requirements

- Bound all file reads and configuration sizes.
- Validate all untrusted metadata before allocation or execution.
- Avoid integer overflow in offsets, lengths, and address calculations.
- Do not interpret configuration as code.
- Do not trust a kernel merely because its filename or path looks expected.
- Keep diagnostic output free of secrets.
- Treat external boot media as untrusted input.

## 8. Implementation sequence

1. Freeze the boot protocol and image-format contracts.
2. Add a host-side parser for the configuration format and malformed-input tests.
3. Implement UEFI volume discovery and bounded file reads.
4. Implement image validation without transferring control.
5. Add memory-map collection and boot-info construction.
6. Implement ExitBootServices retry handling.
7. Add a minimal architecture transfer bridge and a NOVA kernel entry only after the NOVA ABI is verified.
8. Test under OVMF/QEMU before attempting physical hardware.

## 9. Acceptance criteria

The design is ready to move toward implementation when:
- configuration and image formats are versioned;
- every input has explicit size and count limits;
- boot protocol ownership and lifetime rules are unambiguous;
- malformed configurations and images are rejected in host tests;
- QEMU tests cover successful handoff and representative failures;
- no unverified NOVA syntax or ABI is assumed.

## 10. Related specifications

- BOOT_PROTOCOL.md
- EXECUTABLE_FORMAT_DESIGN.md
- NOVA_FREESTANDING.md
- INSTALLER_AND_UPDATE_DESIGN.md
- LOGGING_AND_DIAGNOSTICS_DESIGN.md
