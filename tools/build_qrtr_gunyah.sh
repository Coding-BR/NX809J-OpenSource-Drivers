#!/usr/bin/env bash
# Build the reconstructed QRTR Gunyah module offline. Never load it here.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qrtr-gunyah-reconstructed" "$OUT/module"
M="$OUT/module"
args=()
for symbol in gh_dbl_tx_register gh_dbl_rx_register gh_dbl_tx_unregister gh_dbl_rx_unregister gh_dbl_send; do
  args+=(--inferred "$symbol=gh_dbl")
done
for symbol in ghd_rm_get_vmid ghd_rm_mem_share ghd_rm_mem_reclaim; do
  args+=(--inferred "$symbol=gh_rm_drv")
done
for symbol in qrtr_endpoint_register qrtr_endpoint_unregister qrtr_endpoint_post qrtr_peek_pkt_size; do
  args+=(--inferred "$symbol=qrtr")
done
args+=(--inferred qcom_scm_assign_mem=qcom-scm)
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/net/qrtr -fdebug-prefix-map=$M=../soc-repo/net/qrtr -fdebug-prefix-map=$KERNEL_OUT=../nx809j-kernel-out -fdebug-prefix-map=$ROOT=../nx809j -I$ROOT/drivers/dmesg_dumper/include -I$KERNEL_SOURCE -DCONFIG_GH_DBL=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QTVM_WITH_AVF=1 -Wno-error=macro-redefined" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/qrtr-gunyah.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/test_qrtr_gunyah.py" | tee "$OUT/host-test.txt"
echo "Built locally. Provider ownership is inferred and requires review."
