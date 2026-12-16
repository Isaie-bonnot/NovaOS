# NovaOS initial build file.
# Requires a Linux host and a GNU-EFI development toolchain.
# Debian/Ubuntu: sudo apt install build-essential gnu-efi binutils make python3

ARCH        ?= x86_64
EFI_CC      ?= gcc
EFI_LD      ?= ld
EFI_OBJCOPY ?= objcopy

EFI_CRT      ?= /usr/lib/crt0-efi-x86_64.o
EFI_LDS      ?= /usr/lib/elf_x86_64_efi.lds
EFI_LIBDIR   ?= /usr/lib
EFI_INC      ?= /usr/include/efi
EFI_ARCH_INC ?= /usr/include/efi/x86_64
EFI_LIBS     ?= -lefi -lgnuefi

BUILD_DIR  := build/$(ARCH)
EFI_OBJECT := $(BUILD_DIR)/BOOTX64.so
EFI_IMAGE  := $(BUILD_DIR)/BOOTX64.EFI
EFI_SOURCE := boot/uefi/main.c

.PHONY: all efi-x86_64 run-uefi-x86_64 clean check check-docs test

all: efi-x86_64

efi-x86_64: $(EFI_IMAGE)

$(BUILD_DIR):
	mkdir -p $@

$(BUILD_DIR)/main.o: $(EFI_SOURCE) | $(BUILD_DIR)
	$(EFI_CC) -I$(EFI_INC) -I$(EFI_ARCH_INC) \
		-fpic -ffreestanding -fno-stack-protector -fno-stack-check \
		-fshort-wchar -mno-red-zone -maccumulate-outgoing-args \
		-DEFI_FUNCTION_WRAPPER -Wall -Wextra -Werror \
		-c $< -o $@

$(EFI_OBJECT): $(BUILD_DIR)/main.o
	$(EFI_LD) -nostdlib -znocombreloc -T $(EFI_LDS) -shared \
		-Bsymbolic $(EFI_CRT) $< -L$(EFI_LIBDIR) $(EFI_LIBS) -o $@

$(EFI_IMAGE): $(EFI_OBJECT)
	$(EFI_OBJCOPY) -j .text -j .sdata -j .data -j .dynamic \
		-j .dynsym -j .rel -j .rela -j .reloc \
		-I elf64-x86-64 -O efi-app-x86_64 $< $@

run-uefi-x86_64: efi-x86_64
	bash tools/run_uefi_qemu.sh

check: check-docs test
	python3 tools/check_structure.py

test:
	python3 -m unittest discover -s tests -v

check-docs:
	python3 tools/check_docs.py

clean:
	rm -rf build
