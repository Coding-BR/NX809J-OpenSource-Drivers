#!/usr/bin/env bash
# Build and compare CoreSight TPDM locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/coresight-tpdm" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "coresight=$PROVIDERS/coresight.ko" \
 --provider "coresight-csr=$PROVIDERS/coresight-csr.ko" --inferred qcom_scm_get_sec_dump_state=qcom-scm
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight -I$OUT/module -I$OUT/module/include -I$KERNEL_SOURCE -include $OUT/module/include/linux/coresight.h -include $OUT/module/include/linux/firmware/qcom/qcom_scm.h -DCONFIG_CORESIGHT=1 -DCONFIG_CORESIGHT_TPDM=1 -DCONFIG_CORESIGHT_CSR=1 -DCONFIG_QCOM_SCM=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/coresight-tpdm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_coresight_tpdm.py" | tee "$OUT/host-test.txt"
