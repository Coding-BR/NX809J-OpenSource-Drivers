#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build two diagnostic copies of the current source. Never access the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SOURCE_SYMVERS:?}"
: "${STOCK:?}" "${PREVIOUS_KO:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "Expected a new output directory" >&2; exit 1; }
printf '%s  %s\n' de60dc61364852aa7fad9bab88130d2a0b7a8bd18a375de44cf9285adbecc429 "$SOURCE_SYMVERS" | sha256sum -c -
printf '%s  %s\n' a3778a079e8ed2d5fafd2fe0f7f55b814a4a47cb8c9c091b6a09b55865b26342 "$STOCK" | sha256sum -c -
"$TEST_PYTHON" - "$ROOT" "$KERNEL_OUT" <<'PY'
import hashlib, json, pathlib, sys
root, out = map(pathlib.Path, sys.argv[1:])
plan = json.loads((root / 'references/nx809j-zte-tpd/device-kernel-crc-plan-20270101.json').read_text())
if hashlib.sha256((out / '.config').read_bytes()).hexdigest() != plan['kernel_config_sha256']:
    raise SystemExit('Unexpected kernel configuration')
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for label in first second; do
  m="$OUT/$label/module"
  mkdir -p "$m/include/linux/soc/qcom"
  cp "$ROOT"/drivers/zte_tpd/*.{c,h} "$ROOT/drivers/zte_tpd/Makefile" "$m/"
  cp "$ROOT/drivers/panel_event_notifier/panel_event_notifier.h" "$m/include/linux/soc/qcom/"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$m" KCFLAGS="-fmacro-prefix-map=$m=../soc-repo/drivers/input/touchscreen/zte -fdebug-prefix-map=$m=../soc-repo/drivers/input/touchscreen/zte" \
    KBUILD_EXTRA_SYMBOLS="$SOURCE_SYMVERS" -j"${JOBS:-4}" modules > "$OUT/$label.log" 2>&1
done
cmp "$OUT/first/module/zte_tpd.ko" "$OUT/second/module/zte_tpd.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_zte_tpd_functions.py" --stock "$STOCK" \
  --candidate "$OUT/first/module/zte_tpd.ko" --report-only > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/audit_zte_tpd_report_global_fields_review.py" --stock "$STOCK" \
  --previous "$PREVIOUS_KO" --first "$OUT/first/module/zte_tpd.ko" \
  --second "$OUT/second/module/zte_tpd.ko" --functions "$OUT/functions.json" --output "$OUT/build-audit.json"
