#!/usr/bin/env bash
# Compare vendor SLIM type definitions against stock exports. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK_PROVIDER:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/btfm_slim_codec/abi-probe/." "$OUT/"
printf 'obj-m += slim_abi_probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "slim_stream_unprepare_disconnect_port" && $2 != "slim_stream_unprepare" && $2 != "slim_stream_enable"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT" KCFLAGS="-I$ROOT/drivers/rmnet-ctl/include" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK_PROVIDER" "$OUT/slim_abi_probe.ko" "$OUT/result.json" <<'PY'
import json, subprocess, sys
from pathlib import Path
def exports(path):
    lines = subprocess.check_output(["modprobe", "--show-exports", path], text=True).splitlines()
    return {name: crc for crc, name in (line.split() for line in lines)}
stock, probe = map(exports, sys.argv[1:3])
names = ("slim_stream_unprepare_disconnect_port", "slim_stream_unprepare", "slim_stream_enable")
checks = {n: {"stock_crc": stock[n], "probe_crc": probe[n], "match": stock[n] == probe[n]} for n in names}
Path(sys.argv[3]).write_text(json.dumps({"checks": checks, "device_loaded": False}, indent=2, sort_keys=True) + "\n")
if not all(c["match"] for c in checks.values()):
    raise SystemExit("CRC mismatch")
print("SLIM type probe matches stock. Do not load the probe.")
PY
