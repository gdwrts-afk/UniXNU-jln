INF MdeModulePkg/Core/Dxe/DxeMain.inf
INF MdeModulePkg/Universal/PCD/Dxe/Pcd.inf

INF MdeModulePkg/Universal/ReportStatusCodeRouter/RuntimeDxe/ReportStatusCodeRouterRuntimeDxe.inf
INF MdeModulePkg/Universal/StatusCodeHandler/RuntimeDxe/StatusCodeHandlerRuntimeDxe.inf
INF ArmPkg/Drivers/CpuDxe/CpuDxe.inf
INF MdeModulePkg/Core/RuntimeDxe/RuntimeDxe.inf
INF MdeModulePkg/Universal/SecurityStubDxe/SecurityStubDxe.inf

INF MdeModulePkg/Universal/WatchdogTimerDxe/WatchdogTimer.inf
INF MdeModulePkg/Universal/CapsuleRuntimeDxe/CapsuleRuntimeDxe.inf
INF MdeModulePkg/Universal/Variable/RuntimeDxe/VariableRuntimeDxe.inf
INF EmbeddedPkg/EmbeddedMonotonicCounter/EmbeddedMonotonicCounter.inf
INF EmbeddedPkg/SimpleTextInOutSerial/SimpleTextInOutSerial.inf
INF MdeModulePkg/Universal/ResetSystemRuntimeDxe/ResetSystemRuntimeDxe.inf
INF EmbeddedPkg/RealTimeClockRuntimeDxe/RealTimeClockRuntimeDxe.inf
INF EmbeddedPkg/MetronomeDxe/MetronomeDxe.inf
INF MdeModulePkg/Universal/HiiDatabaseDxe/HiiDatabaseDxe.inf
INF ArmPkg/Drivers/ArmGicDxe/ArmGicDxe.inf
INF ArmPkg/Drivers/TimerDxe/TimerDxe.inf

INF MdeModulePkg/Universal/DevicePathDxe/DevicePathDxe.inf
INF MdeModulePkg/Universal/PrintDxe/PrintDxe.inf

# The boot manager and its XNU loader.
# The XNU loader is part of the firmware: a driver loaded from a volume is
# refused by the image verification of this build.
INF shengPkg/Drivers/ShengBootMemoryDxe/ShengBootMemoryDxe.inf
INF DarwinBootPkg/Driver/DarwinBoot.inf

# Qcom SM6225 stack (spes binaries, same SoC as jln): UFS block device + FAT.
INF Binaries/spes/QcomPkg/Drivers/EnvDxe/EnvDxe.inf
INF Binaries/spes/QcomPkg/Drivers/ChipInfoDxe/ChipInfoDxe.inf
INF Binaries/spes/QcomPkg/Drivers/GLinkDxe/GLinkDxe.inf
INF Binaries/spes/QcomPkg/Drivers/SmemDxe/SmemDxe.inf
INF Binaries/spes/QcomPkg/Drivers/ULogDxe/ULogDxe.inf
INF Binaries/spes/QcomPkg/Drivers/NpaDxe/NpaDxe.inf
INF Binaries/spes/QcomPkg/Drivers/TzDxe/ScmDxeLA.inf
INF Binaries/spes/QcomPkg/Drivers/TzDxe/TzDxeLA.inf
# Use Binary Version of these two Drivers to Make UFS work correct.
INF Binaries/spes/MdeModulePkg/Universal/Disk/DiskIoDxe/DiskIoDxe.inf
INF Binaries/spes/MdeModulePkg/Universal/Disk/PartitionDxe/PartitionDxe.inf
INF FatPkg/EnhancedFatDxe/Fat.inf
INF MdeModulePkg/Universal/Disk/UnicodeCollation/EnglishDxe/EnglishDxe.inf
INF Binaries/spes/QcomPkg/Drivers/DALSYSDxe/DALSYSDxe.inf
INF Binaries/spes/QcomPkg/Drivers/VcsDxe/VcsDxe.inf
INF Binaries/spes/QcomPkg/Drivers/ClockDxe/ClockDxe.inf
INF Binaries/spes/QcomPkg/Drivers/HALIOMMUDxe/HALIOMMUDxe.inf
INF Binaries/spes/QcomPkg/Drivers/HWIODxe/HWIODxe.inf
INF Binaries/spes/QcomPkg/Drivers/GpiDxe/GpiDxe.inf
INF Binaries/spes/QcomPkg/Drivers/I2CDxe/I2CDxe.inf
INF Binaries/spes/QcomPkg/Drivers/SPMIDxe/SPMIDxe.inf
INF Binaries/spes/QcomPkg/Drivers/SdccDxe/SdccDxe.inf
INF Binaries/spes/QcomPkg/Drivers/UFSDxe/UFSDxe.inf
INF Binaries/spes/QcomPkg/Drivers/TLMMDxe/TLMMDxe.inf
INF Binaries/spes/QcomPkg/Drivers/PlatformInfoDxe/PlatformInfoDxe.inf
INF Binaries/spes/QcomPkg/Drivers/PmicDxe/PmicDxeLa.inf
INF Binaries/spes/QcomPkg/Drivers/DDRInfoDxe/DDRInfoDxe.inf
INF Binaries/spes/QcomPkg/Drivers/HashDxe/HashDxe.inf
INF Binaries/spes/QcomPkg/Drivers/CipherDxe/CipherDxe.inf
INF Binaries/spes/QcomPkg/Drivers/MacDxe/MacDxe.inf
INF Binaries/spes/QcomPkg/SocPkg/DivarPkg/Drivers/RNGDxe/RngDxe.inf
INF Binaries/spes/QcomPkg/Drivers/ShmBridgeDxe/ShmBridgeDxeLA.inf
INF Binaries/spes/QcomPkg/Drivers/PILDxe/PILDxe.inf

# ABL leaves the panel scanning out cont_splash_region; this driver publishes
# that buffer as the GOP. No vendor display driver is needed.
INF SiliciumPkg/Drivers/SimpleFbDxe/SimpleFbDxe.inf

# Volume up (TLMM GPIO 5) as Enter for the UniXNU menu.
INF jlnPkg/Drivers/JlnKeyInputDxe/JlnKeyInputDxe.inf

INF MdeModulePkg/Universal/BdsDxe/BdsDxe.inf

INF MdeModulePkg/Universal/Console/ConPlatformDxe/ConPlatformDxe.inf
INF MdeModulePkg/Universal/Console/ConSplitterDxe/ConSplitterDxe.inf
INF MdeModulePkg/Universal/Console/GraphicsConsoleDxe/GraphicsConsoleDxe.inf
