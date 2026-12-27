#!/usr/bin/env bash
# Build and compare locally. Never loads a module or accesses the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol versions}"
: "${STOCK:?Set STOCK to the extracted stock stm_p_ost.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
[[ $(modinfo -F depends "$STOCK") == stm_core ]] || { echo "Unexpected stock dependency" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/stm_p_ost/"{Makefile,stm_p_ost.c,stm.h} "$OUT/module/"
# The diagnostic symbol list labels these providers vmlinux. Restore their
# observed module owner so modpost emits the stock depends=stm_core metadata.
python3 - "$SYMVERS" "$OUT/provider-corrected.symvers" <<'PY'
import sys
from pathlib import Path
names = {"stm_register_protocol", "stm_unregister_protocol", "stm_data_write", "to_pdrv_policy_node"}
lines, seen = [], set()
for line in Path(sys.argv[1]).read_text().splitlines():
    fields = line.split("\t")
    if len(fields) > 2 and fields[1] in names:
        seen.add(fields[1])
        fields[2] = "stm_core"
    lines.append("\t".join(fields))
if seen != names:
    raise SystemExit("Missing STM provider symbols")
Path(sys.argv[2]).write_text("\n".join(lines) + "\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KBUILD_EXTRA_SYMBOLS="$OUT/provider-corrected.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/stm_p_ost.ko"
[[ $(modinfo -F depends "$CANDIDATE") == stm_core ]] || { echo "Unexpected candidate dependency" >&2; exit 1; }
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/stock-versions.txt" "$OUT/candidate-versions.txt"
"$TEST_PYTHON" "$ROOT/tools/test_stm_p_ost_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
echo "Local dependency, CRC and ARM64 checks passed."
