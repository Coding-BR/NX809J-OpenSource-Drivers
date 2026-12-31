#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline experiments only. Never installs or signs a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "ddc06da166e7f903122b809014546592dd099b58db4c043bbd76797df857b35a  $ROOT/drivers/qpace-drv/qpace.c" | sha256sum --check --status
echo "fc7cb7e75899d1a3d8c405b46c6b6eeda29042ccf2947a1b9209377bf2a6f2fe  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK"
for variant in no-extra-barrier explicit-retry split-submit; do
    for pass in 1 2; do
        module="$OUT/$variant-$pass"
        mkdir "$module"
        cp "$ROOT/drivers/qpace-drv/"{Makefile,qpace.c,qpace.h,qpace-constants.h,qpace-reg-accessors.h} "$module/"
        patch --batch --forward -d "$module" -p1 < "$ROOT/references/nx809j-qpace-urgent-review/$variant.patch" > "$module/patch.log"
        make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
            M="$module" KCFLAGS="-fmacro-prefix-map=$module=../vendor/qcom/opensource/qpace -fdebug-prefix-map=$module=../vendor/qcom/opensource/qpace" \
            KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$module/build.log" 2>&1
    done
    cmp "$OUT/$variant-1/qpace_drv.ko" "$OUT/$variant-2/qpace_drv.ko"
    candidate="$OUT/$variant-1/qpace_drv.ko"
    report="$OUT/$variant"
    mkdir "$report"
    for tool in compare_module_versions compare_module_metadata compare_all_function_symbols compare_module_runtime \
                test_qpace_offline test_qpace_platform test_qpace_urgent_ordering audit_qpace_urgent_barriers; do
        args=()
        if [[ "$tool" == compare_module_runtime ]]; then args=(--codetag-lines --named-bss); fi
        "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$candidate" "${args[@]}" \
            > "$report/$tool.json" || { [[ "$tool" == compare_all_function_symbols && $? == 1 ]] || exit 1; }
    done
    sha256sum "$candidate" > "$report/sha256.txt"
done
