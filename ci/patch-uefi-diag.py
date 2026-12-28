#!/usr/bin/env python3
"""CI: patch the UEFI checkout's ShengBootMemoryDxe.

1. Publish the boot FDT as the gFdtTableGuid configuration table so the UniXNU app can
   read /chosen.
2. Override the /chosen initrd window with the boot image header's ramdisk window
   (Huawei's ABL reports stale Android-ramdisk values there).
3. Trace the ramdisk block-device setup through a configuration table mDiagGuid/Dd:
   mDiag[0] = 0xAAAA0001  entry reached (FDT table published)
              0xAAAA0002  PublishInitrd passed the /chosen + sector guards
              0xAAAA0003  InstallMultipleProtocolInterfaces returned
   mDiag[1] = install status, mDiag[2] = Start, mDiag[3] = End.
   (Config tables hold a pointer, so the app sees the live mDiag values.)

Run from the repository root (the checkout that has uefi/ and UniXNU/).
"""
from pathlib import Path

src = Path('uefi/Platforms/Xiaomi/shengPkg/Drivers/ShengBootMemoryDxe/ShengBootMemoryDxe.c')
inf = src.with_suffix('.inf')
s = src.read_text()

# 1. statics for the trace table, next to the existing globals
if 'mDiagGuid' not in s:
    anchor = 'STATIC UINT8                    *mRamBase;'
    statics = ('STATIC UINT64                   mDiag[4];\n'
               'STATIC EFI_GUID                 mDiagGuid = { 0x7A8F1C42, 0x3B5E, 0x4C2D, '
               '{ 0x9A, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77 } };\n'
               'STATIC UINT8                    *mRamBase;')
    s = s.replace(anchor, statics, 1)

# 2. includes + publish FDT table + trace marker 1
if 'InstallConfigurationTable (&gFdtTableGuid' not in s:
    s = s.replace('#include <Library/HobLib.h>', '#include <Library/HobLib.h>\n#include <Guid/Fdt.h>', 1)
    s = s.replace('  AddMemory ((VOID *)(UINTN)Dtb);',
                  '  gBS->InstallConfigurationTable (&gFdtTableGuid, (VOID *)(UINTN)Dtb);\n'
                  '  mDiag[0] = 0xAAAA0001ULL;\n'
                  '  gBS->InstallConfigurationTable (&mDiagGuid, mDiag);\n'
                  '  AddMemory ((VOID *)(UINTN)Dtb);', 1)

# 3. force our ramdisk window right after the /chosen properties are read
hi = ('  Start = ReadCells (StartProp, StartLength / 4);\n'
      '  End   = ReadCells (EndProp, EndLength / 4);')
lo = hi + ('\n  // Huawei ABL reports its own fixed chosen initrd (0x70000000..0x70149b3a,\n'
           '  // not sector-aligned); our ramdisk is loaded at the header address.\n'
           '  Start = 0x81000000ULL;\n'
           '  End   = 0x73800000ULL;')
if hi in s and 'Start = 0x81000000ULL;' not in s:
    s = s.replace(hi, lo, 1)

# 4. trace marker 2 after the guards
g = '  mRamBase                = (UINT8 *)(UINTN)Start;'
if 'AAAA0002' not in s:
    s = s.replace(g, '  mDiag[0] = 0xAAAA0002ULL;\n  mDiag[2] = Start;\n  mDiag[3] = End;\n' + g, 1)

# 5. trace marker 3 after the protocol install
old = """  Handle = NULL;
  Status = gBS->InstallMultipleProtocolInterfaces (
                  &Handle,
                  &gEfiDevicePathProtocolGuid,
                  &mDevicePath,
                  &gEfiBlockIoProtocolGuid,
                  &mBlockIo,
                  NULL
                  );"""
if 'AAAA0003' not in s and old in s:
    s = s.replace(old, old + '\n  mDiag[0] = 0xAAAA0003ULL;\n  mDiag[1] = (UINT64)Status;', 1)

# 6. finer markers inside PublishInitrd
if 'AAAA0010' not in s:
    s = s.replace('  EFI_HANDLE  Handle;\n\n  Chosen = FdtPathOffset (Fdt, "/chosen");',
                  '  EFI_HANDLE  Handle;\n\n  mDiag[0] = 0xAAAA0010ULL;\n  Chosen = FdtPathOffset (Fdt, "/chosen");', 1)
if 'AAAA0011' not in s:
    s = s.replace('  StartProp = FdtGetProp (Fdt, Chosen, "linux,initrd-start", &StartLength);',
                  '  mDiag[0] = 0xAAAA0011ULL;\n  StartProp = FdtGetProp (Fdt, Chosen, "linux,initrd-start", &StartLength);', 1)
if 'AAAA0012' not in s:
    s = s.replace('  Start = ReadCells (StartProp, StartLength / 4);',
                  '  mDiag[0] = 0xAAAA0012ULL;\n  Start = ReadCells (StartProp, StartLength / 4);', 1)
if 'AAAA0014' not in s:
    s = s.replace('  Handle = NULL;', '  mDiag[0] = 0xAAAA0014ULL;\n  Handle = NULL;', 1)

src.write_text(s)

it = inf.read_text()
if 'gFdtTableGuid' not in it:
    it = it.replace('gSiliciumEntryArgHobGuid', 'gFdtTableGuid                                 ## CONSUMES\n  gSiliciumEntryArgHobGuid', 1)
inf.write_text(it)
print('patched ShengBootMemoryDxe: FDT config table + ramdisk trace')
