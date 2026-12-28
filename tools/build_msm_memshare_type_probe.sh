#!/usr/bin/env bash
# Compare the SCM declaration CRC. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/msm_memshare/tests/scm_type_probe.c" "$OUT/probe.c"
printf 'obj-m += probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "qcom_scm_assign_mem"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/probe.ko" "$OUT/result.json" <<'PY'
import json, subprocess, sys
from pathlib import Path
def crc(flag, path):
    rows = subprocess.check_output(["modprobe", flag, path], text=True).splitlines()
    return dict((name, value) for value, name in (row.split() for row in rows))["qcom_scm_assign_mem"]
stock, probe = crc("--show-modversions", sys.argv[1]), crc("--show-exports", sys.argv[2])
result = dict(symbol="qcom_scm_assign_mem", stock_crc=stock, probe_crc=probe,
              match=stock == probe, device_loaded=False)
Path(sys.argv[3]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
if stock != probe:
    raise SystemExit("Type probe CRC mismatch")
print("SCM type CRC matches. Never load the probe.")
PY
