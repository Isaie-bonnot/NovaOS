# Boot Test Matrix

Status: planning document; no kernel handoff is implemented yet.
Purpose: make boot-related claims precise and prevent a firmware proof-of-life test from being mistaken for a complete OS boot.

## 1. Test environments

| Environment | Intended use | Status |
|---|---|---|
| QEMU + OVMF, x86-64 | Repeatable UEFI application testing | Planned; not yet verified in this repository |
| Physical x86-64 UEFI machine | Compatibility spot-check after emulator tests | Not started |
| QEMU AArch64 firmware | Future architecture validation | Out of scope for the first milestone |

The exact QEMU and OVMF versions, host distribution, and firmware image paths must be recorded with each test result.

## 2. Milestone M1: firmware proof of life

The current EFI program prints a short firmware-console message and returns successfully. It does not load a kernel.

| Case | Setup | Expected observation | Status |
|---|---|---|---|
| M1-01 | Build EFI application with GNU-EFI | EFI image is produced | **Passed** in GitHub Actions run 71 (commit `b4acdc1`) |
| M1-02 | Launch image in QEMU + OVMF | Firmware starts the application and the test marker is reached after library initialization and console calls | **Passed** in GitHub Actions run 96 (commit `f0e7e07`) |
| M1-03 | Observe firmware console | Expected NovaOS bootstrap text appears | Not run / not verified |
| M1-04 | Application returns | Control returns to firmware or boot manager | Not run / not verified |
| M1-05 | Missing QEMU executable | Runner exits with a clear error | Scripted; execution not verified |
| M1-06 | Missing EFI image | Runner explains that the build is required | Scripted; execution not verified |
| M1-07 | Missing OVMF files | Runner explains the required environment variables | Scripted; execution not verified |

M1 is complete only after the build and emulator cases are executed successfully and their environment and results are recorded.

## 3. Future milestone M2: loader and handoff

These cases must not be marked runnable until the boot protocol, executable format, and entry ABI are frozen and implemented.

| Case | Input or condition | Expected result |
|---|---|---|
| M2-01 | Valid versioned boot configuration | Configuration is accepted |
| M2-02 | Truncated configuration | Rejected without out-of-bounds access |
| M2-03 | Unsupported required format version | Rejected with a stable diagnostic |
| M2-04 | Missing kernel image | Safe failure; no transfer of control |
| M2-05 | Truncated or malformed kernel image | Rejected before loading |
| M2-06 | Overflowing segment range | Rejected before allocation or mapping |
| M2-07 | Stale UEFI memory-map key | Loader refreshes map and follows bounded retry policy |
| M2-08 | Valid image and boot information | Kernel entry receives the documented handoff |

## 4. Test result record

Each executed case should record:
- test identifier;
- date and time in UTC;
- source commit;
- host operating system;
- QEMU and OVMF versions;
- build toolchain versions;
- exact command;
- expected and observed result;
- pass, fail, blocked, or not-run status;
- log or artifact reference;
- issue link for failures, when one exists.

Do not label a case passed from an expected result alone. A human or automated test must observe the result.

## 5. Serial and console diagnostics

When kernel execution is introduced, prefer a serial log capture in QEMU for automated assertions. Firmware console output and kernel serial output are different channels and should be identified separately.

Logs should be bounded, reproducible, and free of secrets. A missing log must not be interpreted as a successful boot.

## 6. Exit criteria

- M1: build and QEMU/OVMF execution are recorded and reproducible.
- M2: malformed-input tests and a real kernel handoff are verified.
- Later kernel milestones: each subsystem has isolated tests and integration coverage.
- Physical hardware support: list only the exact configurations actually tested.

## 7. Related specifications

- ROADMAP.md
- BUILDING.md
- BOOT_PROTOCOL.md
- BOOT_MANAGER_DESIGN.md
- TESTING_STRATEGY.md
- LOGGING_AND_DIAGNOSTICS_DESIGN.md
