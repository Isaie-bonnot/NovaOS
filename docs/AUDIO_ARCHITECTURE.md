# NovaOS — Audio Architecture

**Status:** design draft v0.1. This document describes the intended audio subsystem. It does not claim that audio hardware discovery, playback, recording, mixing, or user-facing audio APIs are implemented.

## 1. Goals

NovaOS should provide a device-independent audio interface for system sounds and applications. The initial implementation should favor a small, reliable playback path before adding recording, mixing, advanced formats, or low-latency features.

The design targets x86-64 under UEFI/QEMU first. NOVA is the intended implementation language once its freestanding toolchain and ABI are verified.

## 2. Layered architecture

The proposed audio stack contains:

1. **Hardware discovery:** identifies supported audio controllers and devices.
2. **Audio driver:** communicates with the controller and manages hardware buffers.
3. **Device interface:** exposes capabilities and playback/capture streams.
4. **Audio service:** owns stream scheduling, mixing, and volume policy.
5. **Audio client API:** lets applications request playback or capture through authorized handles.
6. **System policy:** controls default devices, application permissions, and user settings.

Applications should not program audio controller registers directly. The audio service should depend on generic stream interfaces rather than a specific controller.

## 3. Audio formats

Every stream must declare its format explicitly:
- sample rate;
- channel count and channel layout;
- sample representation and bit depth;
- interleaving;
- buffer frame count.

The first version should support one small, well-defined PCM format. Conversion and resampling can be added later. Unsupported formats must be rejected rather than interpreted heuristically.

All frame-count, channel-count, and buffer-size calculations require overflow checks and configured upper bounds.

## 4. Playback pipeline

A basic playback path should:
1. receive a validated audio buffer from an authorized client;
2. verify format and frame count;
3. queue or copy data into service-owned buffers;
4. mix streams if mixing is supported;
5. submit bounded buffers to the selected device;
6. report completion, underrun, or device errors.

The first milestone may support one playback stream and no software mixing. This reduces synchronization and scheduling complexity while validating the driver and buffer-lifetime model.

## 5. Capture and privacy

Recording is a later milestone. Capture must be opt-in and permission-controlled.

The system should:
- require explicit application authorization;
- expose a clear recording state to the user;
- stop capture when the owning handle or process is closed;
- prevent one application from reading another application's capture buffers;
- avoid retaining audio data beyond the declared buffer lifetime.

No application should receive microphone access merely because an input device exists.

## 6. Buffer ownership and timing

Audio buffers cross trust boundaries and require explicit ownership rules.

The design must define:
- whether client buffers are copied or pinned;
- who owns each buffer at each pipeline stage;
- when a buffer may be reused;
- how completion is reported;
- what happens when a client exits with queued audio;
- how device shutdown drains or cancels pending buffers.

The audio service should use bounded queues. Queue-full behavior must be explicit and must not corrupt existing stream state.

## 7. Scheduling and synchronization

Audio processing may have timing requirements, but it must not compromise kernel responsiveness.

- Interrupt handlers should perform only bounded acknowledgement and bookkeeping.
- Mixing and format conversion should run in an appropriate worker context.
- Locks used by the audio path must have documented constraints.
- Buffer deadlines and underrun behavior must be defined.
- A stalled client must not block other clients or the system.

Real-time scheduling guarantees are not part of the initial milestone.

## 8. Device support strategy

The first target should be a simple, documented QEMU audio device only after the emulator configuration and driver support are selected. Physical hardware support should follow the same generic interface.

Controller-specific details must remain inside the driver. Device-reported capabilities and buffer constraints must be validated before use.

Hotplug, multiple simultaneous output devices, Bluetooth audio, and advanced power management are later features.

## 9. Volume and routing policy

The audio service should eventually manage:
- default output and input devices;
- per-stream volume;
- mute state;
- stream-to-device routing;
- system sound priority.

Volume changes should not mutate application-owned source buffers. The exact policy and user interface are open decisions.

## 10. Error model

The subsystem should distinguish:
- unsupported format;
- invalid buffer or stream parameters;
- permission denied;
- queue full;
- device unavailable;
- device I/O failure;
- stream stopped or closed;
- underrun or overrun;
- resource exhaustion.

Errors should be observable by clients without exposing kernel pointers or internal controller state.

## 11. Security and reliability

- Validate all format fields and buffer lengths.
- Bound stream count, queue depth, and memory use.
- Enforce per-process stream ownership.
- Require explicit permission for capture.
- Invalidate handles when streams or processes terminate.
- Treat device descriptors and completion data as untrusted.
- Ensure device failure cannot leave clients waiting forever.

## 12. Testing strategy

1. Host-side tests for format validation and size calculations.
2. Tests for buffer ownership and queue limits.
3. In-memory fake-device tests for playback completion and failure.
4. Tests for client exit with pending buffers.
5. Emulator tests for the selected virtual audio device.
6. Capture permission and isolation tests before recording is enabled.
7. Fault-injection tests for underrun, device loss, and allocation failure.

Audio tests must report when the selected virtual device is unavailable; they must not treat a skipped playback test as a pass.

## 13. Implementation order

1. Define audio format and stream state types.
2. Implement host-testable format and buffer validation.
3. Define a generic audio device interface.
4. Add a fake in-memory device for service tests.
5. Select and implement one QEMU playback driver.
6. Add a minimal single-stream playback service.
7. Add a basic user-space client API.
8. Add mixing, conversion, and routing only after playback is stable.
9. Design capture permissions and privacy indicators before implementing recording.

## 14. NOVA implementation requirements

Before audio code is implemented in NOVA, the toolchain must support:
- freestanding compilation and a documented ABI;
- fixed-width numeric types and predictable structure layout;
- explicit buffer ownership and lifetime;
- synchronization primitives with documented semantics;
- safe device-resource access;
- host-testable format and queue logic.

No NOVA syntax or compiler feature is assumed. This document is a design specification only.

## 15. Open decisions

- Initial QEMU audio device and controller.
- Initial PCM sample format and supported rates.
- Whether the first audio service supports one stream or mixing.
- Buffer-copy versus pinning policy.
- Audio service placement: kernel subsystem or privileged user-space service.
- Volume and routing policy.
- Capture permission and visible recording indicator.
- Stream scheduling and latency targets.

## 16. Completion criteria

The audio subsystem is implemented only when:
- format and buffer validation pass automated tests;
- a selected virtual device is detected and initialized;
- a client can play a known test signal through the documented API;
- device errors and underruns are reported;
- stream ownership is enforced;
- recording remains unavailable until its permission and user-indicator design is implemented.
