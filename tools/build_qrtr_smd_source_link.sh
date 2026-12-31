#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build QRTR SMD with source-built provider CRCs. Offline only.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${QRTR_KO:?}" "${QRTR_REPORT:?}"
: "${GLINK_KO:?}" "${GLINK_REPORT:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-qrtr-source-review/smd-kernel-sources.json"
mapfile -t targets < <(python3 - "$KERNEL_SOURCE" "$manifest" <<'PY'
import hashlib,json,sys
from pathlib import Path
kernel,manifest=map(Path,sys.argv[1:])
for source,row in json.loads(manifest.read_text()).items():
    assert hashlib.sha256((kernel/source).read_bytes()).hexdigest()==row['sha256'], source
    print(Path(source).with_suffix('.o'))
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "${targets[@]}" > "$OUT/kernel-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/prepare_qrtr_gunyah_source_link.py" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" --manifest "$manifest" \
 --stock "$STOCK" --output "$OUT/providers.symvers" --report "$OUT/source-providers.json" \
 --provider "qrtr=$QRTR_KO=$QRTR_REPORT" --provider "qcom_glink=$GLINK_KO=$GLINK_REPORT"
python3 - "$root" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
manifest=json.loads((root/"references/nx809j-qrtr-source-review/smd-local-sources.json").read_text())
for name,expected in manifest.items():
    assert hashlib.sha256((root/"drivers/qrtr_smd"/name).read_bytes()).hexdigest()==expected, name
PY
mkdir "$OUT/module"
cp "$root/drivers/qrtr_smd/"{Makefile,smd.c,qrtr.h,qcom_glink_vendor.h} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/net/qrtr -fdebug-prefix-map=$OUT/module=../soc-repo/net/qrtr -fdebug-prefix-map=$OUT/kernel-out=../nx809j-kernel-out -fdebug-prefix-map=$root=../nx809j -DCONFIG_RPMSG_QCOM_GLINK_SMEM_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/module-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/report_qrtr_smd_source_link.py" \
 --stock "$STOCK" --candidate "$OUT/module/qrtr-smd.ko" \
 --sources "$OUT/source-providers.json" --output "$OUT/evidence"
