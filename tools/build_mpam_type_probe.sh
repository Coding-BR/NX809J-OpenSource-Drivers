#!/usr/bin/env bash
# Compare the SCMI declaration CRC. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir -p "$OUT/include/linux"
cp "$ROOT/drivers/mpam/include/linux/qcom_scmi_vendor.h" "$OUT/include/linux/"
cp "$ROOT/drivers/mpam/tests/scmi_type_probe.c" "$OUT/probe.c"
printf 'obj-m += probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "get_qcom_scmi_device"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" \
 KCFLAGS="-I$OUT/include -DCONFIG_QTI_QCOM_SCMI_CLIENT_MODULE=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/probe.ko" "$OUT/result.json" <<'PY'
import json, subprocess, sys
from pathlib import Path
def crc(flag, path):
    rows = subprocess.check_output(["modprobe", flag, path], text=True).splitlines()
    return dict((name, value) for value, name in (row.split() for row in rows))["get_qcom_scmi_device"]
stock, probe = crc("--show-modversions", sys.argv[1]), crc("--show-exports", sys.argv[2])
result = dict(symbol="get_qcom_scmi_device", stock_crc=stock, probe_crc=probe,
              match=stock == probe, device_loaded=False)
Path(sys.argv[3]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
if stock != probe:
    raise SystemExit("Type probe CRC mismatch")
print("SCMI type CRC matches. Never load the probe.")
PY
