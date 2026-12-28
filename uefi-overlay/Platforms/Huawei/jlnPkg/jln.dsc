##
#  Copyright (c) 2011 - 2022, ARM Limited. All rights reserved.
#  Copyright (c) 2014, Linaro Limited. All rights reserved.
#  Copyright (c) 2015 - 2020, Intel Corporation. All rights reserved.
#  Copyright (c) 2018, Bingxing Wang. All rights reserved.
#  Copyright (c) Microsoft Corporation.
#
#  SPDX-License-Identifier: BSD-2-Clause-Patent
##

################################################################################
#
# Defines Section - statements that will be processed to create a Makefile.
#
################################################################################
[Defines]
  PLATFORM_NAME                  = jln
  PLATFORM_GUID                  = D1C54442-A8F8-4042-B200-520B251F6E81
  PLATFORM_VERSION               = 0.1
  DSC_SPECIFICATION              = 0x00010005
  OUTPUT_DIRECTORY               = Build/jlnPkg
  SUPPORTED_ARCHITECTURES        = AARCH64
  BUILD_TARGETS                  = RELEASE|DEBUG
  SKUID_IDENTIFIER               = DEFAULT
  FLASH_DEFINITION               = jlnPkg/jln.fdf
  USE_CUSTOM_DISPLAY_DRIVER      = 0

  #
  # 0 = SM6225
  # 1 = SM6225-AD
  #
  SOC_TYPE                       = 0

!include DivarPkg/DivarPkg.dsc.inc

[PcdsFixedAtBuild]
  #
  # DDR Memory
  #
  gArmTokenSpaceGuid.PcdSystemMemoryBase|0x40000000

  #
  # UEFI Stack
  #
  gArmPlatformTokenSpaceGuid.PcdCPUCoresStackBase|0x5FF90000
  gArmPlatformTokenSpaceGuid.PcdCPUCorePrimaryStackSize|0x40000

  #
  # SMBIOS
  #
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemManufacturer|"HUAWEI"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemModel|"nova 9 SE"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemRetailModel|"jln"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemRetailSku|"JLN-AL00"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemBoardModel|"JLN-AL00"

  #
  # Simple Frame Buffer
  #
  # The hx83102p panel is 1200x2000. ABL leaves it scanning out the
  # cont_splash_region at 0x5c000000; SimpleFbDxe publishes that buffer.
  #
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferWidth|1080
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferHeight|2388
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferColorDepth|32
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferFontScale|2
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferDelay|23880

  #
  # Platform PEI
  #
  gQcomPkgTokenSpaceGuid.PcdPlatformType|"LA"
  # The Qcom drivers (EnvDxe, UFSDxe, ClockDxe, ...) look up the XBL HOBs that
  # BuildXblHobs publishes: gEfiInfoBlkHobGuid, gEfiShimLibraryHobGuid and
  # gEfiProdmodeHobGuid (see their GUIDs in the spes binaries). Those three are
  # built unconditionally; the scheduler / FV-list / DTB-extension HOBs are only
  # built when the memory map has an "FD Reserved" region whose code is scanned,
  # and the jln map does not name one, so GetXblHobAddresses returns at once.
  gQcomPkgTokenSpaceGuid.PcdBuildXblHobs|TRUE

[LibraryClasses]
  #
  # Memory Libraries
  #
  MemoryMapLib|jlnPkg/Library/MemoryMapLib/MemoryMapLib.inf

  #
  # QCOM Libraries
  #
  ConfigurationMapLib|jlnPkg/Library/ConfigurationMapLib/ConfigurationMapLib.inf

[Components]
  #
  # UniXNU: the boot manager, its registrar, the ramdisk block device and the XNU loader
  #
  UniXNUPkg/Application/UniXNU/UniXNU.inf
  UniXNUPkg/Driver/UniXNUDxe/UniXNUDxe.inf
  shengPkg/Drivers/ShengBootMemoryDxe/ShengBootMemoryDxe.inf
  DarwinBootPkg/Driver/DarwinBoot.inf
  jlnPkg/Drivers/JlnKeyInputDxe/JlnKeyInputDxe.inf

[LibraryClasses]
  UniXNULib|UniXNUPkg/Library/UniXNULib/UniXNULib.inf
  FdtLib|MdePkg/Library/BaseFdtLib/BaseFdtLib.inf
