#!/usr/bin/env bash
# Local build only. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to observed diagnostic symbol versions}"
: "${STOCK:?Set STOCK to extracted original ledtrig-pattern.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/ledtrig_pattern/"{Makefile,ledtrig-pattern.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/leds/trigger" \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/ledtrig-pattern.ko"
[[ -z $(modinfo -F depends "$STOCK") && -z $(modinfo -F depends "$CANDIDATE") ]]
for label in stock candidate; do
  if [[ $label == stock ]]; then file=$STOCK; else file=$CANDIDATE; fi
  modprobe --show-modversions "$file" | sort > "$OUT/$label-versions.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
python3 "$ROOT/tools/test_ledtrig_pattern.py" | tee "$OUT/host-test.txt"
# The comparison can report differences. Preserve them for review.
status=0
"$TEST_PYTHON" "$ROOT/tools/compare_reboot_mode_elf.py" \
  --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/elf-comparison.json" || status=$?
if (( status > 1 )) || [[ ! -s "$OUT/elf-comparison.json" ]]; then
  echo "ELF comparison failed to run" >&2; exit 1
fi
"$TEST_PYTHON" -c 'import json,sys; json.load(open(sys.argv[1]))' "$OUT/elf-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" \
  --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_relocations.py" \
  --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/relocation-comparison.json"
echo "CRC and host checks passed. Review binary comparisons before any device trial."
