# NOVA Compiler Integration Gate

**Status:** integration checklist; no NOVA freestanding compiler capability is assumed to exist until it is demonstrated by a reproducible build.

This document is the acceptance gate between the NOVA language toolchain and NovaOS. The NOVA repository owns compiler implementation. NovaOS owns the target requirements and integration tests. Do not copy or reimplement compiler internals here.

## 1. Integration rule

A compiler feature is accepted only when all four items exist:

1. A documented language or toolchain contract.
2. A minimal source program using only documented syntax.
3. A reproducible compiler command and generated artifact.
4. A test that checks the artifact or its runtime behavior.

A feature described as planned, partially implemented, or supported in hosted mode is not automatically available to the operating system.

## 2. Required gates

| Gate | Required proof | NovaOS use |
|---|---|---|
| Target selection | Explicit x86-64 target and documented target properties | Generate code for the first NovaOS machine target |
| Freestanding compilation | Program compiles without host OS headers, libraries, or startup files | Kernel and early system code |
| Object output | Documented object format accepted by the selected linker | Link a NOVA kernel image |
| Calling convention | Tested argument, return, stack, and register rules | Call NOVA from a minimal entry bridge |
| Data layout | Tested integer widths, pointer width, alignment, and structure offsets | Safely consume boot information |
| Entry point | Documented way to select a native entry symbol without hosted startup | Enter the kernel without a hosted runtime |
| Memory access | Defined pointer, volatile/MMIO, and ordering semantics | Hardware and memory-management code |
| Runtime control | No implicit heap, global constructors, or hosted initialization requirement | Start before the kernel allocator exists |
| Assembly boundary | Documented intrinsic or foreign-function mechanism | Keep architecture-specific operations narrow |
| Diagnostics | Stable errors and reproducible compiler output | Debug kernel build failures |

## 3. First proof program

The first proof must be a tiny NOVA program that does not allocate memory, access files, print through a hosted console, or call an operating-system API.

The exact source syntax is intentionally not written here. It must be copied from the current NOVA language specification after the compiler owner confirms it is implemented.

Acceptance requires:
- successful compilation for x86-64 freestanding mode;
- a valid relocatable object or another explicitly documented linker input;
- inspection of the object machine type and symbol table;
- no unexpected hosted-runtime imports;
- a documented entry symbol and calling convention;
- a repeatable command suitable for CI.

## 4. Boot-information compatibility proof

Before a NOVA kernel consumes the boot protocol, compile a small layout-check program or equivalent compiler test that verifies:
- fixed-width integer sizes;
- structure size and alignment;
- every boot-header field offset;
- little-endian representation;
- pointer width for the selected target.

The values must match the versioned NovaOS boot protocol. If the language cannot yet express the required layout, do not work around it by guessing or silently packing data differently.

## 5. First kernel-entry proof

Only after the previous gates pass:

1. Keep the existing UEFI application as a temporary loader/bridge.
2. Add a minimal architecture-specific entry stub only where required by the verified ABI.
3. Link a tiny NOVA function into a kernel test image.
4. Pass a validated boot-information pointer using the documented convention.
5. Have the NOVA entry validate the protocol header and report a deterministic success marker through a deliberately chosen debug interface.
6. Run the test under QEMU + OVMF.
7. Record the compiler version, target options, linker version, artifact hash, and test result.

The first successful test proves only that control entered NOVA code. It does not prove memory management, scheduling, drivers, or a complete operating system.

## 6. C and assembly budget

The existing C UEFI proof-of-life application is temporary infrastructure, not the intended kernel.

Until NOVA can replace it:
- do not add kernel subsystems in C;
- do not add hosted C libraries to the kernel design;
- keep C limited to firmware-facing bootstrap work that cannot yet be expressed and compiled in NOVA;
- keep assembly limited to documented architecture entry and CPU operations;
- record every new exception and its removal condition.

When the NOVA kernel-entry proof passes, replace the current proof-of-life application with a loader that loads the NOVA kernel. Remove bootstrap code only when an equivalent tested path exists.

## 7. Current status

The following are verified in NovaOS CI:
- GNU-EFI x86-64 application builds;
- the test-only EFI application reaches its QEMU + OVMF execution marker;
- repository and documentation checks pass.

The following remain unverified and are therefore blocked:
- NOVA freestanding x86-64 compilation;
- NOVA object generation and linking;
- NOVA ABI and data-layout compatibility;
- a NOVA kernel entry;
- kernel loading and boot-information handoff.

## 8. Ownership and synchronization

- NOVA repository: language syntax, compiler, object generation, ABI, runtime, and compiler tests.
- NovaOS repository: boot protocol, kernel integration requirements, loader, and QEMU integration tests.
- Any ABI change affecting boot structures or kernel entry must be recorded in both repositories before the integration test is updated.

Never invent NOVA syntax or claim support based only on a roadmap item. Ask the compiler implementation for an artifact and a test result.

## 9. Fixed-width byte-order operations

The current NOVA bootstrap exposes `byte_swap(value)` for fixed-width signed and unsigned integers. NovaOS may use this primitive when decoding or encoding protocol fields, but the operation must remain explicit at the boundary:
- the input must retain a fixed-width type such as `u16`, `u32`, or `i16`;
- the result must retain the exact same type;
- signed values are byte-swapped at their declared width and reinterpreted using two's-complement representation;
- tests must cover representative widths, signed values, and involution (swapping twice restores the original bit pattern).

This primitive alone is not packet serialization, a network driver, or proof of the target machine's endianness. The compiler's native target representation and the protocol's byte order must still be specified and tested separately. NovaOS has an interpreter-level example in `prototypes/nova/network_byte_order.nova`; it is not native kernel code and has not been executed in this workflow.
