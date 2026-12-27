#!/usr/bin/env bash
# Offline build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original msm_ext_display.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/msm_ext_display/"{Makefile,msm_ext_display.c,msm_ext_display.h} "$OUT/module/"
# Exclude the module's own exports from the diagnostic provider table.
python3 - "$STOCK" "$SYMVERS" "$OUT/providers.symvers" <<'PY'
from pathlib import Path
import subprocess, sys
stock, source, output = sys.argv[1:]
exports = subprocess.check_output(["modprobe", "--show-exports", stock], text=True)
own = {line.split()[1] for line in exports.splitlines()}
lines = Path(source).read_text().splitlines()
Path(output).write_text("\n".join(line for line in lines if line.split()[1] not in own) + "\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/mm-drivers/msm_ext_display/src" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/msm_ext_display.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
 modprobe --show-exports "$f" | sort > "$OUT/$kind-exports.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-exports.txt
python3 "$ROOT/tools/test_msm_ext_display.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" -c 'import json,sys; assert json.load(open(sys.argv[1]))["object_normalized_match"]' "$OUT/runtime-comparison.json"
echo "Local version, export, normalized runtime and host checks passed."
