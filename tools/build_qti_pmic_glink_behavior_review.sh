#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile and compare offline. No module is linked, signed or loaded.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
OUT="$OUT/objects" bash "$ROOT/tools/build_qti_pmic_glink_kcfi_review.sh"
module="$OUT/layout"
cp -a "$ROOT/drivers/qti-pmic-glink" "$module"
cp "$ROOT/tools/probe_qti_pmic_glink_layout.c" "$module/layout.c"
printf 'obj-m += layout.o\n' > "$module/Makefile"
make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
  M="$module" KCFLAGS="-fmacro-prefix-map=$module=../soc-repo/drivers/soc/qcom -I$module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_PMIC_GLINK_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -include linux/of.h -Wno-error=macro-redefined" \
  layout.o > "$module/build.log" 2>&1
candidate="$OUT/objects/build-1/qti_pmic_glink.o"
for test in register io; do
    "$TEST_PYTHON" "$ROOT/tools/test_qti_pmic_glink_${test}_arm64.py" \
      --stock "$STOCK" --candidate "$candidate" --layout "$module/layout.o" > "$OUT/$test.json"
done
