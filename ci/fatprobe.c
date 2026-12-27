
// CI diagnostic: scan the UEFI memory map for an MS FAT32 boot sector ("FAT32" at +0x52) and
// return the page-aligned address where it was found (0 = not found). Used to locate the
// boot image ramdisk that Huawei's ABL loads somewhere without reporting it in /chosen.
STATIC UINT64
UniXNUDiagFatScan (
  VOID
  )
{
  EFI_MEMORY_DESCRIPTOR  *Map;
  EFI_MEMORY_DESCRIPTOR  *Desc;
  UINTN                  Size;
  UINTN                  Key;
  UINTN                  DescSize;
  UINT32                 Ver;
  UINTN                  Count;
  UINTN                  Index;
  UINT64                 Addr;
  UINT64                 End;
  UINT8                  *B;
  EFI_STATUS             Status;

  Size = 0; Key = 0; DescSize = 0; Ver = 0;
  Status = gBS->GetMemoryMap (&Size, NULL, &Key, &DescSize, &Ver);
  if ((Status != EFI_BUFFER_TOO_SMALL) || (Size == 0) || (DescSize == 0)) {
    return 0;
  }
  Size += DescSize * 8;
  Map = AllocatePool (Size);
  if (Map == NULL) {
    return 0;
  }
  Status = gBS->GetMemoryMap (&Size, Map, &Key, &DescSize, &Ver);
  if (EFI_ERROR (Status)) {
    FreePool (Map);
    return 0;
  }
  Count = Size / DescSize;
  for (Index = 0; Index < Count; Index++) {
    Desc = (EFI_MEMORY_DESCRIPTOR *)((UINT8 *)Map + Index * DescSize);
    if ((Desc->Type == EfiUnusableMemory) || (Desc->Type == EfiMemoryMappedIO) ||
        (Desc->Type == EfiMemoryMappedIOPortSpace) || (Desc->Type == EfiPalCode)) {
      continue;
    }
    Addr = Desc->PhysicalStart;
    End  = Addr + (Desc->NumberOfPages << 12);
    if (End > 0x100000000ULL) {
      End = 0x100000000ULL;
    }
    while (Addr + 512 <= End) {
      B = (UINT8 *)(UINTN)Addr;
      if ((B[0x52] == 'F') && (B[0x53] == 'A') && (B[0x54] == 'T') && (B[0x55] == '3') && (B[0x56] == '2')) {
        FreePool (Map);
        return Addr;
      }
      Addr += 0x1000;
    }
  }
  FreePool (Map);
  return 0;
}
