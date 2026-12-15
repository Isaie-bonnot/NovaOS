# Driver Interface Contract

**Status:** design draft only — no stable driver ABI or driver framework is implemented.  
**Scope:** the contract between the NovaOS device model, kernel core, and hardware drivers.

## 1. Goals

Drivers must be isolated behind explicit interfaces so that:
- The kernel can discover and manage devices consistently.
- Shared device classes do not depend on a specific bus.
- Resource ownership and release are deterministic.
- Failures can be reported without destabilizing unrelated devices.
- Drivers receive only the hardware resources and capabilities assigned to them.

The initial system should prefer a small set of built-in drivers. Loadable third-party kernel drivers are out of scope until signing, isolation, and compatibility are designed.

## 2. Driver lifecycle

A driver follows a documented lifecycle:

1. **Registered:** driver metadata and supported device identifiers are validated.
2. **Matched:** the device model selects a compatible driver.
3. **Probing:** the driver checks the device and requests declared resources.
4. **Initialized:** the driver configures the device and publishes supported functions.
5. **Active:** normal requests and events are processed.
6. **Quiescing:** new work is rejected while outstanding operations finish.
7. **Stopped:** interrupts and asynchronous work are disabled.
8. **Released:** resources are returned to the device model.

Every transition must define which operations are allowed. A failed probe must release all resources already acquired.

## 3. Device identity and matching

A device description should include, where available:
- Bus type and topology path.
- Vendor and device identifiers.
- Class and subclass.
- Revision.
- Firmware-provided identifiers.
- Assigned resources and interrupt information.

Matching rules must be deterministic. Broad wildcard matches should not override a more specific compatible driver without an explicit priority policy.

Device-provided strings and firmware tables are untrusted input and must be validated.

## 4. Resource model

The device model owns resource discovery and assignment. Drivers receive scoped access to:
- Memory-mapped I/O regions.
- Port I/O where supported by the architecture.
- Interrupt vectors or event channels.
- DMA-capable buffers through a defined mapping interface.
- Bus-specific configuration operations.

Drivers must not claim arbitrary physical ranges or reconfigure unrelated devices.

All resource requests require range, alignment, and conflict validation. Release must revoke access and wait for outstanding operations where required.

## 5. Request and event model

Device-class interfaces should define asynchronous completion where hardware operations may take time.

Each request should specify:
- Operation and version.
- Input and output buffer ownership.
- Maximum transfer size.
- Timeout and cancellation behavior.
- Completion status.
- Whether the operation is safe in interrupt context.

Interrupt handlers perform only bounded acknowledgement and event recording. Complex work is deferred to a worker context.

## 6. Device classes

The first class interfaces should focus on essential hardware:
- Console and framebuffer output.
- Timer and clock source.
- Storage block device.
- Keyboard and pointer input.
- Network interface.
- Audio output as a later capability.

A device-class contract describes behavior and data formats; bus drivers implement discovery and transport.

## 7. DMA and memory safety

DMA buffers require explicit ownership transitions between CPU and device. The interface must define:
- Buffer allocation constraints.
- Physical or I/O virtual address mapping.
- Cache-coherency requirements.
- Transfer direction.
- Completion and cancellation.
- Safe teardown and unmapping.

A driver must never use a buffer after ownership has returned to the kernel or caller. The implementation must account for architectures with and without hardware IOMMU support.

## 8. Failure handling

Drivers report device removal, timeout, reset, and I/O errors through the device model. A failed device should be marked unavailable without corrupting unrelated devices.

The framework must define whether a driver can be restarted and how outstanding requests are completed. A driver must not silently report success after a partial transfer or failed reset.

## 9. Security boundary

For the initial design, in-kernel drivers are trusted components and therefore part of the kernel's trusted computing base. This makes code review and testing essential.

Future user-space drivers may reduce kernel exposure, but require a deliberate IPC, DMA isolation, and interrupt-delivery design. They must not be claimed as supported until those mechanisms exist.

Driver metadata, firmware responses, and device buffers are untrusted. All lengths, identifiers, and state transitions must be validated.

## 10. NOVA implementation requirements

NOVA is the intended primary language for kernel and driver code. Before implementation, the compiler and runtime must support the required target, data layout, low-level memory access, synchronization, and architecture boundary.

This document does not invent NOVA syntax. The driver API must be expressed only after those capabilities are verified.

## 11. Testing strategy

- Device matching tests with exact, ambiguous, and unsupported identifiers.
- Probe failure tests verifying complete resource release.
- Resource conflict and invalid-range tests.
- Request timeout, cancellation, and partial-transfer tests.
- Interrupt-context assertions.
- DMA ownership and teardown tests.
- Simulated device removal and reset tests.
- Hardware-in-loop tests for each supported device profile.

## 12. Staged implementation

1. Define device identity and resource descriptors.
2. Define driver registration and probe lifecycle.
3. Implement a mock device model for host-side tests.
4. Add one simple built-in device driver.
5. Add block storage and input device classes.
6. Add network and audio drivers after core lifecycle and DMA rules are tested.
7. Reassess user-space driver isolation before opening third-party driver support.

## 13. Open decisions

- Which device buses are mandatory for the first supported machine?
- Which resource descriptors can the UEFI handoff provide reliably?
- How will DMA be handled before an IOMMU is initialized?
- Should driver restart be supported in the first kernel release?
- Which devices are essential for the first interactive boot?

The driver contract remains provisional until validated by a real kernel and hardware test suite.
