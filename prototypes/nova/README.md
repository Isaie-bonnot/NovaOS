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

**Important limits:** these are interpreter-level prototypes. They do not access physical RAM, parse a firmware memory map, allocate physical pages, or produce native code. NOVA's current references are symbolic references to variables in interpreter scopes, not numerical addresses or hardware pointers. Layout calculations use the bootstrap's logical natural-alignment rules and are not yet a native ABI guarantee.


## const_pointer.nova

Demonstrates the bootstrap's `ref_const(variable)` operation and the `ConstPointer` parameter type. The receiving function can read the referenced value with `deref`, while `store` requires a mutable `Pointer`. A separate mutable reference is included to contrast the two behaviours.

The example intentionally does not attempt to write through a `ConstPointer`, because that operation is rejected by NOVA's semantic checks and runtime.

**Important limits:** `ConstPointer` is currently an interpreter-level, symbolic reference with read-only enforcement. It is not a machine address, does not provide physical-memory access, and does not yet establish native pointer layout, lifetime guarantees, or a freestanding ABI. The prototype has been authored against the inspected implementation but has not been executed in this workflow.
