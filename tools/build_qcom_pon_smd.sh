#!/usr/bin/env bash
# Offline build and checks. Does not access the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original module}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
case "${1:-}" in
 qcom_pon)
  filename=qcom-pon; rel=drivers/power/reset; config=CONFIG_QCOM_PON_MODULE
  : "${REBOOT_MODE_PROVIDER:?Set REBOOT_MODE_PROVIDER to original reboot-mode.ko}" ;;
 qcom_smd)
  filename=qcom_smd; rel=drivers/rpmsg; config=CONFIG_RPMSG_QCOM_SMD_MODULE ;;
 *) echo "Use qcom_pon or qcom_smd" >&2; exit 1 ;;
esac
driver=$1
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/$driver/"{Makefile,"$filename.c"} "$OUT/module/"
printf 'ccflags-y += -I%s/%s\n' "$KERNEL_SOURCE" "$rel" >> "$OUT/module/Makefile"
python3 - "$SYMVERS" "$STOCK" "$OUT/providers.symvers" <<'PY'
import subprocess, sys
from pathlib import Path
source, stock, dest = map(Path, sys.argv[1:])
result = subprocess.run(["modprobe", "--show-exports", str(stock)], text=True, capture_output=True)
if result.returncode and not (not result.stdout and "No data available" in result.stderr):
    raise SystemExit(result.stderr)
own = {line.split()[1] for line in result.stdout.splitlines()}
lines = [line for line in source.read_text().splitlines()
         if len(line.split()) < 2 or line.split()[1] not in own]
dest.write_text("\n".join(lines) + "\n")
PY
if [[ $driver == qcom_pon ]]; then
 python3 - "$OUT/providers.symvers" "$REBOOT_MODE_PROVIDER" <<'PY'
import subprocess, sys
from pathlib import Path
p = Path(sys.argv[1])
existing = {line.split()[1] for line in p.read_text().splitlines() if len(line.split()) >= 2}
exports = subprocess.check_output(["modprobe", "--show-exports", sys.argv[2]], text=True)
with p.open("a") as stream:
    for line in exports.splitlines():
        crc, symbol = line.split()
        if symbol not in existing:
            stream.write(f"{crc}\t{symbol}\treboot-mode\tEXPORT_SYMBOL_GPL\t\n")
PY
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/$rel -D$config=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$filename.ko"
python3 "$ROOT/tools/test_qcom_pon_smd.py" "$driver" | tee "$OUT/host-test.txt"
args=()
if [[ $driver == qcom_smd ]]; then
 args+=(--symbol-map "$ROOT/drivers/qcom_smd/symbol-map.json")
fi
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines "${args[@]}" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" - "$OUT" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
assert json.loads((p / "runtime.json").read_text())["object_normalized_match"]
f = json.loads((p / "functions.json").read_text())
assert all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in f.values())
PY
echo "Offline checks passed."
