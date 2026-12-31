#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build the stock-behavior GLINK diagnostic using source-generated CRCs. Offline only.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${IPC_KO:?}" "${IPC_REPORT:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
root=$(cd "$(dirname "$0")/.." && pwd)
echo "4a2386caba54cced95195075eb1eef645a0d108d51d6ad8a0ea47af85ddee2ab  $STOCK" | sha256sum --check --status
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-qrtr-source-review/glink-kernel-sources.json"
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
 --provider "qcom_ipc_logging=$IPC_KO=$IPC_REPORT"
python3 - "$root" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
for row in json.loads((root/"references/nx809j-qcom-glink/sources.json").read_text()):
    assert hashlib.sha256((root/row["path"]).read_bytes()).hexdigest()==row["local_sha256"], row["path"]
PY
cp -a "$root/drivers/qcom_glink" "$OUT/module"
# Restore the stock-matching memory handling for diagnostic comparison only.
patch --batch --forward --reverse -d "$OUT/module" -p3 < "$root/references/nx809j-qcom-glink/memshare-range.patch"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/rpmsg -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/rpmsg -fdebug-prefix-map=$OUT/kernel-out=../nx809j-kernel-out -fdebug-prefix-map=$root=../nx809j -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -I$KERNEL_SOURCE/drivers/rpmsg -DCONFIG_IPC_LOGGING=1 -DCONFIG_RPMSG_QCOM_GLINK=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/module-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/report_qcom_glink_stock_review.py" \
 --stock "$STOCK" --candidate "$OUT/module/qcom_glink.ko" --output "$OUT/evidence"
