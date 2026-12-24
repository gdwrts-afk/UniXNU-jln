# UniXNU-jln

UniXNU device repository for the **Huawei nova 9 SE (JLN-AL00 / JLN-LX1, HWJLN-Q)**, Qualcomm
SM6225 (Snapdragon 680 4G, `qcom,khaje-idp`), Adreno 610, 8 GiB LPDDR4x, UFS, 1080x2388.

Derived from [UniXNU-tb128fu](https://github.com/xVanTuring/UniXNU-tb128fu) (Lenovo Xiaoxin Pad
2022, same SM6225 SoC), which is the closest hardware-proven reference (iPadOS 17.7.11 reaches
the home screen there).

## Status

Work in progress, first bring-up. See `../README.md` and `../notes/PORTING-LOG.md` for the full
evidence log.

| Area | State |
| --- | --- |
| Device inputs (partitions, DT, reserved memory, iomem) | dumped from the running phone |
| `board.toml` / defconfig / ADT generator | adapted from tb128fu; resolves with `./unixnu defconfig` |
| UEFI package | `Platforms/Huawei/jlnPkg` in `uefi-tb128fu-ref` (pure Mu, SM6225 Divar) |
| Firmware FD | build pending (EDK2 in progress) |
| Kernel / payload | not built: needs the Linux XNU toolchain (custom LLVM build) |
| Touch | Novatek NVT-ts @ I2C 0x62 — driver not written yet (tb128fu's Himax driver does not apply) |
| Wi-Fi/BT | Qualcomm WCN3950 — no driver yet |
| fastboot boot | rejected by Huawei ABL; testing requires `fastboot flash boot` with a backup |

## Hardware notes (from the live device tree / iomem)

* RAM banks: `0x40000000+0x3bb00000`, `0x80000000+0xc0000000`, `0x140000000+0x100000000`.
* GICv3 `0x0f200000`/`0x0f300000` (stride 0x20000), arch timer `0x0f120000` @ 19.2 MHz.
* Display: `lcd_kit_jln_110_a06_6p78_qcom`, 1080x2388, `cont_splash_region@5c000000` 16 MiB,
  `dfps_data_region@5cf00000` 1 MiB, backlight KTZ8864.
* Reserved: `hyp 0x45700000+0x600000`, `xbl_aop 0x45e00000+0x140000`, `smem 0x46000000+0x200000`,
  `modem 0x4ab00000+0x6900000`, `pil_adsp 0x53800000+0x2500000`, `removed 0x60000000+0x4900000`,
  `rainbow 0x64900000+0x400000`, `bootfail 0x64d00000+0x800`.
* userdata `sda38`: 4 KiB LBA `0x260a00..0x1d7e7fa` (erasing/flashing it wipes Android).
* `fastboot boot` returns `Failed to load/authenticate boot image: Load Error` even for a trimmed
  stock header-v2 image; the bootloader is unlocked and `fastboot flash boot` works.

## Build (intended)

```sh
# from a UniXNU checkout beside this repository
./unixnu defconfig jln_defconfig -D ../UniXNU-jln
./unixnu fetch    -D ../UniXNU-jln
./unixnu firmware -D ../UniXNU-jln --uefi ../uefi-tb128fu-ref --clang-bin /usr/bin --target DEBUG
# kernel/payload need the Linux XNU toolchain (scripts/linux/setup-toolchain.py)
```

UEFI firmware image is packed with `scripts/pack_jln_boot.sh` (BootShim + FD, Android boot header
v2 with a DTB section, following the Huawei dby_w09 verified layout).

## Layout

* `board.toml` — board/IPSW/firmware/payload/ADT settings (schema of the tb128fu repo).
* `configs/jln_defconfig` — kernel configuration inherited from tb128fu.
* `scripts/make-jln-adt.py` — Apple device tree generator (compatible `huawei,jln`).
* `drivers/` — git submodules (Adreno610, AdrenoMetal, ArmCpu, Tb128fuUfs, ArmSmmu4K,
  GopFramebuffer, ShengHidInput); `Tb128fuUfs` is the SM6225 UFS driver, kept under its original
  module name for now.
* `package/`, `kits/`, `scripts/` — board code inherited from tb128fu; touch driver still Himax.
