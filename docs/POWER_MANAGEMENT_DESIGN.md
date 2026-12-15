# Power Management Design

**Status:** design draft, not implemented  
**Version:** 0.1  
**Scope:** system power states, CPU idle, device power, and orderly shutdown

## 1. Goals

NovaOS should manage power transitions through explicit, coordinated interfaces. The initial implementation should prioritize predictable shutdown and safe idle behavior before advanced sleep states.

Power management is platform-dependent. A feature must not be marked supported until firmware tables, hardware behavior, and resume paths are tested on a defined target.

## 2. Responsibility boundaries

- **Kernel power core:** coordinates global transitions and tracks system power state.
- **Architecture layer:** performs CPU-specific idle and low-level transition operations.
- **Platform firmware interface:** interprets supported ACPI or platform-specific power descriptions.
- **Device manager:** coordinates device quiescence and restoration.
- **Power service:** exposes authorized requests to user space and reports available capabilities.
- **Session manager:** coordinates user-facing shutdown, restart, and logout flows.

The kernel remains authoritative for the final transition. A user-space request is not permission to bypass device or filesystem safety.

## 3. Initial power states

The first target should support:
- running;
- orderly shutdown;
- restart;
- CPU idle using a verified architecture mechanism.

Suspend-to-RAM, hibernation, and low-power platform states are later milestones. They require reliable device quiescence, memory preservation or restoration, firmware support, and resume validation.

## 4. Orderly shutdown

A shutdown request should follow a controlled sequence:
1. Authenticate and authorize the request.
2. Notify the session manager and applications.
3. Stop admission of new user work.
4. Ask services to stop in dependency order.
5. Flush filesystems and persistent logs where available.
6. Quiesce devices and stop drivers.
7. Disable or park secondary CPUs using a verified mechanism.
8. Invoke the platform shutdown operation.

Each stage needs a deadline and a documented failure policy. A failed user application must not prevent the system from reaching a safe shutdown indefinitely.

## 5. Restart

Restart follows the same quiescence and persistence sequence as shutdown, then invokes a platform reset mechanism. The reset method must be selected from validated platform capabilities, not assumed from a single firmware implementation.

## 6. CPU idle

Idle handling should begin with a minimal architecture-specific wait mechanism whose interrupt and wake behavior is understood and tested.

Deeper idle states require platform policy, latency information, and coordination with timers and interrupt routing. The scheduler must not enter a state from which required timer or device events cannot wake the CPU.

## 7. Device power coordination

The device manager should provide prepare, suspend, resume, and shutdown callbacks only where the driver contract supports them.

A device must not be powered down while active dependants still require it. Failed transitions should be reported and should leave the device state explicit rather than pretending the transition succeeded.

## 8. ACPI and platform descriptions

On x86_64, ACPI may describe supported power resources and control methods. The parser and interpreter must be introduced in stages with strict validation and a clear security boundary.

The kernel should expose normalized power capabilities rather than allowing every subsystem to parse firmware tables independently.

## 9. Timers and wake sources

Timer and interrupt infrastructure must define which events can wake an idle CPU or system. Suspend states require an explicit list of supported wake sources and a tested restoration order.

Do not advertise wake-on-device or wake-on-network until the relevant hardware, driver, and platform path has been verified.

## 10. Security and reliability

- Restrict global shutdown and restart to authorized principals.
- Validate all firmware-provided power descriptions.
- Never report a completed transition before hardware confirms or the platform call returns according to its contract.
- Bound service shutdown waits.
- Preserve filesystem consistency before power removal.
- Keep a diagnostic record of failed or incomplete transitions.
- Treat unsupported states as unavailable, not as best-effort guesses.

## 11. NOVA integration requirements

The power core, policy service, and service coordination are intended for NOVA when the freestanding compiler, runtime, synchronization, and architecture interfaces support them.

Only the minimal architecture-specific transition boundary may require assembly or another explicitly documented bootstrap mechanism. This draft does not assume unverified NOVA syntax.

## 12. Implementation stages

1. Define power capability and state interfaces.
2. Implement orderly shutdown and restart with explicit service ordering.
3. Add tested CPU idle support for the initial target.
4. Add device quiescence callbacks and failure reporting.
5. Parse the minimum required platform power description.
6. Evaluate suspend-to-RAM on a defined emulator and hardware target.
7. Add resume restoration, wake-source policy, and hibernation only after repeatable tests.

## 13. Validation plan

Test shutdown with active file writes, service dependency failures, hung applications, driver shutdown errors, multiple CPUs, timer wakeups, unsupported firmware methods, and interrupted transitions.

Suspend and resume tests must verify memory integrity, device restoration, clock behavior, filesystem consistency, and repeated-cycle stability.

## 14. Open decisions

The exact initial ACPI feature set, shutdown timeout policy, CPU idle states, reset method selection, and first suspend target remain open pending the verified boot environment and hardware test plan.
