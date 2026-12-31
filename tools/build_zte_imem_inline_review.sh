#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline experiment. No signing, loading or device writes.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "a43d410507d184d2527a64ad696f95a8db59f25a4db05561f2032943bec77e97  $ROOT/drivers/zte_imem_info/zte_imem_info.c" | sha256sum --check --status
echo "6a0fff182e40e9676a321e6c55796ed94d382faf3ec1e1999a53e5076ffd3e65  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for pass in 1 2; do
    module="$OUT/build-$pass"
    mkdir "$module"
    cp "$ROOT/drivers/zte_imem_info/"{Makefile,zte_imem_info.c} "$module/"
    patch --batch --forward -d "$module" -p1 < "$ROOT/references/nx809j-zte-imem-inline-review/inline.patch" > "$module/patch.log"
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
        KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
        KCFLAGS="-fmacro-prefix-map=$module=../vendor/qcom/opensource/zte-drivers/zte_imem_info -fdebug-prefix-map=$module=../vendor/qcom/opensource/zte-drivers/zte_imem_info" \
        KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules > "$module/build.log" 2>&1
done
cmp "$OUT/build-1/zte_imem_info.ko" "$OUT/build-2/zte_imem_info.ko"
candidate="$OUT/build-1/zte_imem_info.ko"
for tool in compare_ledtrig_functions compare_module_versions compare_module_metadata compare_module_runtime; do
    args=()
    if [[ "$tool" == compare_module_runtime ]]; then args=(--codetag-lines --named-bss); fi
    "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$candidate" "${args[@]}" > "$OUT/$tool.json"
done
"$TEST_PYTHON" "$ROOT/tools/test_zte_imem_info_emulation.py" --extended --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_imem_info_lifecycle.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/lifecycle.json"
sha256sum "$candidate" > "$OUT/sha256.txt"
