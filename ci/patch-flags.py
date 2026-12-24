#!/usr/bin/env python3
"""Replace the clang-22-only -Wno-unnecessary-virtual-specifier flag with -Wno-unknown-warning-option
so the kernel/archive scripts also compile with the Xcode 26.3 clang available on macos-15 runners.

Usage: python3 ci/patch-flags.py <UniXNU-checkout> <device-checkout>
"""
import pathlib, sys

roots = [pathlib.Path(p) for p in sys.argv[1:]]
old = '-Wno-unnecessary-virtual-specifier'
new = '-Wno-unknown-warning-option'
changed = 0
for root in roots:
    for sub in ('scripts',):
        base = root / sub
        if not base.is_dir():
            continue
        for path in list(base.rglob('*.py')) + list(base.rglob('*.sh')):
            try:
                text = path.read_text(encoding='utf-8')
            except (UnicodeDecodeError, OSError):
                continue
            if old in text:
                path.write_text(text.replace(old, new), encoding='utf-8')
                changed += 1
print(f'patched {changed} script(s)')
