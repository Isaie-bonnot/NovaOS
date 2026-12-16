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
