#!/usr/bin/env bash
# Compile an offline layout probe against the selected kernel headers.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${TEST_PYTHON:=python3}"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$ROOT/tools/probes/phy_qcom_qmp_combo_domain_layout.c" "$tmp/domain_layout.c"
printf 'obj-m += domain_layout.o\n' > "$tmp/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$tmp" KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules > "$tmp/build.log" 2>&1
"$TEST_PYTHON" - "$tmp/domain_layout.ko" <<'PY'
import json, struct, sys
from elftools.elf.elffile import ELFFile
with open(sys.argv[1], 'rb') as f:
    elf = ELFFile(f)
    sym, = elf.get_section_by_name('.symtab').get_symbol_by_name('domain_layout')
    data = elf.get_section(sym['st_shndx']).data()[sym['st_value']:sym['st_value']+sym['st_size']]
names = ('device_pm_domain', 'dev_pm_domain_size', 'genpd_domain', 'genpd_flags',
         'flags_from_domain', 'device_size')
values = dict(zip(names, (x for x, in struct.iter_unpack('<Q', data))))
print(json.dumps({k: hex(v) for k, v in values.items()}, indent=2))
if values['device_pm_domain'] != 0x250 or values['flags_from_domain'] != 0x208:
    raise SystemExit('Kernel layout differs from the recorded module')
PY
