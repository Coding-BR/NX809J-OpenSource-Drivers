#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. PROVIDERS must contain the checked source exports and module_layout.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${PROVIDERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "7574edbb00eb8bf3fa812a950796e5acd3b266661ebb5c0dab320e370de4d101  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
for n in 1 2; do
  M="$OUT/module-$n"
  mkdir "$M"
  cp "$ROOT/variants/awp1921-worker-review/"{Makefile,awp1921.c} "$M/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
    KBUILD_EXTRA_SYMBOLS="$PROVIDERS" modules > "$OUT/build-$n.log" 2>&1
done
C="$OUT/module-1/awp1921.ko"
cmp "$C" "$OUT/module-2/awp1921.ko"
for script in compare_module_versions compare_awp1921_kcfi compare_module_metadata; do
  "$TEST_PYTHON" "$ROOT/tools/$script.py" --stock "$STOCK" --candidate "$C" > "$OUT/$script.json"
done
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$C" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_awp1921_worker_lifecycle.py" --stock "$STOCK" --candidate "$C" > "$OUT/lifecycle.json"
"$TEST_PYTHON" "$ROOT/tools/test_awp1921_emulation.py" --worker-no-self-cancel --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_awp1921_logs.py" --worker-no-self-cancel --stock "$STOCK" --candidate "$C" > "$OUT/logs.json"
sha256sum "$C"
echo "Offline reports only. This variant is not approved for installation."
