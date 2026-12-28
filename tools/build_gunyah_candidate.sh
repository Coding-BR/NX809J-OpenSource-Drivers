#!/usr/bin/env bash
# Build and compare the selected Gunyah-related candidate locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
NAME=${1:?Select dmesg_dumper or gh_panic_notifier}
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
args=(--inferred gh_dbl_tx_register=gh_dbl --inferred gh_dbl_rx_register=gh_dbl
 --inferred gh_dbl_tx_unregister=gh_dbl --inferred gh_dbl_rx_unregister=gh_dbl
 --inferred gh_dbl_read_and_clean=gh_dbl --inferred gh_dbl_send=gh_dbl
 --inferred qcom_scm_assign_mem=qcom-scm
 --inferred gunyah_qtvm_register_notifier=gh_rm_drv --inferred gunyah_qtvm_unregister_notifier=gh_rm_drv)
case "$NAME" in
 dmesg_dumper)
  : "${PROVIDERS:?}"
  MAP=drivers/soc/qcom
  args+=(--provider "gh_ctrl=$PROVIDERS/gh_ctrl.ko" --provider "gh_panic_notifier=$PROVIDERS/gh_panic_notifier.ko"
   --inferred msm_minidump_add_region=minidump --inferred msm_minidump_remove_region=minidump)
  ;;
 gh_panic_notifier)
  MAP=drivers/virt/gunyah
  args+=(--inferred gh_poll_vcpu_run=gh_vcpu_mgr --inferred gh_rm_get_vm_name=gh_rm_drv
   --inferred gh_rm_register_notifier=gh_rm_drv --inferred gh_rm_unregister_notifier=gh_rm_drv)
  ;;
 *) echo "Unsupported candidate" >&2; exit 2 ;;
esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$NAME" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/$MAP -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -I$OUT/module/include/linux/gunyah -DCONFIG_GH_DBL=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_GH_PANIC_NOTIFIER=1 -DCONFIG_GH_VCPU_MGR=1 -DCONFIG_QCOM_SECURE_BUFFER=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VM_ALIVE_LOG_DUMPER=1 -DCONFIG_QTVM_WITH_AVF=1 -Wno-shift-count-overflow" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$NAME.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_gunyah_candidates.py" "$NAME" | tee "$OUT/host-test.txt"
