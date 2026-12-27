#!/usr/bin/env bash
# Build and compare the QMI helpers candidate without accessing a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qmi-helpers/." "$OUT/module/"
"$TEST_PYTHON" - "$STOCK" "$SYMVERS" "$OUT/providers.symvers" <<'PY'
import subprocess, sys
from pathlib import Path
stock, source, target = sys.argv[1:]
exports = subprocess.check_output(["modprobe", "--show-exports", stock], text=True)
own = {line.split()[1] for line in exports.splitlines()}
lines = Path(source).read_text().splitlines()
Path(target).write_text("\n".join(line for line in lines if len(line.split()) < 2 or line.split()[1] not in own) + "\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qmi_helpers.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --named-bss --symbol-map "$ROOT/references/nx809j-qmi-helpers/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_qmi_helpers_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" - "$OUT/functions.json" "$OUT/runtime.json" <<'PY'
import json, sys
from pathlib import Path
functions, runtime = (json.loads(Path(p).read_text()) for p in sys.argv[1:])
assert functions and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
assert runtime["object_normalized_match"]
PY
printf 'PASS: 8 simulated QMI decoding checks\n' > "$OUT/host.txt"
