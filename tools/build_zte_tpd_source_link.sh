#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Link two diagnostic copies with source-verified CRCs. Never installs or signs.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${REFERENCE_CANDIDATE:?}" "${SYMVERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "Expected a new output directory" >&2; exit 1; }
"$TEST_PYTHON" - "$ROOT" "$KERNEL_OUT" <<'PY'
import hashlib,json,pathlib,sys
root,kernel=map(pathlib.Path,sys.argv[1:])
plan=json.loads((root/"references/nx809j-zte-tpd/device-kernel-crc-plan-20270101.json").read_text())
if hashlib.sha256((kernel/".config").read_bytes()).hexdigest()!=plan["kernel_config_sha256"]:
    raise SystemExit("Unexpected kernel configuration")
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" "$ROOT/tools/prepare_zte_tpd_source_symvers.py" --candidate "$REFERENCE_CANDIDATE" \
  --diagnostic "$SYMVERS" --output "$OUT/source.symvers" --report "$OUT/table-report.json"
for label in first second; do
  mkdir -p "$OUT/$label/module/include/linux/soc/qcom"
  module="$OUT/$label/module"
  cp "$ROOT/drivers/zte_tpd/"*.{c,h} "$ROOT/drivers/zte_tpd/Makefile" "$module/"
  cp "$ROOT/drivers/panel_event_notifier/panel_event_notifier.h" "$module/include/linux/soc/qcom/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$module" KCFLAGS="-fmacro-prefix-map=$module=../soc-repo/drivers/input/touchscreen/zte -fdebug-prefix-map=$module=../soc-repo/drivers/input/touchscreen/zte" \
    KBUILD_EXTRA_SYMBOLS="$OUT/source.symvers" -j"${JOBS:-4}" modules > "$OUT/$label/build.log" 2>&1
done
cmp "$OUT/first/module/zte_tpd.ko" "$OUT/second/module/zte_tpd.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_zte_tpd_functions.py" --stock "$STOCK" \
  --candidate "$OUT/first/module/zte_tpd.ko" --report-only > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/audit_zte_tpd_link_repro.py" \
  --first "$OUT/first/module/zte_tpd.ko" --second "$OUT/second/module/zte_tpd.ko" \
  --reference "$REFERENCE_CANDIDATE" --stock "$STOCK" --functions "$OUT/functions.json" \
  --table-report "$OUT/table-report.json" --output "$OUT/repro.json"
echo "Two identical diagnostic links. Physical validation remains pending."
