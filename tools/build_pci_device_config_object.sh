#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile intermediate objects twice. No module is linked or installed.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
"$TEST_PYTHON" "$ROOT/tools/verify_pci_msm_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for label in first second; do
  dir="$OUT/$label"
  mkdir "$dir"
  cp -r "$ROOT/drivers/pci-msm-drv" "$dir/module"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 HOSTCC=gcc HOSTCXX=g++ \
    'HOSTCFLAGS=-std=gnu11 -Wno-error=discarded-qualifiers' KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$dir/module" \
    KCFLAGS="-fmacro-prefix-map=$dir/module=../soc-repo/drivers/pci/controller -fdebug-prefix-map=$dir/module=../soc-repo/drivers/pci/controller" \
    pci-msm-drv.o > "$dir/build.log" 2>&1
done
"$TEST_PYTHON" "$ROOT/tools/audit_pci_device_config_object.py" --stock "$STOCK" \
  --first "$OUT/first/module/pci-msm-drv.o" --second "$OUT/second/module/pci-msm-drv.o" \
  --config "$KERNEL_OUT/.config" --output "$OUT/report.json"
