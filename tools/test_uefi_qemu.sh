#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EFI_IMAGE="$ROOT_DIR/build/qemu-test/x86_64/BOOTX64.EFI"
ESP_DIR="$ROOT_DIR/build/qemu-test/esp"
OVMF_CODE="${OVMF_CODE:-}"
OVMF_VARS_TEMPLATE="${OVMF_VARS:-}"
EXPECTED_QEMU_EXIT=33

fail() {
    printf 'NovaOS UEFI QEMU test: %s\n' "$1" >&2
    exit 1
}

command -v qemu-system-x86_64 >/dev/null 2>&1 || fail "qemu-system-x86_64 is missing."
command -v timeout >/dev/null 2>&1 || fail "timeout is missing."
[[ -s "$EFI_IMAGE" ]] || fail "QEMU test EFI image missing. Run: make efi-x86_64-qemu-test"

if [[ -z "$OVMF_CODE" ]]; then
    for candidate in /usr/share/OVMF/OVMF_CODE.fd /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/ovmf/OVMF_CODE.fd /usr/share/ovmf/OVMF_CODE_4M.fd; do
        if [[ -f "$candidate" ]]; then OVMF_CODE="$candidate"; break; fi
    done
fi

if [[ -z "$OVMF_VARS_TEMPLATE" ]]; then
    for candidate in /usr/share/OVMF/OVMF_VARS.fd /usr/share/OVMF/OVMF_VARS_4M.fd /usr/share/ovmf/OVMF_VARS.fd /usr/share/ovmf/OVMF_VARS_4M.fd; do
        if [[ -f "$candidate" ]]; then OVMF_VARS_TEMPLATE="$candidate"; break; fi
    done
fi

[[ -f "$OVMF_CODE" ]] || fail "OVMF_CODE.fd not found. Set OVMF_CODE=/path/to/OVMF_CODE.fd."
[[ -f "$OVMF_VARS_TEMPLATE" ]] || fail "OVMF_VARS.fd not found. Set OVMF_VARS=/path/to/OVMF_VARS.fd."

mkdir -p "$ESP_DIR/EFI/BOOT"
cp "$EFI_IMAGE" "$ESP_DIR/EFI/BOOT/BOOTX64.EFI"

VARS_COPY="$ROOT_DIR/build/qemu-test/OVMF_VARS.fd"
cp "$OVMF_VARS_TEMPLATE" "$VARS_COPY"

printf 'Launching the test-only EFI application under QEMU + OVMF...\n'
QEMU_LOG="$ROOT_DIR/build/qemu-test/qemu.log"
SERIAL_LOG="$ROOT_DIR/build/qemu-test/serial.log"
set +e
timeout 20s qemu-system-x86_64 \
    -machine q35 \
    -cpu max \
    -m 256M \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$VARS_COPY" \
    -drive if=none,id=esp,format=raw,file=fat:rw:"$ESP_DIR" \
    -device qemu-xhci,id=xhci \
    -device usb-storage,drive=esp,bootindex=1 \
    -net none \
    -display none \
    -serial "file:$SERIAL_LOG" \
    -monitor none \
    -no-reboot \
    -d int,guest_errors -D "$QEMU_LOG" \
    -device isa-debug-exit,iobase=0xf4,iosize=0x04
status=$?
set -e

if [[ "$status" -ne "$EXPECTED_QEMU_EXIT" ]]; then
    if [[ -f "$SERIAL_LOG" ]]; then tail -n 40 "$SERIAL_LOG" >&2; fi
    if [[ -f "$QEMU_LOG" ]]; then tail -n 80 "$QEMU_LOG" >&2; fi
    fail "expected QEMU debug-exit status $EXPECTED_QEMU_EXIT, received $status (timeout is 124)."
fi

printf 'PASS: UEFI firmware launched the NovaOS test application and reached its QEMU marker.\n'
