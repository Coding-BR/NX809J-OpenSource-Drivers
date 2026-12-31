#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Source-linked QRTR MHI review. The QRTR provider is an unsafe unload diagnostic.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${MHI_KO:?}" "${MHI_REPORT:?}"
: "${QRTR_KO:?}" "${QRTR_REPORT:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-qrtr-mhi/source-link-kernel.json"
mapfile -t targets < <(python3 - "$KERNEL_SOURCE" "$manifest" <<'PY'
import hashlib,json,sys
from pathlib import Path
kernel,manifest=map(Path,sys.argv[1:])
for source,row in json.loads(manifest.read_text()).items():
    assert hashlib.sha256((kernel/source).read_bytes()).hexdigest()==row["sha256"], source
    print(Path(source).with_suffix(".o"))
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-2}" "${targets[@]}" > "$OUT/kernel-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/prepare_qrtr_gunyah_source_link.py" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" --manifest "$manifest" \
 --stock "$STOCK_DIR/qrtr-mhi.ko" --output "$OUT/providers.symvers" --report "$OUT/source-providers.json" \
 --provider "mhi=$MHI_KO=$MHI_REPORT" --provider "qrtr=$QRTR_KO=$QRTR_REPORT"
"$TEST_PYTHON" - "$root" <<'PYVERIFY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
manifest=json.loads((root/"references/nx809j-qrtr-mhi/source-link-local.json").read_text())
for name,expected in manifest.items():
    path=(root/"drivers/mhi-host-review/include/linux/mhi.h" if name=="mhi-header"
          else root/"drivers/qrtr-mhi"/name)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==expected, name
PYVERIFY
cp -a "$root/drivers/qrtr-mhi" "$OUT/module"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-include $root/drivers/mhi-host-review/include/linux/mhi.h -fmacro-prefix-map=$OUT/module=../soc-repo/net/qrtr -fdebug-prefix-map=$OUT/module=../soc-repo/net/qrtr -fdebug-prefix-map=$OUT/kernel-out=../nx809j-kernel-out -fdebug-prefix-map=$root=../nx809j" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" -j1 modules > "$OUT/module-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/test_qrtr_mhi_emulation.py" --stock "$STOCK_DIR/qrtr-mhi.ko" \
 --candidate "$OUT/module/qrtr-mhi.ko" > "$OUT/emulation.json"
"$TEST_PYTHON" "$root/tools/report_qrtr_mhi_source_link.py" --stock "$STOCK_DIR/qrtr-mhi.ko" \
 --candidate "$OUT/module/qrtr-mhi.ko" --sources "$OUT/source-providers.json" \
 --emulation "$OUT/emulation.json" --output "$OUT/evidence"
