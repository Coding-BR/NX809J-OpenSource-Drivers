#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Adapt the pinned Goodix reconstruction to the ZTE module name for offline comparison.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *' '*|*'('*|*')'*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
echo "4ad15396f5c4fa1f6153dbb6e469476a9ec437daee186498dce94bc28f7d8675  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" "$ROOT/tools/verify_fp_goodix_sources.py"
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for run in first second; do
  D="$OUT/$run"
  mkdir "$D"
  "$TEST_PYTHON" - "$ROOT" "$D" <<'PY'
from pathlib import Path
import sys
root, out = map(Path, sys.argv[1:])
for name in ("fp_goodix_core.c", "fp_goodix_netlink.c", "fp_goodix_platform.c",
             "fp_goodix_internal.h", "panel_event_notifier.h"):
    data = (root / "drivers/fp_goodix" / name).read_bytes()
    (out / name).write_bytes(data.replace(b'"fp_goodix:', b'"zte_fingerprint:'))
(out / "Makefile").write_text(
    "obj-m += zte_fingerprint.o\n"
    "zte_fingerprint-y := fp_goodix_core.o fp_goodix_netlink.o fp_goodix_platform.o\n"
    "ccflags-y += -DCONFIG_QCOM_PANEL_EVENT_NOTIFIER=1\n")
PY
  make -s -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
    KBUILD_NOCMDDEP=1 M="$D" \
    KCFLAGS="-fmacro-prefix-map=$D=/nx809j/fingerprint -fdebug-prefix-map=$D=/nx809j/fingerprint" \
    zte_fingerprint.o >"$D/build.log" 2>&1
  for tool in compare_ledtrig_functions compare_fp_goodix_kcfi compare_module_runtime test_fp_goodix_offline test_zte_fingerprint_open_emulation; do
    "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$D/zte_fingerprint.o" >"$D/$tool.json"
  done
done
"$TEST_PYTHON" "$ROOT/tools/report_zte_fingerprint_source_probe.py" \
  --builds "$OUT" --stock "$STOCK" >"$OUT/report.json"
