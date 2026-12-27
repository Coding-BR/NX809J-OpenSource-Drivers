#!/usr/bin/env bash
# Offline build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original btpower.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/btpower/"{Makefile,btpower.c,btpower.h,cnss_utils.h,qcom-pinctrl.h} "$OUT/module/"
python3 - "$STOCK" "$SYMVERS" "$OUT/providers.symvers" <<'PYFILTER'
from pathlib import Path
import subprocess, sys
stock, source, output = sys.argv[1:]
exports = subprocess.check_output(["modprobe", "--show-exports", stock], text=True)
own = {line.split()[1] for line in exports.splitlines()}
lines = Path(source).read_text().splitlines()
Path(output).write_text("\n".join(line for line in lines if line.split()[1] not in own) + "\n")
PYFILTER
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/bt-kernel/pwr" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/btpower.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
 modprobe --show-exports "$f" | sort > "$OUT/$kind-exports.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-exports.txt
python3 "$ROOT/tools/test_btpower.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --codetag-lines --symbol-map "$ROOT/drivers/btpower/symbol-map.json" \
 --rodata-prefix-bytes 120 --rodata-suffix-bytes 48 > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" -c 'import json,sys; assert json.load(open(sys.argv[1]))["object_normalized_match"]' "$OUT/runtime-comparison.json"
echo "Local version, export, normalized runtime and host checks passed."
