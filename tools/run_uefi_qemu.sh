#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
EFI_IMAGE="$ROOT_DIR/build/x86_64/BOOTX64.EFI"
ESP_DIR="$ROOT_DIR/build/esp"
OVMF_CODE="${OVMF_CODE:-}"
OVMF_VARS_TEMPLATE="${OVMF_VARS:-}"

fail() {
    printf 'NovaOS UEFI test: %s\n' "$1" >&2
    exit 1
}

command -v qemu-system-x86_64 >/dev/null 2>&1 || fail "qemu-system-x86_64 is missing."
[[ -f "$EFI_IMAGE" ]] || fail "EFI image missing. Run: make efi-x86_64"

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

VARS_COPY="$ROOT_DIR/build/OVMF_VARS.fd"
cp "$OVMF_VARS_TEMPLATE" "$VARS_COPY"

printf 'Starting NovaOS UEFI application in QEMU. Close the VM window to stop it.\n'
exec qemu-system-x86_64 \
    -machine q35 \
    -cpu max \
    -m 256M \
    -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
    -drive if=pflash,format=raw,file="$VARS_COPY" \
    -drive format=raw,file=fat:rw:"$ESP_DIR" \
    -net none \
    -serial stdio
