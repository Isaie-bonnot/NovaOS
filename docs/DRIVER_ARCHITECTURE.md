# NovaOS — Device Driver Architecture

**Status:** design draft v0.1. This document defines the intended driver model. It does not claim that hardware drivers beyond the existing minimal UEFI bootstrap are implemented.

## 1. Goals

NovaOS needs a consistent way for the kernel to discover, configure, operate, and remove hardware devices.

The driver architecture must:
- isolate hardware-specific code from generic kernel services;
- define clear ownership of device resources;
- support synchronous operations initially and asynchronous I/O later;
- make device failures visible to callers;
- prevent untrusted device data from bypassing kernel validation;
- keep NOVA as the intended implementation language.

The first target is x86-64 under UEFI and QEMU. Other architectures, including AArch64, should use the same generic interfaces where possible.

## 2. Driver model and layers

The proposed model has these layers:

1. **Bus/platform discovery:** identifies devices and the resources they expose.
2. **Device manager:** tracks discovered devices and their lifecycle.
3. **Driver matching:** selects a driver using device identity and supported features.
4. **Bus/controller driver:** communicates with the relevant bus or controller.
5. **Device-class interface:** exposes generic operations such as block I/O or keyboard input.
6. **Kernel subsystem:** consumes the class interface without depending on controller details.

A filesystem should depend on the block-device interface, not on a specific storage controller. The input subsystem should depend on input-device events, not on a specific keyboard transport.

## 3. Device identity and resources

A device record should contain:
- stable kernel-assigned device identifier;
- bus type and bus-specific address;
- vendor/device identifiers when available;
- class and supported capabilities;
- current lifecycle state;
- resource descriptors;
- bound driver identifier.

Resource descriptors may represent:
- memory-mapped I/O ranges;
- I/O port ranges on architectures that support them;
- interrupt resources;
- DMA constraints and addressability;
- bus addresses or controller queues.

All resource ranges must be validated for overflow, alignment, overlap, and permitted address space before use. Drivers must receive only the resources assigned to their device.

## 4. Device lifecycle

The device manager should model a predictable lifecycle:

- **Discovered:** device information has been enumerated.
- **Validated:** identity and resources have passed validation.
- **Matched:** a compatible driver has been selected.
- **Starting:** the driver is initializing the device.
- **Ready:** class operations may be used.
- **Stopping:** new operations are rejected while outstanding work is resolved.
- **Failed:** initialization or operation failed.
- **Removed:** device resources are no longer available.

Transitions must be explicit. A failed initialization must release resources already acquired. A removed device must not leave callable handles or pending operations that reference freed state.

## 5. Driver interface

A driver should expose a small lifecycle interface:
- match against a validated device description;
- initialize using assigned resources;
- report supported operations and capabilities;
- handle requests through a class-specific interface;
- quiesce and shut down safely;
- report diagnostic state.

The generic driver manager must not call arbitrary driver entry points before successful matching and validation.

Driver interfaces should distinguish unsupported operations from temporary failures and permanent device errors.

## 6. Interrupts, DMA, and concurrency

Drivers must follow the kernel interrupt design:
- interrupt handlers perform only bounded, time-critical work;
- lengthy processing is deferred to a safe kernel context;
- shared state is protected by documented synchronization;
- interrupt acknowledgement and device-specific ordering are explicit.

DMA must not be introduced until NovaOS has defined:
- physical versus virtual address rules;
- DMA-capable memory allocation;
- buffer pinning and lifetime;
- cache-coherency requirements;
- device ownership and completion handling;
- IOMMU policy where available.

A driver must never assume that a normal virtual pointer is automatically a valid DMA address.

The first driver milestones should use simple polling or synchronous operations where safe, before adding interrupt-driven queues and DMA.

## 7. Device classes

Device-class interfaces hide controller details from higher layers. Initial candidates:

### Console and display
A basic text or framebuffer console is useful for early diagnostics. The interface should describe dimensions, pixel format, stride, and buffer bounds. A framebuffer supplied by firmware is a resource, not proof that a complete graphics driver exists.

