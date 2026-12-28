#!/usr/bin/env bash
# Offline build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original btpower.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/btpower/"{Makefile,btpower.c,btpower.h,cnss_utils.h,qcom-pinctrl.h} "$OUT/module/"
: "${PROVIDER_DIR:=$(dirname "$STOCK")}"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "cnss_utils=$PROVIDER_DIR/cnss_utils.ko" \
 --inferred qmp_send=qcom_aoss --inferred qmp_get=qcom_aoss --inferred qmp_put=qcom_aoss \
 --inferred msm_gpio_mpm_wake_set=pinctrl-msm --inferred rfkill_alloc=rfkill \
 --inferred rfkill_init_sw_state=rfkill --inferred rfkill_register=rfkill \
 --inferred rfkill_destroy=rfkill --inferred rfkill_unregister=rfkill
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/bt-kernel/pwr" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/btpower.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
 modprobe --show-exports "$f" | sort > "$OUT/$kind-exports.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-exports.txt
python3 "$ROOT/tools/test_btpower.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --codetag-lines --symbol-map "$ROOT/drivers/btpower/symbol-map.json" \
 --rodata-prefix-bytes 120 --rodata-suffix-bytes 48 > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" -c 'import json,sys; assert json.load(open(sys.argv[1]))["object_normalized_match"]' "$OUT/runtime-comparison.json"
echo "Local version, export, normalized runtime and host checks passed."
