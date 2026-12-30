#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build and compare offline. This script never loads or installs modules.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${REPEATER_PROVIDER:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "9b92e12d865a9289d49a090f3b1f5de2b0899bd6d0f399bb94988d333bba5d41  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp -a "$ROOT/drivers/repeater-qti-pmic-eusb2" "$M"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK" --provider "repeater=$REPEATER_PROVIDER"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/usb/repeater -fdebug-prefix-map=$M=../soc-repo/drivers/usb/repeater" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/repeater-qti-pmic-eusb2.ko"
for pair in "compare_all_function_symbols:functions" "compare_module_versions:versions" "compare_module_runtime:runtime"; do
  tool=${pair%:*}; report=${pair#*:}
  set +e
  "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$C" > "$OUT/$report.json"
  rc=$?
  set -e
  (( rc <= 1 )) || exit "$rc"
done
"$TEST_PYTHON" "$ROOT/tools/compare_module_export_classes.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/export_classes.json"
"$TEST_PYTHON" "$ROOT/tools/compare_repeater_eusb2_kcfi.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/kcfi.json"
for scope in emulation tune_emulation probe_emulation remove_emulation; do
  "$TEST_PYTHON" "$ROOT/tools/test_repeater_eusb2_$scope.py" --stock "$STOCK" \
    --candidate "$C" > "$OUT/$scope.json"
done
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