### Input
Keyboard and pointer drivers should publish normalized input events. The input subsystem should handle key state, modifiers, event ordering, and device removal.

### Block storage
Storage drivers should expose the bounded block-device contract defined in the filesystem design document. Filesystem code must not issue controller commands directly.

### Network
Network devices should eventually expose packet-oriented operations through a network subsystem. Network support is not required for the first bootable milestone.

### USB
USB requires host-controller support, enumeration, transfer management, and device-class drivers. It should be treated as a later subsystem rather than assumed to work automatically.

## 8. Discovery strategy

The initial x86-64 platform path should begin with firmware-provided information and a carefully scoped PCI enumeration design.

PCI discovery must validate configuration-space access and device resource information. Bus enumeration must not probe arbitrary addresses outside the defined mechanism.

ACPI may later provide platform topology, interrupt routing, and power-management information. UEFI boot services are not a substitute for persistent runtime device management; any required firmware information must be captured before the boot services lifecycle ends.

For the first QEMU milestones, use a deliberately small, documented virtual hardware profile. Add devices only when their corresponding driver and tests exist.

## 9. Reliability and security

- Treat device-provided data as untrusted.
- Bound every queue, descriptor, packet, and transfer length.
- Validate all addresses and lengths before mapping or copying.
- Define timeouts for operations that can wait on hardware.
- Ensure failure paths release resources.
- Prevent use-after-removal through explicit device lifetimes.
- Keep diagnostic output useful but avoid exposing kernel addresses to user applications.

Driver isolation in a separate process is a possible future direction, but it requires a stable IPC and memory-protection model. The first implementation may use in-kernel drivers with strict interfaces.

## 10. Testing strategy

Build tests in increasing scope:

1. Host-side tests for resource-range validation and lifecycle transitions.
2. Mock-device tests for driver matching, initialization failure, and shutdown.
3. Memory-backed fake devices for class-interface behavior.
4. QEMU tests for the chosen virtual console and input devices.
5. QEMU block-device tests integrated with the storage stack.
6. Fault-injection tests for timeouts, malformed descriptors, and partial initialization.

Hardware-dependent tests must report when a device is unavailable; they must not silently pass as though the device worked.

## 11. Suggested implementation order

1. Define device identifiers, resource descriptors, and lifecycle states.
2. Implement host-testable validation helpers in the eventual NOVA toolchain.
3. Define the device manager and driver registration contract.
4. Add a firmware framebuffer console for early diagnostics, if boot handoff provides validated metadata.
5. Add a minimal QEMU input device path.
6. Add the selected virtual block device driver.
7. Add interrupt routing and deferred work.
8. Add DMA only after memory and ownership contracts are complete.
9. Add PCI and ACPI support incrementally.
10. Consider USB and networking after core lifecycle and diagnostics are reliable.

## 12. NOVA implementation requirements

Before implementing drivers in NOVA, the compiler/runtime must support:
- freestanding builds and a documented ABI;
- fixed-width integers and checked arithmetic;
- explicit memory-mapped I/O and architecture intrinsics;
- predictable structure layout and alignment;
- controlled interrupt entry/exit conventions;
- synchronization primitives with defined semantics;
- explicit pointer and buffer lifetime rules;
- testable modules that can run outside the kernel where practical.

Until these capabilities are verified, this document remains a design specification. Do not invent NOVA syntax or publish non-compilable placeholder drivers as working code.

## 13. Open decisions

- Exact QEMU machine and virtual device profile.
- Initial console transport and framebuffer handoff format.
- Initial input device model.
- Initial block controller and transport.
- PCI configuration access mechanism.
- ACPI support boundary.
- In-kernel driver policy versus future isolated drivers.
- Device naming and stable identifier policy.
- Driver ABI and module-loading policy.

Record decisions only when supported by implementation or a deliberate project decision.

## 14. Completion criteria

The driver architecture is implemented only when:
- device resources are validated before assignment;
- device lifecycle transitions are tested;
- failed initialization releases acquired resources;
- at least one QEMU device is discovered and operated through a class interface;
- removal or failure prevents further unsafe access;
- diagnostics distinguish missing devices from successful initialization.
