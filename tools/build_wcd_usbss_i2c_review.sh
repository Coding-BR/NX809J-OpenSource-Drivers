#!/usr/bin/env bash
# Offline diagnostic build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "5421b58d26a3548f2bd9d931d8541440a1fb73c67d0f4487f2923833076af61e  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp -r "$ROOT/drivers/wcd-usbss-i2c/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --inferred devm_regmap_qti_debugfs_register=qti-regmap-debugfs
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/wcd-usbss -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/wcd-usbss" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/wcd_usbss_i2c.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_kcfi.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_i2c_offline.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_sequences.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/sequences.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_switch.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/switch.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_probe_prefix.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/probe-prefix.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_probe_lifecycle.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/probe-lifecycle.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_sdam.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/sdam.json"
"$TEST_PYTHON" "$ROOT/tools/test_wcd_usbss_surge.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/surge.json"
