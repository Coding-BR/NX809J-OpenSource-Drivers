#!/usr/bin/env bash
# Offline builds for the documented Qualcomm crypto and RNG candidates.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original module}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
case "${1:-}" in
 qcrypto-msm_dlkm) rel=crypto-qti ;;
 qrng_dlkm) rel=qrng ;;
 *) echo "Select qcrypto-msm_dlkm or qrng_dlkm" >&2; exit 1 ;;
esac
driver=$1
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$driver/." "$OUT/module/"
printf 'ccflags-y += -I%s/module -I%s/module/include/uapi\n' "$OUT" "$OUT" >> "$OUT/module/Makefile"
python3 - "$SYMVERS" "$STOCK" "$OUT/providers.symvers" <<'PY'
import subprocess,sys
from pathlib import Path
source,stock,dest=map(Path,sys.argv[1:])
r=subprocess.run(["modprobe","--show-exports",str(stock)],text=True,capture_output=True)
if r.returncode and not (not r.stdout and "No data available" in r.stderr):
    raise SystemExit(r.stderr)
own={line.split()[1] for line in r.stdout.splitlines()}
dest.write_text("\n".join(line for line in source.read_text().splitlines()
                         if len(line.split())<2 or line.split()[1] not in own)+"\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel/$rel -include $OUT/module/sec-kernel_defconfig.h" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$driver.ko"
python3 "$ROOT/tools/test_vendor_offline.py" "$driver" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/drivers/$driver/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
PY
echo "Offline checks passed."
