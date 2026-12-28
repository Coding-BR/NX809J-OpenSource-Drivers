#!/usr/bin/env bash
# Offline only. No device access or module loading.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}" "${STOCK:?Set stock module}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT"/{probe,module}
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/tools/probe_msm_show_resume_irq_abi.c" "$OUT/probe/srcu_probe.c"
printf 'obj-m += srcu_probe.o\nccflags-y += -I$(srctree)/drivers/android\n' > "$OUT/probe/Makefile"
"$TEST_PYTHON" - "$SYMVERS" "$OUT/probe-input.symvers" <<'PY'
from pathlib import Path
import sys
src, dst = map(Path, sys.argv[1:])
dst.write_text("".join(line for line in src.read_text().splitlines(keepends=True)
                       if len(line.split()) < 2 or line.split()[1] not in ("system_wq", "tracepoint_srcu")))
PY
build() {
 make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  M="$1" KBUILD_EXTRA_SYMBOLS="$2" "${@:3}"
}
build "$OUT/probe" "$OUT/probe-input.symvers" modules > "$OUT/probe-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_msm_show_resume_irq_abi.py" \
 --object "$OUT/probe/srcu_probe.o" --probe-symvers "$OUT/probe/Module.symvers" \
 --input-symvers "$SYMVERS" > "$OUT/abi-probe.json"
cp "$SYMVERS" "$OUT/diagnostic.symvers"
if ! awk '$2=="tracepoint_srcu" {found=1} END {exit !found}' "$SYMVERS"; then
 awk '$2=="tracepoint_srcu" {print $1 "\t" $2 "\tvmlinux\t" $4 "\t"}' \
  "$OUT/probe/Module.symvers" >> "$OUT/diagnostic.symvers"
fi
cp "$ROOT/drivers/msm_show_resume_irq/"{Makefile,*.c} "$OUT/module/"
build "$OUT/module" "$OUT/diagnostic.symvers" \
 "KCFLAGS=-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/irqchip -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/irqchip" \
 modules > "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/msm_show_resume_irq.ko"
"$TEST_PYTHON" "$ROOT/tools/test_msm_show_resume_irq.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_msm_show_resume_irq_lifecycle.py" --candidate "$CANDIDATE" > "$OUT/lifecycle.json"
for tool in compare_all_function_symbols compare_module_versions compare_module_runtime; do
 rc=0
 "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/$tool.json" || rc=$?
 [[ "$rc" -le 1 ]] || exit "$rc"
done
"$TEST_PYTHON" "$ROOT/tools/audit_msm_show_resume_irq.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --report-dir "$OUT" > "$OUT/trial.json"
echo "Offline review: $OUT"
