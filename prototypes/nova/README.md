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
