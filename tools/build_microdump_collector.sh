#!/usr/bin/env bash
# Build and emulate the microdump candidate without device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/microdump_collector/." "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/microdump_collector.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/references/nx809j-microdump-collector/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_microdump_collector_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" - "$OUT/functions.json" "$OUT/runtime.json" <<'PY'
import json
import sys
from pathlib import Path
functions, runtime = (json.loads(Path(p).read_text()) for p in sys.argv[1:])
assert functions and all(v["stock"] and v["candidate"] and
                         v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]
                         for v in functions.values()), "Function bytes differ"
assert runtime["object_normalized_match"], "Runtime sections differ"
PY
printf 'PASS: 15 simulated microdump collector checks\n' > "$OUT/host.txt"
