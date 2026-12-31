#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline-only review using the source and provider CRCs from the pinned tree.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${PROVIDERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "0d6450ff79f0cb43c060224ed6d619b0ce6107f674a5ad56cf44e32c37e245c9  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
for i in 1 2; do
  M="$OUT/module-$i"
  mkdir "$M"
  cp -a "$ROOT/variants/oneplus-reference/i3c-master-msm-geni/." "$M/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="-DCONFIG_IPC_LOGGING=1 -DCONFIG_MSM_GPI_DMA=1 -I$M/include -I$M -fmacro-prefix-map=$M=../soc-repo/drivers/i3c/master -fdebug-prefix-map=$M=../soc-repo/drivers/zte" \
    KBUILD_EXTRA_SYMBOLS="$PROVIDERS" modules > "$OUT/build-$i.log" 2>&1
  cp "$M/i3c-master-msm-geni.ko" "$OUT/build-$i.ko"
done
cmp "$OUT/build-1.ko" "$OUT/build-2.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$OUT/build-1.ko" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_kcfi.py" --stock "$STOCK" --candidate "$OUT/build-1.ko" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$OUT/build-1.ko" > "$OUT/versions.json"
"$TEST_PYTHON" - "$OUT/runtime.json" <<'PY'
import json,sys
r=json.load(open(sys.argv[1]))
if not r["match"] or not r["object_normalized_match"]:
    raise SystemExit("Runtime comparison failed")
PY
sha256sum "$OUT"/build-{1,2}.ko
