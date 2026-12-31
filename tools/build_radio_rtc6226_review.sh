#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Requires a prepared matching kernel output and source-generated providers.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${PROVIDERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "be40bb58b0bf394649865487eeecd2d1e8f03eed3c5eadac5220d9031d8648f5  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
for i in 1 2; do
  M="$OUT/module-$i"
  mkdir "$M"
  cp "$ROOT/drivers/radio-i2c-rtc6226-qca/"* "$M/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/bt-kernel/rtc6226 -fdebug-prefix-map=$M=../soc-repo/drivers/zte" \
    KBUILD_EXTRA_SYMBOLS="$PROVIDERS" modules > "$OUT/build-$i.log" 2>&1
  cp "$M/radio-i2c-rtc6226-qca.ko" "$OUT/build-$i.ko"
done
cmp "$OUT/build-1.ko" "$OUT/build-2.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
  --candidate "$OUT/build-1.ko" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_kcfi.py" --stock "$STOCK" \
  --candidate "$OUT/build-1.ko" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/build-1.ko" > "$OUT/versions.json"
"$TEST_PYTHON" - "$OUT/runtime.json" <<'PY'
import json,sys
report=json.load(open(sys.argv[1]))
if not report["match"] or not report["object_normalized_match"]:
    raise SystemExit("Runtime comparison failed")
PY
sha256sum "$OUT"/build-{1,2}.ko
