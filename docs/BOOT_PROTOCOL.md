# NovaOS Boot Handoff Protocol

**Status:** design draft v0.1 — not implemented.  
**Scope:** firmware loader to kernel handoff, initially x86-64 UEFI.

This document defines the information the boot stage must provide to the kernel. It deliberately does not prescribe a kernel executable format or NOVA calling convention yet; those must be agreed with the NOVA compiler and linker toolchain before implementation.

## 1. Goals

- Keep firmware-specific structures out of the kernel's permanent interfaces.
- Make the handoff versioned and extensible.
- Use fixed-width fields and explicit units.
- Keep architecture-specific startup separate from shared boot information.
- Allow a future AArch64 implementation to provide the same logical information.

## 2. Handoff lifecycle

The intended sequence is:

1. UEFI starts the NovaOS EFI application.
2. The loader validates its configuration and the kernel image.
3. The loader obtains the final UEFI memory map.
4. The loader prepares a NovaOS-owned boot information block and normalized memory-map entries.
5. The loader calls `ExitBootServices` using the current memory-map key. If the key is stale, it must refresh the map and retry according to the UEFI rules.
6. Architecture-specific entry code transfers control to the kernel with a pointer to the boot information block.
7. The kernel validates the signature, version, structure size, and every referenced range before using it.

After `ExitBootServices`, the loader must not call UEFI Boot Services. Runtime Services are a separate optional facility and are not assumed by this protocol.

## 3. Common header

The first version of the boot information block is planned to contain:

| Field | Type | Meaning |
|---|---|---|
| signature | 8 bytes | Constant identifying a NovaOS boot block |
| protocol_major | u16 | Incompatible protocol version |
| protocol_minor | u16 | Backward-compatible protocol revision |
| header_size | u32 | Size of the common header |
| total_size | u32 | Total bytes in the boot information block |
| architecture | u32 | Stable NovaOS architecture identifier |
| flags | u64 | Presence and capability flags |

All integer fields use little-endian byte order. The exact signature bytes and numeric architecture identifiers must be frozen before code is written.

## 4. Referenced data

The common header will be followed by or reference versioned records for:

### Memory map

Each normalized memory entry contains:
- physical base address (u64)
- length in bytes (u64)
- NovaOS memory type (u32)
- attributes (u64)

The loader converts firmware-specific descriptors into this format. The kernel must not depend on the layout of an EFI memory descriptor.

Memory types must distinguish at least usable memory, reserved memory, firmware/reclaimable memory, loader memory, kernel image memory, and memory-mapped device regions. Exact numeric values are reserved for a later protocol revision.

### Framebuffer (optional)

When firmware provides a usable linear framebuffer, its record contains:
- physical base address
- byte size
- width and height in pixels
- pixels per scan line
- pixel format identifier

The kernel must treat the framebuffer as optional and validate that the reported dimensions fit within its byte range.

### Kernel image (required)

The handoff identifies the loaded kernel image's physical range and entry address. The image format, relocation model, virtual-address policy, and entry ABI remain open decisions and must be specified before a loader implementation is accepted.

### Firmware information (optional)

Firmware vendor strings and runtime-service pointers are not required by the first kernel. Any future firmware runtime access must be explicitly negotiated and documented.

## 5. Validation rules

The kernel must reject a handoff when:
- the signature is invalid;
- the major protocol version is unsupported;
- the declared sizes are too small, overflow, or exceed the accessible handoff region;
- a referenced array has an invalid count, stride, or range;
- required kernel-image information is missing or inconsistent;
- memory ranges overflow or violate required alignment.

Unknown optional records and unknown flag bits must be ignored when the protocol version permits it.

## 6. NOVA boundary

The boot information layout is a binary interface, not a C-only interface. The eventual NOVA kernel will consume the same fixed-width fields through NOVA declarations or compiler-supported foreign-function bindings.

The exact kernel entry calling convention must match the NOVA compiler's documented target ABI. Until that exists, do not invent a NOVA syntax or silently freeze a C ABI as the permanent system ABI.

## 7. Open decisions before implementation

- Exact signature and architecture identifiers.
- Record layout, alignment, and whether records are inline or offset-based.
- Kernel executable format and relocation strategy.
- x86-64 entry calling convention and stack requirements.
- AArch64 entry requirements.
- Memory-map type numeric values.
- Whether ACPI platform-table discovery belongs in v1.

## 8. Acceptance criteria

This draft becomes an implementation specification only after the open decisions above are resolved. An implementation must include:
- compile-time layout checks;
- a host-side protocol validator with malformed-input tests;
- a UEFI/QEMU test that exercises the real handoff;
- matching documentation for x86-64 and, later, AArch64.
