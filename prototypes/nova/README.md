# NOVA prototypes

These files use only features documented by the current NOVA bootstrap. Run them with the NOVA interpreter from the NOVA repository when available.

## memory_layout.nova

Defines fixed-width integer structures for future UEFI memory-map and physical-page metadata. It queries:
- whole-structure size and alignment with `size_of` and `align_of`;
- each field's size and alignment with `field_size_of` and `field_align_of`;
- each field's byte offset with `offset_of`.

This is useful for checking the intended layout of data structures before a native ABI exists.

## memory_bookkeeping.nova

Demonstrates `ref`, `deref`, and `store` by updating free/reserved byte counters through symbolic references.

## const_pointer.nova

Demonstrates `ref_const(variable)` and the `ConstPointer` parameter type. The receiving function can read the referenced value with `deref`, while `store` requires a mutable `Pointer`.

## typed_pointers.nova

Demonstrates the current typed-reference API:
- `ref_as(variable, <@u64>)` creates a mutable reference with type `Pointer_u64`;
- `ref_const_as(variable, <@NovaBootMemoryInfo>)` creates a read-only reference with type `ConstPointer_NovaBootMemoryInfo`;
- `deref` preserves the pointee type;
- function parameters can require an exact pointee type;
- `store` checks the value against the pointee type, including fixed-width integer bounds and structured NOVA types.

The bootstrap's spelling is `Pointer_u32` / `ConstPointer_u32` (and corresponding names for other fixed-width integers or declared NOVA structures), not angle-bracket generic syntax such as `Pointer<u32>`.

**Important limits:** all these references are symbolic interpreter values pointing to NOVA variables. They are not numeric addresses, do not access physical RAM or devices, and do not provide native pointer layout, pointer arithmetic, or a freestanding ABI. The layout prototypes also use the bootstrap's logical alignment model, not a platform ABI guarantee. The typed-pointer prototype has been authored against the inspected parser/semantic/runtime implementation, but has not been executed in this workflow.
## uefi_memory_flags.nova

Demonstrates the newer field-reference and fixed-width bit-operation features against nested boot-memory metadata:
- field_ref(pointer, <@field>) creates a typed reference to a structure field;
- field references can be chained through nested structures;
- deref reads the selected field and store updates it without replacing the whole parent structure;
- a ConstPointer_... produces read-only field references, so writes are rejected;
- bit_test, bit_set, bit_clear, and bit_toggle inspect or change individual bits;
- extract_bits and insert_bits read or replace a bounded bit range;
- bit indices, field widths, and inserted values are checked against the fixed-width integer's capacity.

The bit values in this example are illustrative only; they are not asserted to match actual UEFI memory-attribute definitions. This remains an interpreter prototype using symbolic references, not firmware access, physical memory access, or a native kernel implementation. It has been authored against the inspected NOVA implementation and tests, but has not been executed in this workflow.

## network_byte_order.nova

Demonstrates explicit byte-order conversion for fixed-width network metadata:
- accesses individual fields through typed `field_ref` references;
- applies `byte_swap` to `u16` and `u32` fields while preserving their types;
- includes a typed signed `i16` example;
- illustrates that byte swapping is an explicit conversion, not automatic host-endian detection.

This is an interpreter-level example only. It does not serialize a byte array, transmit a packet, access a NIC, or define the native network ABI. The NOVA compiler's byte-swap implementation and tests were inspected, but this NovaOS prototype has not been executed in this workflow.

## network_header_decode.nova

Demonstrates a read-only, typed field-decoding function for network metadata:
- accepts a `ConstPointer_NetworkHeaderWire`;
- obtains typed field references with `field_ref`;
- reads each fixed-width field without modifying the input;
- applies `byte_swap` and returns a separate host-order structure.

The fixture uses already-populated integer fields. It is **not** a raw byte-buffer parser: NOVA's current bootstrap has not yet demonstrated byte-buffer cursor reads, bounds-checked binary decoding, packet reception, or a native network ABI. This prototype has been authored against the inspected language features, but has not been executed in this workflow.
