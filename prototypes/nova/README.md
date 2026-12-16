# NOVA prototypes

These files are NOVA source examples intended to be run with the current NOVA bootstrap interpreter once that interpreter is available in the development environment.

## memory_layout.nova

Defines fixed-width integer structures for a future UEFI memory map, physical-page descriptor, and kernel memory summary. It queries their logical size, alignment, and field offsets using the currently documented `size_of`, `align_of`, and `offset_of` intrinsics.

**Important limits:** this is a layout prototype only. It does not read or write physical memory, parse a firmware memory map, allocate pages, or produce native code. The current bootstrap's layout rules are not yet a native ABI guarantee. Run it with the NOVA bootstrap and compare the reported values against the expected layout before treating them as a stable contract.
