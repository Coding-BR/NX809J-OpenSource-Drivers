#!/usr/bin/env bash
# Compare a type-only probe with the stock CRC. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/tests"
cp "$ROOT/drivers/btpower/qcom-pinctrl.h" "$OUT/"
cp "$ROOT/drivers/btpower/tests/pinctrl_abi_probe.c" "$OUT/tests/"
printf 'obj-m += tests/pinctrl_abi_probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "msm_gpio_mpm_wake_set"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/tests/pinctrl_abi_probe.ko" "$OUT/result.json" <<'PY'
import json, subprocess, sys
from pathlib import Path
stock, probe, output = sys.argv[1:]
def crc(flag, path):
    rows = subprocess.check_output(["modprobe", flag, path], text=True).splitlines()
    return dict((name, value) for value, name in (r.split() for r in rows))["msm_gpio_mpm_wake_set"]
old, new = crc("--show-modversions", stock), crc("--show-exports", probe)
result = {"symbol": "msm_gpio_mpm_wake_set", "stock_crc": old, "probe_crc": new,
          "match": old == new, "device_loaded": False}
Path(output).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
if old != new:
    raise SystemExit("CRC mismatch")
print("Type probe CRC matches stock. Do not load the probe.")
PY
