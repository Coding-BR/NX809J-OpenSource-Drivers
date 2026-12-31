#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline comparison only. The experimental cleanup is unsafe after registration failure.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "3408eb331188a1cc1a4fc6c0eef0bda234eacfcf3e724ca46fa24100464c60ea  $ROOT/drivers/zte_reboot_ext/zte_reboot_ext.c" | sha256sum --check --status
echo "1e5b8e9e91f304236802d52a316570f6649b8f504b58558b28909d48c62d910f  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for pass in 1 2; do
    module="$OUT/build-$pass"
    mkdir "$module"
    cp "$ROOT/drivers/zte_reboot_ext/"{Makefile,zte_reboot_ext.c} "$module/"
    patch --batch --forward -d "$module" -p1 < "$ROOT/references/nx809j-zte-reboot-stock-cleanup/stock-cleanup.patch" > "$module/patch.log"
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
        KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
        KCFLAGS="-fmacro-prefix-map=$module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext -fdebug-prefix-map=$module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext" \
        KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules > "$module/build.log" 2>&1
done
cmp "$OUT/build-1/zte_reboot_ext.ko" "$OUT/build-2/zte_reboot_ext.ko"
candidate="$OUT/build-1/zte_reboot_ext.ko"
for tool in compare_ledtrig_functions compare_module_versions compare_module_metadata compare_module_runtime \
            compare_module_kcfi compare_arm64_function_branches audit_arm64_function_differences; do
    args=()
    if [[ "$tool" == compare_module_runtime ]]; then args=(--codetag-lines --named-bss); fi
    "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$candidate" "${args[@]}" > "$OUT/$tool.json"
done
"$TEST_PYTHON" "$ROOT/tools/test_zte_reboot_ext_emulation.py" --stock "$STOCK" --candidate "$candidate" \
    --candidate-private-size 160 --stock-cleanup > "$OUT/emulation.json"
sha256sum "$candidate" > "$OUT/sha256.txt"
