# UEFI bootstrap — x86-64

The source in this directory is the first firmware-level proof of life.

It is a small UEFI application. It is **not** a bootloader that loads the NovaOS kernel yet, and it is **not** the kernel itself.

## Build requirements

On a Debian/Ubuntu Linux host, install the compiler and GNU-EFI development files:

```sh
sudo apt update
sudo apt install build-essential gnu-efi binutils
```

Then, from the repository root:

```sh
make efi-x86_64
```

The expected output is:

```text
build/x86_64/BOOTX64.EFI
```

GNU-EFI library and linker-script paths differ between distributions. If the build reports a missing file, inspect the package paths and override `EFI_CRT`, `EFI_LDS`, `EFI_LIBDIR`, `EFI_INC`, or `EFI_ARCH_INC` in the make command.

## Firmware test

Use a UEFI-enabled virtual machine (for example, QEMU with OVMF firmware). Create a FAT-formatted EFI System Partition image and place the executable at:

```text
/EFI/BOOT/BOOTX64.EFI
```

Boot the virtual machine using that image. A successful test displays:

- NovaOS UEFI bootstrap
- Firmware entry: OK
- Kernel loading: not implemented yet

The exact QEMU/OVMF command depends on the host's firmware package and disk-image setup; it will be documented after the first tested environment is selected.

## Next step

Once this application builds and boots reliably, define the boot handoff structure and implement loading of a separate freestanding kernel image. Do not add kernel loading before the firmware test is reproducible.
