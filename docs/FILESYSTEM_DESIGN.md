# NovaOS — Filesystem Design

**Status:** design draft v0.1. This document describes the intended filesystem architecture. It does not claim that a filesystem, block driver, partition parser, or persistent storage support is implemented.

## 1. Goals and scope

NovaOS needs a storage stack that can discover storage devices, expose block-oriented access, interpret partitions, and provide a filesystem interface to kernel services and applications.

The initial design targets x86-64 on UEFI systems. Interfaces should remain architecture-neutral where practical. The intended implementation language is NOVA after its freestanding capabilities and ABI are verified.

Initial goals:
- separate physical storage devices from partition and filesystem logic;
- support read-only access before enabling writes;
- keep filesystem-specific code behind a common interface;
- validate all on-disk metadata before trusting it;
- make failures explicit and avoid corrupting unrelated data;
- support host-side tests using disk-image fixtures.

Out of initial scope: journaling, encryption, RAID, network filesystems, removable-media hotplug guarantees, and advanced caching policies.

## 2. Layered architecture

The storage path is divided into layers:

1. **Device driver:** communicates with a physical or virtual storage controller.
2. **Block device interface:** exposes bounded reads and, when supported, writes in logical blocks.
3. **Partition layer:** identifies partitions and their byte/block ranges.
4. **Filesystem driver:** interprets a filesystem's metadata and directory structure.
5. **VFS (Virtual Filesystem):** provides a common namespace and file operations.
6. **User-facing services:** expose files through controlled handles and system calls.

Each layer validates its inputs and reports errors to the layer above. Filesystem code must not access controller registers directly.

## 3. Block device contract

A block device should expose immutable geometry:
- logical block size;
- total logical block count;
- device identifier and capabilities;
- read-only status.

The basic operations are:
- read a bounded range of logical blocks;
- write a bounded range only when the device and policy permit it;
- flush pending writes when the hardware supports it.

Every request must validate integer overflow, start/end bounds, buffer length, alignment requirements, and device state. A failed operation must return a defined error rather than silently reporting success.

The first milestone should support read operations only. Writes should remain disabled until error handling, flush semantics, and recovery behavior are tested.

## 4. Device discovery and drivers

Device discovery belongs to the platform/driver layer, not the filesystem.

The first emulator target may use a simple virtual block device exposed by QEMU. The exact controller and transport are implementation decisions that depend on available boot information and driver support.

A driver must:
- identify the device and its supported features;
- validate device-reported geometry;
- reject unsupported command modes;
- handle timeouts and device errors;
- avoid blocking in interrupt context;
- expose a stable block-device interface to upper layers.

DMA, interrupt-driven I/O, and hotplug should be added only with explicit buffer-lifetime and synchronization rules.

## 5. Partition discovery

Partition parsing must operate on a bounded block-device view. The initial candidate is GPT, which is common on UEFI installations.

A GPT parser must validate:
- signature and revision;
- header size and checksum;
- usable-LBA range;
- partition-entry size and count;
- entry-array bounds and checksum;
- partition start/end ranges;
- overlap and out-of-device references.

Protective MBR data may be recognized but must not be treated as proof that GPT metadata is valid. Invalid or unsupported tables should produce a clear diagnostic and no mountable partitions.

Partition parsing should be tested against valid, truncated, corrupted, overlapping, and out-of-range disk images.

## 6. Virtual filesystem (VFS)

The VFS provides a filesystem-independent API. It should represent:
- mounted filesystems and mount points;
- directory entries;
- file and directory objects;
- open file descriptions;
- per-process file handles.

Conceptual operations:
- mount and unmount;
- lookup a path component;
- open and close;
- read and write;
- enumerate a directory;
- query metadata;
- create, remove, and rename entries when the filesystem supports them.

The VFS must define path normalization, root handling, separator rules, maximum path/component lengths, and behavior for symbolic links before those features are exposed. The first implementation can omit symbolic links.

## 7. Filesystem driver interface

A filesystem driver translates VFS operations into filesystem-specific metadata and data access.

The interface should make capabilities explicit, for example:
- read-only or read-write;
- case sensitivity;
- supported object types;
- maximum file and component sizes;
- timestamp and permission support.

The first filesystem should be chosen for implementation simplicity and testability, not feature count. A small read-only filesystem is a reasonable first milestone. FAT support may be considered later for removable-media interoperability, after the VFS and block-device contracts are stable.

Never infer that a filesystem is safe to write merely because it can be mounted read-only.

## 8. Caching and consistency

The first version should prefer correctness and bounded memory use over aggressive caching.

Potential caches include:
- block cache;
- filesystem metadata cache;
- directory lookup cache.

Each cache needs a clear invalidation and ownership policy. Cache entries must not outlive their device or mount. If writes are later introduced, the design must specify ordering, flush behavior, and what happens after partial failure or power loss.

No write-back cache should be enabled in the initial read-only milestone.

## 9. Security and isolation

All on-disk values are untrusted input. Parsers must use checked arithmetic and validate every offset and length before reading.

The kernel must not expose raw kernel pointers as file handles. Processes should access files through validated handles or capabilities. Permission checks belong at a clearly defined boundary and must not be bypassed by alternate VFS paths.

Mounting removable or externally supplied media should be treated as parsing untrusted data. Filesystem drivers should be testable in isolation and should fail closed on malformed metadata.

## 10. Error model

Define a small stable set of errors, such as:
- invalid argument;
- out of range;
- unsupported format or feature;
- I/O failure;
- corrupt metadata;
- not found;
- permission denied;
- read-only;
- resource exhausted;
- busy.

Errors should preserve enough context for diagnostics without exposing internal addresses or sensitive kernel state to user applications.

## 11. Suggested implementation order

1. Define block-device types and checked range helpers.
2. Build host-side tests for range validation and integer-overflow cases.
3. Implement a memory-backed block device for deterministic tests.
4. Implement a read-only image-backed block device for emulator testing.
5. Add GPT parsing with malformed-image test fixtures.
6. Define VFS objects, handles, and path rules.
7. Implement a minimal read-only filesystem driver.
8. Add mount and lookup tests.
9. Add a QEMU virtual disk integration test after the driver path exists.
10. Design write support, flush ordering, and recovery separately before enabling writes.

## 12. NOVA implementation requirements

Before implementing the storage stack in NOVA, the toolchain must provide:
- freestanding compilation and a documented ABI;
- fixed-width integer types and checked arithmetic support;
- predictable structure layout;
- explicit buffer and pointer ownership rules;
- safe interfaces for hardware access and synchronization;
- host-testable modules where possible.

Until these requirements are verified, keep this work at the design and test-specification level. Do not add placeholder NOVA code that cannot be compiled or executed.

## 13. Open decisions

- Initial block-device transport and emulator configuration.
- GPT-only first release or support for another partition format.
- First filesystem format.
- Path encoding and normalization rules.
- File-handle and capability representation.
- Metadata and timestamp model.
- Mount lifecycle and failure recovery.
- Whether user applications can request mounts or only system services can.
- Write ordering, flush, and crash-consistency guarantees.

Record decisions in `docs/DECISIONS.md` only when backed by implementation evidence.

## 14. Completion criteria

This design is implemented only when:
- block-device range validation has automated tests;
- malformed GPT images are rejected safely;
- a virtual disk can be discovered and read in the emulator;
- a filesystem can be mounted read-only;
- VFS lookup and file reads return correct data;
- malformed metadata produces controlled errors;
- process file handles enforce ownership and permission rules.
