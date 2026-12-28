#!/usr/bin/env bash
# Compile type-only probe exports for CRC comparison. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${OUT:?Set OUT to a new directory}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/tz_log_dlkm/qcom_scm_vendor.h" "$OUT/"
python3 - "$OUT" "$SYMVERS" <<'PY'
from pathlib import Path
import re,sys
out=Path(sys.argv[1]); source=Path(sys.argv[2])
header=(out/"qcom_scm_vendor.h").read_text()
decls=re.findall(r"extern (int (qcom_scm_\w+)\([^;]*?\));",header)
if len(decls)!=7: raise SystemExit("Expected seven SCM declarations")
lines=['#include <linux/module.h>','#include <linux/types.h>','#include "qcom_scm_vendor.h"']
for proto,name in decls:
 lines += [proto+' { return -ENOSYS; }','EXPORT_SYMBOL('+name+');']
lines += ['MODULE_LICENSE("GPL");']
(out/"tzlog_abi_probe.c").write_text("\n".join(lines)+"\n")
(out/"Makefile").write_text("obj-m += tzlog_abi_probe.o\n")
names={name for _,name in decls}
(out/"providers.symvers").write_text("\n".join(line for line in source.read_text().splitlines()
 if len(line.split())<2 or line.split()[1] not in names)+"\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
echo "Type probe built locally. Do not load it."
