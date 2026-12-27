#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original qcom-vadc-common.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_vadc_common_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_vadc_common/." "$OUT/module/"
# Remove this module's own exports from the diagnostic provider table.
"$TEST_PYTHON" - "$STOCK" "$SYMVERS" "$OUT/providers.symvers" <<'PY'
import subprocess, sys
stock, source, target = sys.argv[1:]
names = {line.split()[1] for line in subprocess.check_output(
    ["modprobe", "--show-exports", stock], text=True).splitlines()}
with open(source) as src, open(target, "w") as dst:
    for line in src:
        if line.split()[1] not in names:
            dst.write(line)
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/iio/adc -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/iio/adc" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_qcom_vadc_common.py" --stock "$STOCK" \
 --candidate "$OUT/module/qcom-vadc-common.ko" > "$OUT/audit.json"
echo "Offline runtime comparison passed. Review audit.json."
