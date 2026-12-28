#!/usr/bin/env bash
# Build and compare qce50_dlkm locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original qce50_dlkm.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qce50_dlkm" "$OUT/module"
: "${SPS_PROVIDER:?Set SPS_PROVIDER to the original sps_drv.ko}"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "sps_drv=$SPS_PROVIDER"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel/crypto-qti -DCONFIG_SPS=1 -Wno-error=constant-conversion -Wno-error=shift-count-overflow" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qce50_dlkm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
for which in stock candidate; do
 path="$STOCK"; [[ $which != candidate ]] || path="$CANDIDATE"
 modinfo -F depends "$path" > "$OUT/$which-depends.txt"
done
diff -u "$OUT/"{stock,candidate}-depends.txt
for kind in modversions exports; do
 for which in stock candidate; do
  path="$STOCK"; [[ $which != candidate ]] || path="$CANDIDATE"
  modprobe "--show-$kind" "$path" | sort > "$OUT/$which-$kind.txt"
 done
 diff -u "$OUT/stock-$kind.txt" "$OUT/candidate-$kind.txt"
done
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
PY
python3 "$ROOT/tools/test_qce50_dlkm.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed."
