#!/usr/bin/env bash
# Build a partial candidate and report differences locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${PROVIDER_DIR:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/zte_reboot_ext/"{Makefile,zte_reboot_ext.c} "$OUT/module/"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qcom_q6v5=$PROVIDER_DIR/qcom_q6v5.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/zte_reboot_ext.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
cc -std=gnu11 -Wall -Wno-unused-parameter -Wno-format-truncation -fsanitize=undefined \
 -DZTE_REBOOT_EXT_HOST_TEST "$ROOT/drivers/zte_reboot_ext/tests/host_test.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/test_zte_reboot_ext_emulation.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
