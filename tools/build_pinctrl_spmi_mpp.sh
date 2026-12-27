#!/usr/bin/env bash
# Offline build and checks. Does not access the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original pinctrl-spmi-mpp.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/pinctrl_spmi_mpp/"{Makefile,pinctrl-spmi-mpp.c} "$OUT/module/"
printf 'ccflags-y += -I%s/drivers/pinctrl/qcom\n' "$KERNEL_SOURCE" >> "$OUT/module/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/pinctrl/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/pinctrl-spmi-mpp.ko"
printf '{}' > "$OUT/symbol-map.json"
"$TEST_PYTHON" "$ROOT/tools/test_pinctrl_spmi_mpp.py" --stock "$STOCK" --candidate "$CANDIDATE" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$OUT/symbol-map.json" --rodata-suffix-bytes 92 > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" - "$OUT" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
r = json.loads((p / 'runtime.json').read_text())
f = json.loads((p / 'functions.json').read_text())
assert r['object_normalized_match']
assert all(v['stock'] and v['candidate'] and v['stock']['raw_sha256'] == v['candidate']['raw_sha256'] for v in f.values())
PY
echo "Offline checks passed."
