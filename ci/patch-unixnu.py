#!/usr/bin/env python3
"""Patch a pristine UniXNU checkout so the tb128fu-derived SM6225 device repository builds on current main.

Adds what the tb128fu fork of UniXNU carried in its own components.toml / scripts:
  * catalog entries for Tb128fuUfs (ShengUfs fork, SM6225) and Adreno610 (Adreno740 fork, no GMU)
  * build-arm-driver.py --sm6225 (sets -DNATIVE_UFS_SM6225=1 for the Tb128fuUfs driver)
  * build-adreno740-accelerator.py --component Adreno610 (staged accelerator for the Adreno 610 archive)

Usage: python3 ci/patch-unixnu.py <UniXNU-checkout>
"""
import pathlib
import sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'UniXNU')

ENTRIES = '''

# ---------------------------------------------------------------------------
# SM6225 (Huawei nova 9 SE / Lenovo TB128FU) device-local drivers, added by UniXNU-jln CI.
# ---------------------------------------------------------------------------
[[component]]
id = "Tb128fuUfs"
kind = "driver"
function = "SM6225 UFS transport and TB128FU persistent storage"
scope = "board"
repository = "https://github.com/xVanTuring/Tb128fuUfs.git"
revision = "c77662101f58553a197c6b4ded0dec39c07187da"
path = "drivers/Tb128fuUfs"
hardware = ["SM6225 UFS controller"]
os_abi = ["ipados-17.7.11-21H461"]
board_dependencies = ["TB128FU userdata layout", "SM6225 clocks and SMMU"]
verified_devices = ["tb128fu"]
dependencies = ["VirtioMmioBlock", "VerifiedRoot"]
source_files = ["NativeUfs.cpp"]
runtime_identifiers = ["NativeUfs", "NativeUfs.cpp"]
build_stage = "kernel"
build = ["build-arm-driver.py", "Tb128fuUfs", "--sm6225"]
outputs = ["build/tb128fu-ufs/libTb128fuUfs.a"]
legacy_name = "NativeUfs"
legacy_outputs = { "build/native-ufs/libNativeUfs.a" = "build/tb128fu-ufs/libTb128fuUfs.a" }

[[component]]
id = "Adreno610"
kind = "driver"
function = "Adreno 610 kernel GPU driver (Adreno740 fork without GMU)"
scope = "gpu"
repository = "https://github.com/xVanTuring/Adreno610.git"
revision = "43848231e83ab219fe0852437dce2d42d41d0fcf"
path = "drivers/Adreno610"
hardware = ["Adreno 610", "SM6225"]
os_abi = ["ipados-17.7.11-21H461"]
board_dependencies = ["ZAP firmware", "reserved memory", "SM6225 GPU SMMU"]
verified_devices = ["tb128fu"]
dependencies = ["AdrenoPM4", "AdrenoFirmware", "ArmSmmu4K"]
source_files = ["NativeAdrenoService.cpp"]
runtime_identifiers = ["NativeAdreno", "NativeAdrenoService.cpp"]
build_stage = "kernel"
build = ["build-arm-driver.py", "Adreno610"]
outputs = ["build/adreno610/libAdreno610.a"]
legacy_name = "NativeAdreno"
legacy_outputs = { "build/native-adreno/libNativeAdreno.a" = "build/adreno610/libAdreno610.a" }
'''

comp = root / 'components.toml'
t = comp.read_text(encoding='utf-8')
if 'id = "Tb128fuUfs"' not in t:
    comp.write_text(t + ENTRIES, encoding='utf-8')
    print('patched components.toml')
else:
    print('components.toml already patched')

# --- build-arm-driver.py: accept --sm6225
p = root / 'scripts/build-arm-driver.py'
s = p.read_text(encoding='utf-8')
if "'--sm6225'" not in s:
    anchor = "parser.add_argument('--negative-verified-block', action='store_true', help='Negative own-buffer control: corrupt only the completed DMA snapshot')"
    assert anchor in s, 'build-arm-driver.py anchor not found'
    s = s.replace(anchor, anchor + "\nparser.add_argument('--sm6225', action='store_true', help='SM6225 UFS controller variant (Tb128fuUfs)')", 1)
    define_anchor = "if component == 'NativeUfs':\n    command += ['-I', str(ROOT / 'kits/VerifiedRoot/include'), '-I', str(ROOT / 'drivers/VirtioMmioBlock'),\n                '-DNATIVE_VERIFIED_BLOCK=1', '-DNATIVE_VERIFIED_BLOCK_MULTI_POLICY=1', '-mgeneral-regs-only']"
    assert define_anchor in s, 'build-arm-driver.py NativeUfs branch not found'
    s = s.replace(define_anchor, define_anchor + "\n    if args.sm6225:\n        command += ['-DNATIVE_UFS_SM6225=1']", 1)
    p.write_text(s, encoding='utf-8')
    print('patched build-arm-driver.py')
else:
    print('build-arm-driver.py already patched')

# --- build-adreno740-accelerator.py: accept --component Adreno610
p = root / 'scripts/build-adreno740-accelerator.py'
s = p.read_text(encoding='utf-8')
if '_TB_COMPONENT' not in s:
    old_head = "ROOT = Path(__file__).resolve().parents[1]\nOUT = ROOT / 'build/adreno740-accelerator'"
    new_head = """ROOT = Path(__file__).resolve().parents[1]
# tb128fu fork compatibility: --component Adreno610 builds the Adreno 610 staged accelerator
_TB_COMPONENT = 'Adreno740'
_tb_argv = sys.argv[1:]
for _tb_i, _tb_a in enumerate(_tb_argv):
    if _tb_a == '--component' and _tb_i + 1 < len(_tb_argv):
        _TB_COMPONENT = _tb_argv[_tb_i + 1]
    elif _tb_a.startswith('--component='):
        _TB_COMPONENT = _tb_a.split('=', 1)[1]
if _TB_COMPONENT == 'Adreno610':
    _TB_DRV, _TB_OUT, _TB_ARCH, _TB_NATIVE = 'Adreno610', 'adreno610-accelerator', 'libAdreno610Accelerator.late.a', 'build/adreno610/libAdreno610.a'
else:
    _TB_DRV, _TB_OUT, _TB_ARCH, _TB_NATIVE = 'Adreno740', 'adreno740-accelerator', 'libAdreno740Accelerator.late.a', 'build/adreno740/libAdreno740.a'
OUT = ROOT / 'build' / _TB_OUT"""
    assert old_head in s, 'accelerator header not found'
    s = s.replace(old_head, new_head, 1)
    s = s.replace("source = ROOT / 'drivers/Adreno740/NativeAdrenoAccelerator.cpp'",
                  "source = ROOT / 'drivers' / _TB_DRV / 'NativeAdrenoAccelerator.cpp'", 1)
    s = s.replace("archive = OUT / 'libAdreno740Accelerator.late.a'", "archive = OUT / _TB_ARCH", 1)
    s = s.replace("native = ROOT / 'build/adreno740/libAdreno740.a'", "native = ROOT / _TB_NATIVE", 1)
    p.write_text(s, encoding='utf-8')
    print('patched build-adreno740-accelerator.py')
else:
    print('build-adreno740-accelerator.py already patched')

print('patch-unixnu done')
