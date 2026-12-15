# Executable Format Design

**Status:** design draft only — no NovaOS executable loader or executable format is implemented.  
**Scope:** a portable, validated container for native user-space programs, including programs compiled from NOVA.

## 1. Goals

The initial executable format must be:
- Simple enough to parse in a small kernel or trusted loader.
- Explicit about architecture, ABI, and entry-point requirements.
- Strictly bounds-checked before any mapping or execution.
- Extensible through versioned metadata rather than ambiguous fields.
- Independent of source language: NOVA is the intended primary language, but the format describes the compiled program.

The format must not be confused with a package archive. A package can contain one or more executable files plus resources and metadata.

## 2. Initial format strategy

The first implementation should prefer an established object format if it meets NovaOS requirements. ELF is a candidate for the initial x86-64 target because it already describes loadable segments and symbols. This is a design choice to validate, not a final commitment.

If ELF is selected, NovaOS should define a strict supported subset rather than accept every ELF feature. Unsupported program headers, relocations, or dynamic-linking features must be rejected explicitly.

A custom executable container should be considered only if a documented requirement cannot be met safely with an established format.

## 3. Required compatibility fields

Every executable accepted by the process loader must identify or imply unambiguously:
- Format family and version.
- CPU architecture and machine type.
- Endianness and word size.
- NovaOS ABI version.
- Required executable permissions and segment properties.
- Entry-point address or entry-point resolution rule.
- Whether the program is static or requires a defined dynamic-linking model.

Compatibility is checked before process creation. Unknown mandatory features cause rejection.

## 4. Loadable segments

The loader operates on validated loadable segments. For every segment it must verify:
- File offset and file size are within the file.
- Memory size is at least the file size.
- Address arithmetic does not overflow.
- The target virtual range is valid and does not overlap forbidden regions.
- Alignment constraints are satisfied.
- Permissions are supported and do not request writable-and-executable memory by default.

Uninitialized memory is zero-filled according to the format's segment rules. The loader must not map file-controlled bytes over kernel memory or another process.

## 5. Relocations and linking

The initial user-space milestone should prefer statically linked executables to reduce loader complexity.

If relocations are required, the supported relocation types must be enumerated for each architecture and ABI version. Unknown relocation types are fatal errors. Relocation processing must validate every referenced symbol, section, and target range.

Dynamic linking, shared libraries, and runtime symbol resolution should be later milestones after the static loader is tested.

## 6. Entry point and process startup

The executable entry point is not an ordinary function call from the kernel. The process loader creates an initial user-mode context according to the ABI.

The initial process state should define:
- Entry instruction pointer.
- User stack and required alignment.
- Initial argument and environment representation.
- Auxiliary startup metadata, if adopted.
- A well-defined initial thread state.

The entry point must lie within an executable mapped segment. The process must not begin execution if any validation or mapping step fails.

## 7. NOVA toolchain contract

The NOVA compiler and linker must eventually agree with NovaOS on:
- Target triple and architecture.
- Object and executable output format.
- Calling convention.
- Data layout and alignment.
- Symbol naming and visibility.
- Relocation types.
- Stack and entry-point contract.
- Runtime initialization responsibilities.
- Debug information format.

This document does not invent NOVA syntax or assume compiler features that have not been verified. A compiler-produced test executable is required before this contract can be marked implemented.

## 8. Security requirements

- Parse untrusted executable files with strict bounds checking.
- Reject integer overflow, truncated headers, overlapping invalid ranges, and unsupported flags.
- Enforce per-process address-space isolation.
- Apply non-executable permissions to data by default.
- Never trust package metadata as a substitute for executable validation.
- Do not grant capabilities based solely on executable identity or filename.
- Keep executable loading separate from privileged kernel module loading.

## 9. Testing strategy

- Header parsing tests for valid, truncated, malformed, and oversized inputs.
- Segment range and arithmetic overflow tests.
- Alignment and permission validation tests.
- Invalid entry-point and overlapping-segment tests.
- Unsupported architecture, ABI, and relocation rejection tests.
- Golden files generated by a known toolchain.
- Fuzz testing of the parser before it handles untrusted files on a live system.
- End-to-end test that starts a minimal NOVA-produced user program when the compiler and kernel are ready.

## 10. Staged implementation

1. Confirm NOVA compiler object and executable output capabilities.
2. Select an established format and freeze a supported subset.
3. Define architecture and ABI identifiers.
4. Implement a host-side parser and validation test suite.
5. Implement static user-space loading.
6. Start a minimal user process and verify clean exit.
7. Add relocations and shared libraries only when required.

## 11. Open decisions

- ELF or another established format for the first target?
- Static-only first release or a minimal relocation subset?
- Which debug-information format should be standardized?
- How should executable ABI compatibility be versioned?
- What exact startup metadata should be passed to a new process?

No executable format is final until the NOVA toolchain and kernel loader can produce and consume the same tested artifact.
