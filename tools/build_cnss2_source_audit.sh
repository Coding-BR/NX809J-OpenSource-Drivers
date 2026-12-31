#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline CNSS2 build with explicit source-backed and stock-only imports.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${MHI_KO:?}" "${MHI_REPORT:?}"
: "${PCI_OBJECT:?}" "${PCI_EXPORT_OBJECT:?}" "${IPC_KO:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
"$TEST_PYTHON" "$root/tools/verify_cnss2_sources.py"
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-cnss2-source-audit/kernel-objects.json"
mapfile -t targets < <("$TEST_PYTHON" - "$KERNEL_SOURCE" "$manifest" <<'PY'
import hashlib,json,sys
from pathlib import Path
kernel,manifest=map(Path,sys.argv[1:])
for obj,row in json.loads(manifest.read_text()).items():
    for src,entry in [(row["source"],row), *row.get("included_sources",{}).items()]:
        assert hashlib.sha256((kernel/src).read_bytes()).hexdigest()==entry["sha256"],src
    print(obj)
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-4}" "${targets[@]}" > "$OUT/kernel-build.log" 2>&1
providers=()
if [[ -n "${PROVIDER_BUILDS:-}" ]]; then
    for name in qcom_ramdump memory_dump_v2 minidump smem cnss_utils cnss_prealloc \
      cnss_plat_ipc_qmi_svc pinctrl-msm cmd-db qcom_aoss wlan_firmware_service qmi_helpers; do
        providers+=(--verified-provider "$name=$PROVIDER_BUILDS/$name/module/$name.ko=$PROVIDER_BUILDS/$name/report.json")
    done
fi
"$TEST_PYTHON" "$root/tools/prepare_cnss2_source_audit.py" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" --manifest "$manifest" \
 --stock-dir "$STOCK_DIR" --mhi "$MHI_KO" --mhi-report "$MHI_REPORT" \
 --pci-object "$PCI_OBJECT" --pci-export-object "$PCI_EXPORT_OBJECT" --ipc "$IPC_KO" \
 --output "$OUT/providers.symvers" --report "$OUT/providers.json" "${providers[@]}"
for run in a b; do
    dir="$OUT/build-$run"
    mkdir "$dir"
    cp -a "$root/drivers/cnss2" "$dir/module"
    make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
     KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
     CONFIG_DEBUG_INFO_BTF_MODULES= M="$dir/module" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
     KCFLAGS="-fmacro-prefix-map=$dir/module=../vendor/qcom/opensource/wlan/platform/cnss2 -fdebug-prefix-map=$dir/module=../vendor/qcom/opensource/wlan/platform/cnss2 -fdebug-prefix-map=$OUT/kernel-out=../nx809j-kernel-out -fdebug-prefix-map=$root=../nx809j" \
     modules > "$dir/build.log" 2>&1
    ko="$dir/module/cnss2.ko"
    "$TEST_PYTHON" "$root/tools/compare_module_versions.py" --stock "$STOCK_DIR/cnss2.ko" --candidate "$ko" > "$dir/versions.json"
    "$TEST_PYTHON" "$root/tools/compare_cnss2_functions.py" --stock "$STOCK_DIR/cnss2.ko" --candidate "$ko" --report-only > "$dir/functions.json"
    "$TEST_PYTHON" "$root/tools/compare_icnss2_review.py" --stock "$STOCK_DIR/cnss2.ko" --candidate "$ko" > "$dir/raw-functions.json"
    "$TEST_PYTHON" "$root/tools/compare_cnss2_runtime.py" --stock "$STOCK_DIR/cnss2.ko" --candidate "$ko" > "$dir/runtime.json"
    "$TEST_PYTHON" "$root/tools/compare_module_metadata.py" --stock "$STOCK_DIR/cnss2.ko" --candidate "$ko" > "$dir/metadata.json"
done
cmp "$OUT/build-a/module/cnss2.ko" "$OUT/build-b/module/cnss2.ko"
"$TEST_PYTHON" - "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
out=Path(sys.argv[1])
for run in ("build-a","build-b"):
    p=out/run
    v=json.loads((p/"versions.json").read_text())
    for kind in ("imports","exports"):
        assert not any(v[kind][k] for k in ("stock_only","candidate_only","crc_differences")),kind
    f=json.loads((p/"functions.json").read_text())
    assert not f["stock_only"] and not f["candidate_only"]
    assert json.loads((p/"runtime.json").read_text())["match"]
    m=json.loads((p/"metadata.json").read_text())["metadata"]
    assert all(r["match"] for k,r in m.items() if k!="depends")
    assert sorted(m["depends"]["stock"][0].split(","))==sorted(m["depends"]["candidate"][0].split(","))
ko=out/"build-a/module/cnss2.ko"
print("Two identical offline builds",hashlib.sha256(ko.read_bytes()).hexdigest())
PY
