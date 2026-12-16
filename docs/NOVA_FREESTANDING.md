# NOVA as the Native NovaOS System Language

**Status:** architectural requirement and implementation plan.

## 1. Project requirement

NOVA is the intended primary language of NovaOS. This is not a plan to write a conventional C operating system and later translate it. The operating system's own components should be designed around NOVA from the beginning.

The initial firmware entry may require a small amount of C and architecture-specific assembly while the NOVA compiler is still being developed. This is a bootstrap constraint, not a change in the project's language goal.

## 2. Intended language ownership

| Component | Intended implementation |
|---|---|
| UEFI entry / earliest CPU startup | Minimal C and assembly bootstrap, until NOVA can target this environment |
| Shared boot protocol definitions | NOVA declarations once the compiler supports fixed-width layout; temporary C-compatible definitions may be used for interoperability |
| Kernel core | NOVA |
| Memory manager and scheduler | NOVA, with narrowly scoped architecture-specific assembly where unavoidable |
| Hardware abstraction layer | NOVA interfaces plus small architecture-specific assembly |
| System services | NOVA |
| NOVA runtime and standard system libraries | NOVA, with compiler/runtime intrinsics where required |
| Native applications and desktop services | NOVA |

The table describes the target, not currently implemented code.

## 3. Compiler capabilities required

NovaOS cannot compile a kernel using a hosted application compiler alone. The NOVA toolchain needs a documented freestanding target and must provide or define:

1. **Target selection:** at minimum x86-64 initially, with an explicit target triple or equivalent target configuration.
2. **Object output:** a documented relocatable object format and a linker-compatible output pipeline.
3. **ABI:** calling convention, argument passing, return values, stack alignment, register preservation, symbol naming, and data layout.
4. **Fixed-width integer types:** exact-width unsigned and signed integers for hardware and protocol structures.
5. **Layout control:** predictable structure size, alignment, and field offsets.
6. **Freestanding mode:** no implicit operating-system calls, hosted runtime, or mandatory process startup.
7. **Runtime control:** a minimal initialization path that can run before heap allocation or global constructors.
8. **Memory model:** explicit rules for pointers, volatile/MMIO access, and memory ordering.
9. **Assembly / intrinsics boundary:** a safe, documented way to call architecture-specific routines.
10. **Diagnostics and tests:** compiler tests for ABI layout, generated object files, and linking.

These are requirements to implement and verify in the NOVA repository. This document does not assume they already exist.

## 4. Bootstrap strategy

The transition must be incremental and measurable:

- **Stage A — Firmware bridge:** keep the smallest working UEFI entry in C/assembly. Its responsibility is limited to entering the loader and preparing a handoff.
- **Stage B — NOVA compiler target:** add a freestanding x86-64 target and prove it with a tiny NOVA program that produces a valid object file.
- **Stage C — NOVA kernel entry:** call a NOVA function from a minimal architecture-specific entry stub, using a tested ABI.
- **Stage D — Kernel foundations:** implement suitable shared kernel logic in NOVA, with assembly only for operations the language cannot express.
- **Stage E — NOVA-first system:** implement system services, runtime, and native applications in NOVA.
- **Stage F — Self-hosting:** consider building the NOVA compiler with NOVA only after the language and toolchain are mature enough.

A stage is complete only when it builds and has a reproducible test.

## 5. Repository relationship

- NovaOS owns the operating-system architecture, boot protocol, kernel interfaces, and integration tests.
- The separate NOVA repository owns the language specification, compiler, object generation, ABI definition, and runtime implementation.
- Changes to the compiler ABI that affect NovaOS must be documented and versioned in both projects.

## 6. Non-goals

- Do not write large kernel subsystems in C merely because it is currently easier.
- Do not invent NOVA source syntax before checking the actual language specification.
- Do not claim NOVA kernel support until the compiler can produce and link the required freestanding binary.
- Do not make the entire kernel depend on hosted libraries or firmware services.

## 7. Explicit byte-order handling

NOVA's fixed-width `byte_swap` primitive is useful for protocol and binary-format boundaries. NovaOS can use it in future NOVA network and storage code, provided that:
- fields keep their declared fixed-width signed or unsigned type;
- protocol byte order is stated explicitly rather than inferred from the host;
- conversion occurs exactly once at each encode/decode boundary;
- native target endianness and serialized byte-array behavior are verified by compiler and integration tests.

The current NovaOS example is an interpreter-level prototype only. It does not serialize bytes, send packets, access a network device, or establish a native ABI.
