#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline initialization review. This candidate still cannot be safely unloaded.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${PROVIDERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "e595c91cb5ef517c620d362c82eb05bca98cd5726757b9a6cb7cb96a788747e1  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
for n in 1 2; do
  D="$OUT/build-$n/drivers"
  mkdir -p "$D/"{zlog_test,zlog_common,zte_misc}
  M="$D/zlog_test"
  cp "$ROOT/variants/zlog-test-init-review/"{Makefile,zlog_test.c} "$M/"
  cp "$ROOT/drivers/zlog_common/zlog_common.h" "$D/zlog_common/"
  cp "$ROOT/drivers/zte_misc/zte_misc.h" "$D/zte_misc/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
    KBUILD_EXTRA_SYMBOLS="$PROVIDERS" modules > "$OUT/build-$n.log" 2>&1
done
C="$OUT/build-1/drivers/zlog_test/zlog_test.ko"
cmp "$C" "$OUT/build-2/drivers/zlog_test/zlog_test.ko"
"$TEST_PYTHON" "$ROOT/tools/test_zlog_test_init.py" --stock "$STOCK" --candidate "$C" > "$OUT/init.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$C" > "$OUT/versions.json" || [[ $? == 1 ]]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
sha256sum "$C"
echo "Offline only. Successful unload remains unresolved."
