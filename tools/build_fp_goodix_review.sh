#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build and comparison. Never load the output.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "534bdb87c4612ef6b7fe5663a10203179181cf3da1ce407b602b5e4fa8e67562  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" "$ROOT/tools/verify_fp_goodix_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" "$ROOT/tools/verify_fp_goodix_providers.py" --stock "$STOCK" \
    --provider-dir "$PROVIDER_DIR" > "$OUT/providers.json"
"$ROOT/tools/run_fp_goodix_host_tests.sh" > "$OUT/host-tests.txt"
cp -r "$ROOT/drivers/fp_goodix" "$OUT/module"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
    --output "$OUT/providers.symvers" --exclude "$STOCK" \
    --provider "zlog_common=$PROVIDER_DIR/zlog_common.ko" \
    --provider "panel_event_notifier=$PROVIDER_DIR/panel_event_notifier.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../drivers/input/fingerprint -fdebug-prefix-map=$OUT/module=../drivers/input/fingerprint" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
candidate="$OUT/module/fp_goodix.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_icnss2_review.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_fp_goodix_kcfi.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_fp_goodix_offline.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
