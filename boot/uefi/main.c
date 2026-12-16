#include <efi.h>
#include <efilib.h>

/*
 * NovaOS UEFI proof of life.
 *
 * This program is a UEFI application only. It does not load a kernel yet.
 * Keep this first step deliberately small: confirm that the firmware can
 * launch a NovaOS-owned EFI executable and provide console output.
 */

EFI_STATUS EFIAPI efi_main(EFI_HANDLE image_handle,
                           EFI_SYSTEM_TABLE *system_table)
{
    InitializeLib(image_handle, system_table);

    Print(L"NovaOS UEFI bootstrap\r\n");
    Print(L"Firmware entry: OK\r\n");
    Print(L"Kernel loading: not implemented yet\r\n");

#ifdef NOVAOS_QEMU_TEST
    /*
     * Test-only signal consumed by QEMU's isa-debug-exit device.
     * It runs after library initialization and console output so the smoke
     * test covers the same startup path as the normal EFI application.
     */
    __asm__ volatile ("outl %0, %1" : : "a"(0x10), "Nd"(0xF4));
#endif

    return EFI_SUCCESS;
}
