#!/usr/bin/env bash
# Build and compare the Qualcomm SPSS loader locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDER_DIR:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom-spss" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "qcom_glink_spss=$PROVIDER_DIR/qcom_glink_spss.ko" \
 --provider "qcom_glink=$PROVIDER_DIR/qcom_glink.ko" \
 --provider "qcom_sysmon=$PROVIDER_DIR/qcom_sysmon.ko" \
 --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko" \
 --inferred qmp_send=qcom_aoss --inferred qmp_get=qcom_aoss \
 --inferred qcom_scm_is_available=qcom-scm \
 --inferred qcom_scm_pas_auth_and_reset=qcom-scm \
 --inferred qcom_scm_pas_shutdown=qcom-scm \
 --inferred qcom_scm_assign_mem=qcom-scm \
 --inferred qcom_mdt_load=mdt_loader
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/remoteproc -I$OUT/module/include -I$KERNEL_SOURCE -I$KERNEL_SOURCE/drivers/remoteproc -include $OUT/module/include/linux/rpmsg/qcom_glink.h -DCONFIG_QCOM_SPSS_MODULE=1 -DCONFIG_QCOM_SCM=1 -DCONFIG_QCOM_MDT_LOADER=1 -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_SYSMON=1 -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_GLINK_SPSS=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qcom_spss.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_qcom_spss.py" | tee "$OUT/host-test.txt"
