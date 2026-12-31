#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline experiment only. Does not sign or install the module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "073f787c8b8ec0efb7189524c3868d80aa45eb0f2eeb08da72c69d951b422718  $ROOT/drivers/zte_stats_info/zte_stats_info.c" | sha256sum --check --status
echo "42388aac7a9b0b23d1f6cc7766d51bc29ffee70760ae1456f7c75b1e775ab9a5  $ROOT/drivers/zte_stats_info/tests/host_stubs.h" | sha256sum --check --status
echo "ca2f04f9339a2e05aa208ab88d8737004d6ec517684b31fd1014904a2bc70397  $ROOT/drivers/zte_stats_info/tests/host_test.c" | sha256sum --check --status
echo "20f5f60ddbdc5412de08a5ec0a62d34bfe3dd8cebba0cb54cda6ffc7bdb64d96  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for pass in 1 2; do
    module="$OUT/build-$pass"
    mkdir "$module"
    cp -a "$ROOT/drivers/zte_stats_info/." "$module/"
    patch --batch --forward -d "$module" -p1 < "$ROOT/references/nx809j-zte-stats-wide-mask/wide-mask.patch" > "$module/patch.log"
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
        KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
        KCFLAGS="-fmacro-prefix-map=$module=../soc-repo/drivers/vendor/soc/qcom/stats_info -fdebug-prefix-map=$module=../soc-repo/drivers/zte -fdebug-prefix-map=$KERNEL_OUT=../nx809j-kernel-out" \
        KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules > "$module/build.log" 2>&1
done
cmp "$OUT/build-1/zte_stats_info.ko" "$OUT/build-2/zte_stats_info.ko"
candidate="$OUT/build-1/zte_stats_info.ko"
clang -Wall -Wextra -Wno-unused-parameter -fsanitize=address,undefined -fno-omit-frame-pointer \
    "$OUT/build-1/tests/host_test.c" -o "$OUT/host-test"
UBSAN_OPTIONS=halt_on_error=1 "$OUT/host-test" > "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/verify_stats_binary.py" --stock "$STOCK" --candidate "$candidate" --cases 1000 > "$OUT/binary.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_stats_wide_mask.py" --stock "$STOCK" --candidate "$candidate" --output "$OUT/wide-emulation.json" > /dev/null
