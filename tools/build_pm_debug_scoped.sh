#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile a scoped object only. No module is linked or loaded.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "2620130a995694eeeeab1cb91fe21e7f9c5c54ed38941346bcf6ee04676232a6  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -r "$ROOT/drivers/pm_debug/scoped" "$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../drivers/pm_debug -fdebug-prefix-map=$OUT/module=../drivers/pm_debug" \
    pm_debug_scoped.o 2>&1 | tee "$OUT/build.log"
candidate="$OUT/module/pm_debug_scoped.o"
"$TEST_PYTHON" "$ROOT/tools/compare_pm_debug_scoped.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_pm_debug_scoped.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
