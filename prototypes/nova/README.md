# NOVA prototypes

These files use only features documented by the current NOVA bootstrap. Run them with the NOVA interpreter from the NOVA repository when available.

## memory_layout.nova

Defines fixed-width integer structures for future UEFI memory-map and physical-page metadata. It queries logical size, alignment, and field offsets.

## memory_bookkeeping.nova

Demonstrates the new `ref`, `deref`, and `store` operations by updating free/reserved byte counters through symbolic references.

**Important limits:** these are interpreter-level prototypes. They do not access physical RAM, parse a firmware memory map, allocate physical pages, or produce native code. NOVA's current references are symbolic references to variables in interpreter scopes, not numerical addresses or hardware pointers. Layout calculations are not yet a native ABI guarantee.
