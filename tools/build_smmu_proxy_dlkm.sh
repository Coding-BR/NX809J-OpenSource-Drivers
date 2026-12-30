#!/usr/bin/env bash
# Build the PVM SMMU proxy locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to the original smmu_proxy_dlkm.ko}"
: "${SMCINVOKE_PROVIDER:?Set SMCINVOKE_PROVIDER to the original smcinvoke_dlkm.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/smmu_proxy_dlkm" "$OUT/module"
inferred=()
providers=()
if [[ -n "${STOCK_VENDOR_BOOT:-}" ]]; then
 : "${STOCK_VENDOR_BOOT_MANIFEST:?Set the NX809J vendor_boot manifest}"
 : "${SPECIFIC_SOURCE_VERIFIED:?Set the SM8850 vendor provider report}"
 python3 "$ROOT/tools/verify_smmu_stock_providers.py" --stock "$STOCK" \
  --vendor-boot "$STOCK_VENDOR_BOOT" --manifest "$STOCK_VENDOR_BOOT_MANIFEST" \
  --source-report "$SPECIFIC_SOURCE_VERIFIED" --output "$OUT/stock-provider-ownership.json"
 cmp "$ROOT/validation/smmu-stock-provider-ownership.json" "$OUT/stock-provider-ownership.json"
 for name in gh_msgq mem_buf_dev qcom_dma_heaps; do
  providers+=(--provider "$name=$STOCK_VENDOR_BOOT/$name.ko")
 done
else
for symbol in mem_buf_dma_buf_get_memparcel_hdl mem_buf_dma_buf_exclusive_owner \
 mem_buf_lend mem_buf_dma_buf_set_destructor; do
 inferred+=(--inferred "$symbol=mem_buf_dev")
done
for symbol in gh_msgq_send gh_msgq_recv gh_msgq_register gh_msgq_unregister; do
 inferred+=(--inferred "$symbol=gh_msgq")
done
inferred+=(--inferred qti_smmu_proxy_register_callbacks=qcom_dma_heaps)
fi
source_args=()
if [[ -n "${SOURCE_VERIFIED:-}" ]]; then
 source_args+=(--source-verified "$SOURCE_VERIFIED")
fi
if [[ -n "${GENERIC_SOURCE_VERIFIED:-}" ]]; then
 source_args+=(--source-verified "$GENERIC_SOURCE_VERIFIED")
fi
if [[ -n "${SPECIFIC_SOURCE_VERIFIED:-}" ]]; then
 source_args+=(--source-verified "$SPECIFIC_SOURCE_VERIFIED")
fi
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "smcinvoke_dlkm=$SMCINVOKE_PROVIDER" "${providers[@]}" "${inferred[@]}" "${source_args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel -DCONFIG_QTI_SMMU_PROXY=1 -DCONFIG_QCOM_MEM_BUF=1 -DCONFIG_GH_MSGQ=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/smmu_proxy_dlkm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
for kind in modversions exports; do
 for which in stock candidate; do
  path="$STOCK"; [[ $which != candidate ]] || path="$CANDIDATE"
  modprobe "--show-$kind" "$path" | sort > "$OUT/$which-$kind.txt"
 done
 diff -u "$OUT/stock-$kind.txt" "$OUT/candidate-$kind.txt"
done
"$TEST_PYTHON" - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json,subprocess,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
deps=lambda p:set(filter(None,subprocess.check_output(["modinfo","-F","depends",p],text=True).strip().split(",")))
assert deps(sys.argv[2])==deps(sys.argv[3])
PY
python3 "$ROOT/tools/test_smmu_proxy_dlkm.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed. Device acceptance and behavior remain untested."
