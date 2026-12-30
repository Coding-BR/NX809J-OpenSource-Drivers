#!/usr/bin/env bash
# Offline diagnostic only. Import CRCs come from the original module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" - "$STOCK" "$OUT" <<'PY'
import subprocess, sys
from pathlib import Path
stock, out = sys.argv[1:]
lines = subprocess.check_output(["modprobe", "--show-modversions", stock], text=True)
(Path(out) / "diagnostic.symvers").write_text("".join(
    f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
    for crc, name in (line.split() for line in lines.splitlines())))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for variant in targeted-toggle targeted-toggle-map; do
 "$TEST_PYTHON" "$ROOT/tools/prepare_clk_qcom_lineage_probe.py" --module-directory "$OUT/module" --variant "$variant"
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
  KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/diagnostic.symvers" \
  KBUILD_MODPOST_WARN=1 -j4 modules > "$OUT/$variant-build.log" 2>&1
 for spec in "functions:compare_ledtrig_functions.py" "branches:compare_arm64_function_branches.py" \
             "runtime:compare_module_runtime.py"; do
  label=${spec%%:*}; tool=${spec#*:}; extra=()
  [[ "$label" != runtime ]] || extra=(--codetag-lines)
  "$TEST_PYTHON" "$ROOT/tools/$tool" --stock "$STOCK" --candidate "$OUT/module/clk-qcom.ko" "${extra[@]}" > "$OUT/$variant-$label.json"
 done
done
