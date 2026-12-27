#!/usr/bin/env bash
# Build and test locally. This script does not access the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol versions}"
: "${STOCK:?Set STOCK to the extracted stock reboot-mode.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/reboot_mode/"{Makefile,reboot-mode.c} "$OUT/module/"
# The diagnostic list attributes these module exports to vmlinux.
# Exclude them from the extra input when building their provider.
python3 - "$SYMVERS" "$OUT/providers.symvers" <<'PY'
import sys
from pathlib import Path
names = {'reboot_mode_register', 'reboot_mode_unregister',
         'devm_reboot_mode_register', 'devm_reboot_mode_unregister'}
lines, seen = [], set()
for line in Path(sys.argv[1]).read_text().splitlines():
    fields = line.split('\t')
    if len(fields) > 1 and fields[1] in names:
        seen.add(fields[1])
    else:
        lines.append(line)
if 'devm_reboot_mode_register' not in seen:
    raise SystemExit('Unexpected diagnostic symbol list')
Path(sys.argv[2]).write_text('\n'.join(lines) + '\n')
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/power/reset" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/reboot-mode.ko"
[[ -z $(modinfo -F depends "$STOCK") && -z $(modinfo -F depends "$CANDIDATE") ]]
for kind in versions exports; do
  if [[ $kind == versions ]]; then option=--show-modversions; else option=--show-exports; fi
  modprobe "$option" "$STOCK" | sort > "$OUT/stock-$kind.txt"
  modprobe "$option" "$CANDIDATE" | sort > "$OUT/candidate-$kind.txt"
  diff -u "$OUT/stock-$kind.txt" "$OUT/candidate-$kind.txt"
done
"$TEST_PYTHON" "$ROOT/tools/compare_reboot_mode_elf.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/elf-comparison.json"
cc -std=gnu11 -Wall -Wextra -Werror -Wno-unused-parameter -fsanitize=undefined \
  -I"$ROOT/drivers/reboot_mode/tests/include" \
  "$ROOT/drivers/reboot_mode/tests/test_reboot_mode.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
echo "Local CRC, export, ELF and host checks passed."
