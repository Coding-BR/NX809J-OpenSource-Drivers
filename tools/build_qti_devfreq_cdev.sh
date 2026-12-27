#!/usr/bin/env bash
# Build and emulate the local devfreq cooling candidate without device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/qti_devfreq_cdev/"{Makefile,*.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/thermal/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qti_devfreq_cdev.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/references/nx809j-qti-devfreq-cdev/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_qti_devfreq_cdev_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
printf 'PASS: 16 simulated devfreq cooling checks\n' > "$OUT/host.txt"
"$TEST_PYTHON" - "$OUT/functions.json" "$OUT/runtime.json" <<'PY'
import json
import sys
from pathlib import Path
functions, runtime = (json.loads(Path(p).read_text()) for p in sys.argv[1:])
assert functions and all(v["stock"] and v["candidate"] and
                         v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]
                         for v in functions.values()), "Function bytes differ"
assert runtime["object_normalized_match"], "Runtime sections differ"
print("Function and runtime comparisons passed")
PY
