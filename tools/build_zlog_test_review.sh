#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build only. Never load or install the candidate.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${ZTE_MISC_STOCK:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "e595c91cb5ef517c620d362c82eb05bca98cd5726757b9a6cb7cb96a788747e1  $STOCK" | sha256sum --check --status
echo "d3812e4c1f236995669fceda1ad720b6a0b7d1800f7073ebdb8bbeab0125b765  $ZTE_MISC_STOCK" | sha256sum --check --status
mkdir -p "$OUT/drivers/"{zlog_test,zlog_common,zte_misc}
OUT=$(cd "$OUT" && pwd)
M="$OUT/drivers/zlog_test"
cp "$ROOT/drivers/zlog_test/"{Makefile,zlog_test.c} "$M/"
cp "$ROOT/drivers/zlog_common/zlog_common.h" "$OUT/drivers/zlog_common/"
cp "$ROOT/drivers/zte_misc/zte_misc.h" "$OUT/drivers/zte_misc/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
# The diagnostic table omits zte_misc. Use its original export for this
# offline ABI comparison, without treating the reconstructed provider as equal.
"$TEST_PYTHON" - "$ZTE_MISC_STOCK" "$OUT/providers.symvers" <<'PY'
import pathlib
import subprocess
import sys

lines = subprocess.check_output(["modprobe", "--show-exports", sys.argv[1]], text=True).splitlines()
matches = [line.split() for line in lines if line.split()[-1:] == ["zte_misc_register_callback"]]
assert len(matches) == 1 and matches[0][0] == "0xfd820cec"
path = pathlib.Path(sys.argv[2])
assert "zte_misc_register_callback" not in path.read_text()
with path.open("a") as f:
    f.write(f"{matches[0][0]}\tzte_misc_register_callback\tzte_misc\tEXPORT_SYMBOL\t\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/zlog_test.ko"
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$C" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$C" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_zlog_test_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
