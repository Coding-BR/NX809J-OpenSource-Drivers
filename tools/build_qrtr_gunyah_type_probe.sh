#!/usr/bin/env bash
# Compile declarations to compare CRCs. Never load this probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/qrtr-gunyah-reconstructed/tests/provider_type_probe.c" "$OUT/probe.c"
printf 'obj-m += probe.o\n' > "$OUT/Makefile"
python3 - "$OUT" "$SYMVERS" <<'PY'
from pathlib import Path
import re,sys
p=Path(sys.argv[1])
names=set(re.findall(r"EXPORT_SYMBOL\((\w+)\)",(p/"probe.c").read_text()))
lines=Path(sys.argv[2]).read_text().splitlines()
(p/"providers.symvers").write_text("\n".join(l for l in lines if l.split("\t")[1] not in names)+"\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" \
 KCFLAGS="-I$ROOT/drivers/qrtr-gunyah-reconstructed -I$ROOT/drivers/dmesg_dumper/include -DCONFIG_GH_DBL=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QTVM_WITH_AVF=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/probe.ko" "$OUT/result.json" <<'PY'
import json,subprocess,sys
from pathlib import Path
def versions(flag,path):
    return {n:c for c,n in (line.split() for line in
        subprocess.check_output(["modprobe",flag,path],text=True).splitlines())}
stock=versions("--show-modversions",sys.argv[1])
probe=versions("--show-exports",sys.argv[2])
rows={n:dict(stock=stock.get(n),probe=c,match=stock.get(n)==c) for n,c in sorted(probe.items())}
if len(rows)!=15: raise SystemExit("Unexpected probe exports")
result=dict(symbols=rows,matching=sum(r["match"] for r in rows.values()),
            all_match=all(r["match"] for r in rows.values()),device_loaded=False,
            scope="Public declaration probe. Differences remain for QRTR endpoint and doorbell send types.")
Path(sys.argv[3]).write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print("Type probe recorded. Never load the probe.")
PY
