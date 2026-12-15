# NovaOS — Processes and Threads Design

**Status:** design draft v0.1. This document defines the intended process and thread model. It does not claim that scheduling, process isolation, or context switching is implemented.

## 1. Purpose

NovaOS needs a model for running independent programs while sharing CPU time safely. This design separates a **process** (resource and protection container) from a **thread** (schedulable execution context).

The first implementation target is x86-64. Shared interfaces must remain architecture-neutral so that AArch64 can be supported later. The intended implementation language is NOVA once its freestanding compiler, ABI, and runtime requirements are verified.

## 2. Core concepts

### 2.1 Process

A process represents an isolated execution environment. It owns or references:
- a virtual address space;
- one or more threads;
- handles or capabilities to kernel and system resources;
- process identity and lifecycle state;
- accounting and diagnostic information.

A process is not itself scheduled directly. Its runnable threads are scheduled.

### 2.2 Thread

A thread represents an independently schedulable execution context. It has:
- a unique thread identifier;
- a reference to its owning process;
- a saved CPU context;
- a kernel stack;
- a scheduling state and priority class;
- accounting information;
- cancellation and exit state.

The exact saved register frame is architecture-specific and must match a verified context-switch ABI.

## 3. Lifecycle states

### Process states

- **Created:** process object exists but is not yet runnable.
- **Ready:** at least one thread can run.
- **Running:** at least one thread is currently executing.
- **Terminating:** shutdown has begun; new work is rejected.
- **Exited:** all threads have stopped and owned resources have been released or transferred.

### Thread states

- **New:** initialized but not eligible to run.
- **Ready:** eligible for CPU time.
- **Running:** currently executing on a CPU.
- **Blocked:** waiting for a defined event or resource.
- **Dying:** exit has been requested and cleanup is pending.
- **Dead:** execution has ended and final cleanup is complete.

State transitions must be explicit and validated. A dead thread must never be returned to a run queue.

## 4. Scheduler responsibilities

The scheduler chooses the next runnable thread and coordinates transitions between execution contexts.

Initial goals:
- support one CPU first;
- use a simple preemptive or cooperative policy only after timer and context-switch support are available;
- keep scheduling policy separate from architecture-specific context switching;
- never schedule blocked, dying, or dead threads;
- provide an idle thread when no normal thread is runnable;
- define how interrupts and deferred work interact with scheduling.

A simple round-robin policy is a suitable first candidate for a single-CPU prototype. Time slices, priorities, and fairness rules remain implementation decisions until timer precision and context-switch costs are measured.

Multiprocessor scheduling, CPU affinity, load balancing, and real-time guarantees are explicitly out of initial scope.

## 5. Context switching boundary

The architecture layer owns low-level context save/restore. The common scheduler requests a switch through a narrow interface.

Before implementation, document and test:
- registers preserved by the switch;
- stack alignment and stack ownership;
- how a new thread begins execution;
- how a thread returns or exits;
- interrupt/preemption state at switch boundaries;
- address-space switching requirements;
- required translation-cache handling.

The scheduler must not assume a calling convention that the NOVA compiler has not documented and verified.

## 6. Synchronization and concurrency

The first milestone is single-CPU. Data structures must still be designed so that later concurrency can be added without rewriting public interfaces.

Rules:
- define which scheduler operations may run with interrupts disabled;
- do not block while holding a spin-style lock;
- do not perform blocking operations in interrupt context;
- keep lock ownership and lifetime explicit;
- avoid calling arbitrary callbacks while holding scheduler-internal locks;
- document lock ordering before multiple locks are introduced.

SMP support requires a separate design for per-CPU state, inter-processor interrupts, atomic operations, and concurrent run queues.

## 7. Process isolation and resource ownership

Each process must have a distinct user address space when user mode is introduced. Kernel mappings must remain protected from user access.

Resource access should use explicit handles or capabilities rather than exposing kernel pointers to user programs. Closing a process must revoke or release its owned resources according to documented rules.

A process must not be destroyed while any thread, kernel operation, or resource reference can still access it. Reference counting or another lifetime mechanism must be selected and tested before process teardown is implemented.

## 8. Creation and termination

Process/thread creation should be staged:
1. validate creation parameters;
2. allocate and initialize kernel-owned metadata;
3. create or attach the address space as appropriate;
4. create an initial thread with a verified entry context;
5. publish the object only after initialization succeeds;
6. add the thread to the ready queue.

On failure, partially created resources must be released safely.

Termination should:
1. prevent new threads and new resource acquisitions;
2. request existing threads to stop at defined safe points;
3. detach threads from scheduling structures;
4. release address-space mappings and process resources when no longer referenced;
5. retain a minimal exit record if parent/manager notification is later required.

Forced termination and user-visible process signals are future features, not part of the initial scheduler.

## 9. IPC and waiting

Processes will need a controlled way to communicate. The initial kernel should expose only small, well-defined primitives. Higher-level message queues and service protocols can live in user space.

A thread waiting for an event must transition atomically from running/ready to blocked relative to the event's wake-up path. Lost wake-ups must be prevented by a documented synchronization contract.

The exact IPC mechanism and wait-queue design remain open.

## 10. Suggested implementation order

1. Define architecture-neutral process and thread state records.
2. Build host-side tests for lifecycle transitions and invalid transitions.
3. Define scheduler/run-queue interfaces and test policy decisions independently.
4. Implement a single-CPU idle thread and context-switch boundary.
5. Add timer-driven preemption only after interrupt handling is verified.
6. Add kernel threads before user processes.
7. Add address-space switching and user-mode entry after virtual memory is implemented.
8. Add process resource handles and IPC primitives.
9. Add teardown, stress tests, and failure-injection tests.
10. Consider SMP only after the single-CPU model is stable.

## 11. NOVA implementation requirements

Before scheduler or process code is implemented in NOVA, the toolchain must provide:
- a freestanding target and verified calling convention;
- predictable structure layout and fixed-width integer types;
- explicit control over stack setup and runtime initialization;
- documented atomic operations and memory-ordering behavior before concurrency is added;
- architecture interoperability for the minimal context-switch boundary;
- testable code that can run in host-side harnesses where possible.

Until these capabilities are verified, keep work at the design and host-test level. Do not add pretend NOVA source or make C the permanent implementation language.

## 12. Open decisions

- Thread identifier allocation and reuse policy.
- Process identifier scope and lifetime.
- Initial scheduler policy and time-slice duration.
- Kernel stack size and guard strategy.
- Context-switch ABI and register-save set.
- Process resource/handle model.
- Thread cancellation and safe-point semantics.
- Wait-queue and IPC primitives.
- Parent/child process relationship and exit notification.
- SMP and per-CPU scheduling model.

Record decisions in `docs/DECISIONS.md` only when supported by implementation evidence.

## 13. Completion criteria

This design becomes an implementation only when:
- lifecycle transitions have executable tests;
- invalid scheduler states are rejected;
- a kernel thread can be created, scheduled, blocked, resumed, and exited;
- timer-driven preemption is repeatable in an emulator;
- address-space isolation is demonstrated before user processes are declared supported;
- teardown and resource lifetime tests show no use-after-free or double-release behavior.
