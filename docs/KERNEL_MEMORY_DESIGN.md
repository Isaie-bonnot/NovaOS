# NovaOS — Kernel Memory Design

**Status:** design draft v0.1. This document defines responsibilities and invariants; it does not claim that a memory manager is implemented.

## 1. Goals

The memory subsystem must provide a safe foundation for the first x86-64 kernel while keeping architecture-specific details out of shared NOVA code.

It is expected to support:
- physical memory discovery and allocation;
- virtual address spaces and page mapping;
- a protected kernel address space;
- controlled memory allocation for kernel components;
- later process isolation and user-space memory;
- future AArch64 support without exposing x86 page-table details to shared code.

## 2. Scope and non-goals

This design covers kernel memory responsibilities and their interfaces.

It does not yet select exact virtual-address ranges, page-table bit layouts, allocator algorithms, heap policies, or NOVA syntax. Those decisions require a tested target ABI, architecture implementation, and hardware/emulator measurements.

No allocator, paging implementation, or memory-protection mechanism is implemented by this document.

## 3. Ownership and layers

### 3.1 Firmware handoff

The boot layer is responsible for:
- obtaining the firmware memory map;
- copying it into storage owned by NovaOS before firmware boot services are exited;
- describing each region with a normalized type, physical base, length, and attributes;
- identifying memory occupied by the kernel, boot information, modules, and firmware/runtime reservations.

The kernel must validate all ranges before using them. It must not assume that firmware descriptors are sorted, non-overlapping, or trustworthy without validation.

### 3.2 Physical memory manager (PMM)

The PMM owns physical page-frame allocation and release.

Initial responsibilities:
- track usable and reserved physical ranges;
- never allocate reserved, unavailable, or already-owned frames;
- allocate and release aligned page-frame runs;
- reserve frames used by the kernel, boot data, page tables, and device memory;
- expose statistics for diagnostics.

The first implementation should use a simple, auditable allocator. A bitmap is a reasonable initial candidate, but the choice remains open until memory-map sizes and performance are measured.

### 3.3 Virtual memory manager (VMM)

The VMM owns address-space page mappings.

Responsibilities:
- create and destroy address spaces;
- map and unmap virtual ranges;
- translate addresses where supported;
- enforce read/write/execute and user/supervisor permissions;
- prevent user mappings from exposing kernel-only memory;
- coordinate required translation-cache invalidation;
- reject misaligned, overflowing, or conflicting mapping requests.

Architecture-specific page-table structures belong behind an architecture interface. Shared code must not manipulate x86-64 page-table entries directly.

### 3.4 Kernel heap

The kernel heap provides variable-size allocations for kernel objects after the PMM and the minimum VMM facilities are available.

Requirements:
- define alignment guarantees;
- detect invalid sizes and arithmetic overflow;
- document allocation failure behavior;
- provide a matching deallocation operation;
- avoid silently treating physical and virtual addresses as interchangeable.

The initial heap algorithm is intentionally undecided. A small allocator can be selected after the kernel's object sizes and concurrency model are known.

## 4. Address and ownership rules

The implementation must distinguish at least:
- physical addresses;
- kernel virtual addresses;
- user virtual addresses;
- pointers valid only during boot.

Conversions between these domains must be explicit and validated. A physical address must never be dereferenced as a normal pointer unless a documented mapping makes that operation valid.

Every allocated frame or virtual range must have a clear owner. Ownership transfer must be explicit. Releasing memory twice, releasing reserved memory, or using memory after release must be treated as programming errors.

All base-plus-length calculations must check for integer overflow before range comparisons.

## 5. Permissions and isolation

The target permission model is:
- kernel code: executable and not writable after initialization where practical;
- kernel data: writable and non-executable where practical;
- user code: executable only where explicitly permitted;
- user data and stacks: non-executable by default;
- user address spaces: unable to map or access kernel-only pages;
- device memory: mapped only through explicit device-memory policies.

The architecture layer must document which protections are hardware-enforced and which are software conventions.

## 6. Suggested implementation order

1. Validate and normalize the boot memory map on the host with tests.
2. Define architecture-neutral memory-region and page-allocation contracts.
3. Implement and test a simple physical frame allocator.
4. Establish the initial kernel virtual mapping and architecture-specific page-table operations.
5. Add mapping validation, permission checks, and translation-cache handling.
6. Add a kernel heap only after page allocation and mapping are reliable.
7. Add per-process address spaces when process and user-mode work begins.
8. Add stress tests, fragmentation tests, and invalid-input tests.

Each step must have host-side tests where possible and emulator tests for hardware-dependent behavior.

## 7. NOVA implementation requirements

The eventual memory manager is intended to be written in NOVA. Before implementing it, the NOVA toolchain must demonstrate:
- a freestanding x86-64 target;
- fixed-width integer types and documented alignment;
- predictable structure layout;
- explicit control over runtime initialization and allocation;
- a documented calling convention and object-file format;
- safe interoperability with the small architecture-specific assembly boundary;
- testable behavior without requiring a booted machine for every unit test.

Until these capabilities exist and are verified, this repository should keep memory work at the specification and host-test level. Do not add pretend NOVA source or replace the intended implementation with a permanent C implementation.

## 8. Open decisions

The following decisions remain open:
- physical page size and supported page sizes per architecture;
- initial physical allocator algorithm;
- kernel and user virtual-address layout;
- direct physical-memory mapping policy;
- page-table root ownership and switching rules;
- heap allocator and synchronization strategy;
- memory accounting and diagnostic interfaces;
- NUMA and large-memory support, if needed later.

These decisions should be recorded in `docs/DECISIONS.md` when evidence is available.

## 9. Completion criteria

This design becomes an implementation only when:
- memory-map validation has executable tests;
- physical allocation never returns reserved frames in tests;
- mapping operations enforce alignment, overflow, and permission rules;
- kernel/user isolation is demonstrated in an emulator;
- failure cases are observable and documented.
