#!/usr/bin/env bash
# Offline QRTR candidate and provider type probe. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original module}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module" "$OUT/probe"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/qrtr_smd/"{Makefile,smd.c,qrtr.h,qcom_glink_vendor.h} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/net/qrtr -DCONFIG_RPMSG_QCOM_GLINK_SMEM_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qrtr-smd.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
printf '{}\n' > "$OUT/symbol-map.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$OUT/symbol-map.json" > "$OUT/runtime-comparison.json"
cp "$ROOT/references/nx809j-qrtr-smd/abi-probe/"{Makefile,qrtr_abi_probe.c} "$OUT/probe/"
cp "$ROOT/drivers/qrtr_smd/"{qrtr.h,qcom_glink_vendor.h} "$OUT/probe/"
# The probe exports these names for CRC generation only. Remove their existing
# entries from the temporary diagnostic table to avoid duplicate-export errors.
awk '$2 !~ /^(qrtr_endpoint_register|qrtr_endpoint_unregister|qrtr_endpoint_post|qrtr_print_wakeup_reason|qcom_glink_is_wakeup)$/' \
 "$SYMVERS" > "$OUT/probe-providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/probe" \
 KBUILD_EXTRA_SYMBOLS="$OUT/probe-providers.symvers" modules 2>&1 | tee "$OUT/probe-build.log"
"$TEST_PYTHON" "$ROOT/tools/compare_qrtr_smd_abi.py" --stock "$STOCK" \
 --symvers "$OUT/probe/Module.symvers" > "$OUT/abi-comparison.json"
for variant in crisp lineage; do
 OUT="$OUT/provider-$variant" bash "$ROOT/tools/build_qrtr_provider_probe.sh" "$variant"
done
"$TEST_PYTHON" "$ROOT/tools/compare_qrtr_provider_probes.py" --stock "$STOCK" \
 --crisp "$OUT/provider-crisp/Module.symvers" --lineage "$OUT/provider-lineage/Module.symvers" > "$OUT/provider-comparison.json"
echo "Offline comparisons generated. Review the provider ABI differences."
