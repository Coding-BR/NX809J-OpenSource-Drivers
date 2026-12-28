#!/usr/bin/env bash
# Build type-only exports and compare with stock imports. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/linux"
cp "$ROOT/drivers/governor_msm_adreno_tz/"{abi_probe.c,scm_dcvs_declarations.h} "$OUT/"
cp "$ROOT/drivers/governor_msm_adreno_tz/linux/qtee_shmbridge.h" "$OUT/linux/"
printf 'obj-m += abi_probe.o\n' > "$OUT/Makefile"
python3 - "$SYMVERS" "$OUT" <<'PY'
from pathlib import Path
import re,sys
source,out=Path(sys.argv[1]),Path(sys.argv[2])
names=set(re.findall(r'EXPORT_SYMBOL\((\w+)\)',(out/'abi_probe.c').read_text()))
assert len(names)==12
lines=[l for l in source.read_text().splitlines() if len(l.split())<2 or l.split()[1] not in names]
(out/'providers.symvers').write_text("\n".join(lines)+"\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/abi_probe.ko" "$OUT/result.json" <<'PY'
import json,subprocess,sys
from pathlib import Path
def read(flag,path):
    lines=subprocess.check_output(["modprobe",flag,path],text=True).splitlines()
    return {name:crc for crc,name in (line.split() for line in lines)}
stock,probe=read("--show-modversions",sys.argv[1]),read("--show-exports",sys.argv[2])
checks={name:{"stock_crc":stock.get(name),"probe_crc":crc,"match":stock.get(name)==crc}
        for name,crc in sorted(probe.items())}
Path(sys.argv[3]).write_text(json.dumps({"checks":checks,"device_loaded":False},indent=2,sort_keys=True)+"\n")
if len(checks)!=12 or not all(c["match"] for c in checks.values()):
    raise SystemExit("CRC mismatch")
print("All 12 type probe CRCs match stock. Do not load the probe.")
PY
