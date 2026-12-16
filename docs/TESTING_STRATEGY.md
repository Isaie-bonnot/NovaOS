# NovaOS Testing Strategy

Status: partial implementation. Repository checks, tooling unit tests, GNU-EFI compilation, and a QEMU/OVMF firmware-entry smoke test run in CI; the broader kernel and NOVA test system remains a design.
Purpose: define how NovaOS changes will be checked from host-side utilities through firmware boot and, later, kernel and user-space behavior.

## 1. Principles

- Every milestone has observable acceptance criteria.
- Prefer deterministic tests that do not require physical hardware.
- Test parsers and validation logic with malformed as well as valid inputs.
- Keep host tests separate from target binaries and firmware execution.
- A passing build is not proof that the OS boots correctly.
- Record toolchain versions and test commands so results can be reproduced.
- Never mark a milestone complete solely because its documentation exists.

## 2. Test layers

### Layer A — Repository and static checks

Run on every change:
- repository structure validation;
- formatting and whitespace checks where configured;
- shell syntax checks for scripts;
- compiler warnings treated as errors for newly introduced target code where practical;
- documentation links and required section checks when tooling exists.

### Layer B — Host-side unit tests

Run parsers and architecture-independent algorithms as ordinary host programs:
- boot configuration parser;
- boot protocol record validation;
- executable header and segment validation;
- memory-range arithmetic and overlap detection;
- device identity matching;
- IPC message framing and bounds;
- package metadata parsing.

Host tests must not pretend to validate privileged CPU behavior or real device access.

### Layer C — Cross-compilation and linking

Once the NOVA compiler supports a documented freestanding target:
- compile minimal programs for the exact target triple;
- inspect object format, symbols, relocations, sections, and alignment;
- link a minimal kernel entry;
- verify ABI assumptions with small compiler-generated probes;
- retain build artifacts and compiler version information.

No kernel NOVA source should be considered valid until the actual compiler accepts it and the resulting binary is inspected.

### Layer D — Firmware and emulator tests

The current CI pipeline builds the normal EFI application and launches a separate test-only build under QEMU + OVMF. A QEMU debug-exit marker after initialization and console-output calls confirms that firmware reached the application. This does not yet verify the exact text rendered on a physical display or kernel loading.

Future tests should use QEMU with OVMF for:
- firmware discovers and launches the EFI application;
- expected console diagnostics appear;
- missing or malformed configuration fails safely;
- invalid kernel image is rejected;
- memory-map acquisition and ExitBootServices retry behavior are exercised;
- valid handoff reaches a test kernel entry when that stage exists.

A test that only launches the current EFI proof-of-life application does not demonstrate kernel loading.

### Layer E — Kernel integration tests

As kernel facilities become available, add isolated tests for:
- physical and virtual memory invariants;
- interrupt registration and dispatch;
- timer behavior;
- scheduler state transitions;
- IPC permissions and message bounds;
- driver resource ownership;
- filesystem and syscall validation.

Tests that can crash the kernel should run in disposable virtual machines with bounded timeouts and captured serial logs.

### Layer F — Hardware compatibility

Physical hardware testing comes after emulator coverage. Maintain a small compatibility matrix with machine model, firmware mode, CPU architecture, tested devices, known limitations, and test date. Never infer support for all hardware from one successful machine.

## 3. CI pipeline

The current workflow implements:

1. Repository structure and documentation-link checks.
2. Host-side unit tests for the repository tooling.
3. Shell syntax checks for both UEFI runner scripts.
4. GNU-EFI x86-64 compilation and PE32+ EFI artifact validation.
5. QEMU/OVMF firmware-entry smoke test.
6. Build provenance manifest and short-lived EFI artifact upload; QEMU logs are retained on failure.

Future pipeline stages remain planned:
- Cross-compilation checks when the NOVA toolchain is available and pinned.
- Kernel and user-space integration tests.
- Broader firmware, hardware, and compatibility coverage.

Each stage must report its own result. If a runner cannot support nested virtualization or required firmware packages, mark that stage as unavailable rather than silently treating it as passed.

## 4. Test data and failure cases

Maintain small, deterministic fixtures for:
- valid minimum-size records;
- truncated headers;
- oversized lengths and counts;
- arithmetic overflow boundaries;
- invalid alignment;
- overlapping memory ranges;
- unknown required versions;
- invalid identifiers and paths;
- permission-denied and missing-resource cases.

Fuzzing can later target pure parsers and validators. Fuzz tests must have memory, input-size, and execution-time limits.

## 5. Logs and artifacts

For every CI run, retain:
- commit identifier;
- toolchain and dependency versions;
- exact commands;
- pass/fail/skip status per stage;
- relevant compiler output;
- QEMU serial and firmware logs;
- test artifacts needed to reproduce a failure.

Do not upload credentials, private keys, personal files, or unrelated machine data as artifacts.

## 6. Failure handling

A failure report should identify:
- the stage that failed;
- the command or test name;
- the first actionable error;
- whether the failure is reproducible;
- the relevant commit and environment.

A failed test must block milestone completion. Automatic retries may be used for known transient infrastructure failures, but must not hide deterministic code failures.

## 7. Definition of done

A feature is complete only when:
- implementation exists;
- tests cover normal and relevant invalid cases;
- the build is reproducible from documented instructions;
- CI reports the applicable checks;
- known limitations are recorded;
- the roadmap status reflects verified implementation, not intention.

## 8. Initial practical priorities

Before a NOVA kernel exists:
1. Keep the existing repository structure and shell checks passing.
2. Add host-side tests for boot protocol and executable-format validators when those validators are implemented.
3. Manually verify the normal UEFI application's visible console output and return to firmware; the automated QEMU entry smoke test already passes.
4. Add a pinned NOVA compiler CI job only after its installation and target interface are documented.

## 9. Related specifications

- ROADMAP.md
- BUILDING.md
- BOOT_PROTOCOL.md
- BOOT_MANAGER_DESIGN.md
- EXECUTABLE_FORMAT_DESIGN.md
- LOGGING_AND_DIAGNOSTICS_DESIGN.md
