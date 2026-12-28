#!/usr/bin/env bash
# Build and compare locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/gh_tlmm_vm_mem_access" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --inferred gh_mem_notifier_register=gh_mem_notifier \
 --inferred gh_mem_notifier_unregister=gh_mem_notifier \
 --inferred gh_rm_get_vm_name=gh_rm_drv --inferred gh_rm_mem_notify=gh_rm_drv \
 --inferred gh_rm_register_notifier=gh_rm_drv --inferred gh_rm_unregister_notifier=gh_rm_drv \
 --inferred ghd_rm_get_vmid=gh_rm_drv --inferred ghd_rm_mem_reclaim=gh_rm_drv \
 --inferred ghd_rm_mem_share=gh_rm_drv --inferred msm_gpio_get_pin_address=pinctrl-msm
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_QTVM_WITH_AVF=1 -DCONFIG_GH_MEM_NOTIFIER=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_GH_ARM64_DRV=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/gh_tlmm_vm_mem_access.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_gh_tlmm_vm_mem_access.py" | tee "$OUT/host-test.txt"
