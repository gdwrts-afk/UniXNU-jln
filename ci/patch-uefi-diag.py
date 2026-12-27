#!/usr/bin/env python3
"""CI: patch the UEFI checkout's ShengBootMemoryDxe.

1. Publish the boot FDT as the gFdtTableGuid configuration table so the UniXNU app can
   read /chosen (it looks up the firmware FDT via that table).
2. Write the initrd block device install status, Start and End to a UEFI variable
   "UnixnuRamDisk" so the app can show it on the UniXNU menu.

Run from the repository root (the checkout that has uefi/ and UniXNU/).
"""
from pathlib import Path

src = Path('uefi/Platforms/Xiaomi/shengPkg/Drivers/ShengBootMemoryDxe/ShengBootMemoryDxe.c')
inf = src.with_suffix('.inf')
s = src.read_text()

if 'InstallConfigurationTable (&gFdtTableGuid' not in s:
    s = s.replace('#include <Library/HobLib.h>', '#include <Library/HobLib.h>\n#include <Guid/Fdt.h>', 1)
    s = s.replace('#include <Library/UefiBootServicesTableLib.h>',
                  '#include <Library/UefiBootServicesTableLib.h>\n#include <Library/UefiRuntimeServicesTableLib.h>', 1)
    s = s.replace('  AddMemory ((VOID *)(UINTN)Dtb);',
                  '  gBS->InstallConfigurationTable (&gFdtTableGuid, (VOID *)(UINTN)Dtb);\n  AddMemory ((VOID *)(UINTN)Dtb);', 1)
    src.write_text(s)

old = """  Handle = NULL;
  Status = gBS->InstallMultipleProtocolInterfaces (
                  &Handle,
                  &gEfiDevicePathProtocolGuid,
                  &mDevicePath,
                  &gEfiBlockIoProtocolGuid,
                  &mBlockIo,
                  NULL
                  );"""
new = old + """
  {
    STATIC EFI_GUID DiagGuid = { 0x7A8F1C42, 0x3B5E, 0x4C2D, { 0x9A, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77 } };
    UINT64 Dd[3];
    Dd[0] = (UINT64)Status;
    Dd[1] = Start;
    Dd[2] = End;
    gRT->SetVariable (L"UnixnuRamDisk", &DiagGuid, EFI_VARIABLE_BOOTSERVICE_ACCESS | EFI_VARIABLE_RUNTIME_ACCESS, sizeof (Dd), Dd);
  }"""
if old in s and 'UnixnuRamDisk' not in s:
    s = src.read_text()
    s = s.replace(old, new, 1)
    src.write_text(s)

hi = """  Start = ReadCells (StartProp, StartLength / 4);
  End   = ReadCells (EndProp, EndLength / 4);"""
lo = hi + """
  // CI: Huawei ABL reports its own fixed chosen initrd (0x70000000..0x70149b3a, not
  // sector-aligned) instead of the boot image's ramdisk_addr/size; our ramdisk is
  // loaded at the header address 0x81000000 (56 MiB, the reserved window).
  Start = 0x81000000ULL;
  End   = 0x73800000ULL;"""
s = src.read_text()
if hi in s and 'Start = 0x81000000ULL;' not in s:
    s = s.replace(hi, lo, 1)
    src.write_text(s)

it = inf.read_text()
if 'gFdtTableGuid' not in it:
    it = it.replace('gSiliciumEntryArgHobGuid', 'gFdtTableGuid                                 ## CONSUMES\n  gSiliciumEntryArgHobGuid', 1)
if 'UefiRuntimeServicesTableLib' not in it:
    it = it.replace('  UefiBootServicesTableLib\n', '  UefiBootServicesTableLib\n  UefiRuntimeServicesTableLib\n', 1)
inf.write_text(it)
print('patched ShengBootMemoryDxe: FDT config table + ramdisk diag variable')
