#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build and compare the NFC candidate offline. Never loads or installs it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "d07884f1bb01aecf30be9d7351000d5066de6b15845b5cab617cdbe89a02c068  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp -a "$ROOT/drivers/st54jnfc/full" "$M"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/nfc/st54j -fdebug-prefix-map=$M=../soc-repo/drivers/nfc/st54j" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/st54jnfc.ko"
for pair in "compare_all_function_symbols:functions" "compare_module_versions:versions" "compare_module_runtime:runtime"; do
  tool=${pair%:*}; report=${pair#*:}
  set +e
  "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$C" > "$OUT/$report.json"
  rc=$?
  set -e
  (( rc <= 1 )) || exit "$rc"
done
for pair in "ping:ping" "control:control" "io:io" "power:power" "sysfs:sysfs" "probe:probe"; do
  test=${pair%:*}
  "$TEST_PYTHON" "$ROOT/tools/test_st54jnfc_${test}_emulation.py" \
    --stock "$STOCK" --candidate "$C" > "$OUT/${pair#*:}.json"
done
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
