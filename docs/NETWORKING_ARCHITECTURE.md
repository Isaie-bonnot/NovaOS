# NovaOS — Networking Architecture

**Status:** design draft v0.1. This document describes the intended networking stack. It does not claim that a network driver, protocol stack, socket API, or network service is implemented.

## 1. Goals

NovaOS should eventually support local networking and Internet protocols through a layered, device-independent stack.

The first milestone should be a safe loopback path and host-testable packet parsing. Physical or virtual network-device support should be added only after the driver model and memory ownership rules are ready.

The initial platform target is x86-64 under UEFI/QEMU. NOVA is the intended implementation language after its freestanding toolchain and ABI are verified.

## 2. Layered architecture

The proposed stack is:

1. **Network device driver:** sends and receives link-layer frames through a specific controller.
2. **Network device interface:** exposes bounded packet buffers and device capabilities.
3. **Link layer:** handles Ethernet framing and link-level addressing.
4. **Network layer:** handles IPv4 initially, with IPv6 planned.
5. **Transport layer:** provides UDP first and TCP later.
6. **Socket interface:** exposes process-scoped communication endpoints.
7. **Network services:** provide configuration, name resolution, and policy.

Each layer should have a narrow contract. Protocol code must not access controller registers, and applications must not submit arbitrary DMA descriptors.

## 3. Packet and buffer model

Every received or transmitted packet must have:
- an explicit buffer length and capacity;
- a defined ownership state;
- a bounded lifetime;
- a validated interface identifier;
- metadata needed by the relevant protocol layer.

All parsers must validate minimum header length, declared packet length, offsets, checksums where applicable, and fragmentation rules before accessing payload data.

Packets are untrusted input. Never trust a length or offset supplied by a packet without checking it against the actual received buffer.

The initial design should prefer copying into kernel-owned packet buffers over complex zero-copy sharing. Zero-copy paths can be considered after ownership, pinning, and isolation rules are established.

## 4. Link layer

The first wired-network target may use Ethernet over a documented QEMU virtual NIC.

The link layer should:
- validate frame size;
- recognize supported EtherTypes;
- reject unsupported or malformed frames;
- expose a normalized packet to the network layer;
- enforce configured frame-size limits.

ARP support may be added for IPv4 local-network communication. Neighbor discovery for IPv6 belongs to the IPv6 milestone.

## 5. Network layer

IPv4 is a reasonable first network-layer target because it has a smaller initial integration surface. The implementation must define address representation, subnet handling, routing, fragmentation policy, and checksum validation.

IPv6 should be added as a separate milestone with its own address configuration, neighbor discovery, and required control messages. It should not be claimed as supported until those pieces are tested.

The stack must reject malformed header lengths, invalid total lengths, impossible fragment ranges, and unsupported options according to the selected protocol policy.

## 6. Transport layer

UDP should precede TCP. It offers a simpler datagram interface for early tests and basic services.

UDP processing must validate header and payload lengths and handle checksum policy correctly for the supported IP version.

TCP requires a separate state-machine design covering connection lifecycle, sequence numbers, acknowledgements, retransmission, flow control, congestion behavior, and timeout handling. It should not be added as a partial parser and described as functional TCP.

## 7. Sockets and process isolation

Applications should use process-scoped socket handles rather than direct access to kernel packet queues.

A socket object should define:
- protocol and address family;
- local and remote endpoint where applicable;
- receive and send queue limits;
- lifecycle state;
- owning process and granted rights.

The API should eventually support create, bind, listen, accept, connect, send, receive, and close as applicable to each protocol. Unsupported operations must return explicit errors.

The first API may expose only loopback datagrams. Network access permissions and resource limits should be enforced by a central policy.

## 8. Configuration and services

The networking service will eventually manage:
- interface state;
- static configuration;
- DHCP for IPv4;
- DNS resolution;
- routing information;
- per-process network permissions.

A minimal initial environment can use fixed test configuration inside QEMU. Dynamic configuration should follow after packet handling is reliable.

DNS must validate response IDs, lengths, record counts, and compression pointers. Resolver behavior and caching policy remain open decisions.

## 9. Concurrency and scheduling

Network receive paths must remain bounded. Interrupt handlers should acknowledge hardware and schedule deferred processing rather than parse complex protocol stacks.

- Use bounded receive and transmit queues.
- Define behavior when queues are full.
- Prevent one process from starving other network clients.
- Document synchronization between driver, protocol, and socket layers.
- Ensure device removal or reset invalidates outstanding operations safely.

## 10. Security and reliability

- Treat all packets and device descriptors as untrusted.
- Validate every header, length, offset, and checksum requirement.
- Bound packet sizes, fragment state, connection count, and queue depth.
- Enforce per-process socket ownership.
- Avoid exposing internal kernel pointers in packet or socket APIs.
- Apply explicit network policy before enabling access for applications.
- Define timeouts and cleanup for incomplete or abandoned protocol state.

Firewalling, sandbox policy, and privilege separation should be designed before broad network access is exposed.

## 11. Testing strategy

1. Host-side tests for address parsing, checksums, and packet bounds.
2. Tests using malformed, truncated, oversized, and overlapping packet data.
3. Loopback tests for basic send/receive semantics.
4. In-memory fake-device tests for queue behavior.
5. QEMU virtual-NIC tests for frame transmission and reception.
6. IPv4/ARP/UDP interoperability tests against a controlled test peer.
7. TCP conformance tests only after the complete state machine is implemented.
8. Tests for socket permissions, resource exhaustion, and device failure.

Network tests should use isolated emulator networking by default. They must not silently connect to external networks.

## 12. Implementation order

1. Define packet buffers, interface identifiers, and error types.
2. Implement host-testable parsing and checksum helpers.
3. Implement a loopback network interface.
4. Add Ethernet frame parsing and a fake link device.
5. Select a QEMU virtual NIC and implement its driver.
6. Add ARP and IPv4.
7. Add UDP and a minimal socket API.
8. Add controlled network configuration and DNS.
9. Design and implement TCP as its own milestone.
10. Add IPv6 and broader network policy later.

## 13. NOVA implementation requirements

Before implementing the network stack in NOVA, the toolchain must support:
- freestanding compilation and a documented ABI;
- fixed-width integer types and checked arithmetic;
- predictable structure layout;
- explicit packet-buffer ownership and lifetime;
- synchronization and deferred-work primitives;
- safe device-resource and DMA interfaces;
- host-testable protocol modules.

No NOVA syntax or compiler feature is assumed. This document is a design specification, not an implementation.

## 14. Open decisions

- Initial QEMU virtual NIC model.
- Packet-buffer allocation and ownership strategy.
- IPv4 fragmentation policy.
- Checksum offload policy.
- Socket API shape and ABI versioning.
- Network configuration service placement.
- DNS resolver behavior and cache policy.
- Per-process network permission model.
- Firewall and sandbox boundaries.
- TCP implementation scope and conformance target.

## 15. Completion criteria

The networking stack is implemented only when:
- malformed packets are rejected safely;
- loopback send/receive tests pass;
- a QEMU virtual NIC can send and receive frames;
- IPv4 and UDP interoperate with a controlled peer;
- socket handles enforce ownership and permissions;
- device and queue failures are surfaced without hanging callers.
