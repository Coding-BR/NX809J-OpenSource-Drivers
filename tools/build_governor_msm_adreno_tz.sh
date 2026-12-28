#!/usr/bin/env bash
# Offline build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original governor_msm_adreno_tz.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/governor_msm_adreno_tz/"{Makefile,governor_msm_adreno_tz.c,msm_adreno_devfreq.h,scm_dcvs_declarations.h} "$OUT/module/"
cp -R "$ROOT/drivers/governor_msm_adreno_tz/linux" "$OUT/module/"
# Provider ownership is inferred from the stock dependency metadata.
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" \
 --inferred qcom_scm_io_reset=qcom-scm --inferred qcom_scm_dcvs_core_available=qcom-scm \
 --inferred qcom_scm_dcvs_ca_available=qcom-scm --inferred qcom_scm_dcvs_reset=qcom-scm \
 --inferred qcom_scm_dcvs_init_v2=qcom-scm --inferred qcom_scm_dcvs_init_ca_v2=qcom-scm \
 --inferred qcom_scm_dcvs_update=qcom-scm --inferred qcom_scm_dcvs_update_v2=qcom-scm \
 --inferred qcom_scm_dcvs_update_ca_v2=qcom-scm --inferred qtee_shmbridge_is_enabled=qcom-scm \
 --inferred qtee_shmbridge_allocate_shm=qcom-scm --inferred qtee_shmbridge_free_shm=qcom-scm
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/devfreq" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/governor_msm_adreno_tz.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
 modprobe --show-exports "$f" | sort > "$OUT/$kind-exports.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-exports.txt
python3 "$ROOT/tools/test_governor_msm_adreno_tz.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" -c 'import json,sys; assert json.load(open(sys.argv[1]))["object_normalized_match"]' "$OUT/runtime-comparison.json"
echo "Local version, normalized runtime and host checks passed."
