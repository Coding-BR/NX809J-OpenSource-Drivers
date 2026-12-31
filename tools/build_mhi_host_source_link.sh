#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build and compare MHI entirely offline. No device access or module loading.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${IPC_KO:?}" "${IPC_REPORT:?}"
: "${OUT:?}" "${TEST_PYTHON:=python3}"
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
"$TEST_PYTHON" - "$root" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
manifest=json.loads((root/"references/nx809j-mhi-host-review/sources.json").read_text())
for name,row in manifest["files"].items():
    assert hashlib.sha256((root/"drivers/mhi-host-review"/name).read_bytes()).hexdigest()==row["local_sha256"], name
PY
"$TEST_PYTHON" "$root/tools/verify_pci_msm_sources.py"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-mhi-host-review/kernel-sources.json"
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
cp -a "$root/drivers/pci-msm-drv" "$OUT/pci"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/pci" -j1 pci-msm-drv.o > "$OUT/pci-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/prepare_mhi_host_source_link.py" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" --manifest "$manifest" \
 --stock-dir "$STOCK_DIR" --pci-object "$OUT/pci/pci-msm.o" \
 --ipc-ko "$IPC_KO" --ipc-report "$IPC_REPORT" \
 --output "$OUT/providers.symvers" --report "$OUT/source-providers.json"
cp -a "$root/drivers/mhi-host-review" "$OUT/module"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module/host" \
 KCFLAGS="-include $OUT/module/include/linux/mhi.h -I$OUT/module/include -I$OUT/module/host -fmacro-prefix-map=$OUT/module=../soc-repo/drivers/bus/mhi -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/bus/mhi -fdebug-prefix-map=$OUT/kernel-out=../nx809j-kernel-out -fdebug-prefix-map=$root=../nx809j -DCONFIG_IPC_LOGGING=1 -DCONFIG_MHI_BUS_MISC=1 -DCONFIG_MHI_BUS=1 -DCONFIG_PCI_MSM=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" -j1 modules > "$OUT/module-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/report_mhi_host_source_link.py" \
 --stock "$STOCK_DIR/mhi.ko" --candidate "$OUT/module/host/mhi.ko" \
 --sources "$OUT/source-providers.json" --output "$OUT/evidence"
