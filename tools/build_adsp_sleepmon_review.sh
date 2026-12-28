#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build and SMEM type check. Never load either output module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
ALLOW_ABSENT_OWN_EXPORT=1 OUT="$OUT/candidate" "$TEST_PYTHON" "$ROOT/tools/build_qcom_batch.py" adsp_sleepmon
mkdir "$OUT/probe"
cp "$ROOT/references/nx809j-smp2p-sleepstate/abi-probe/"{Makefile,smem_abi_probe.c} "$OUT/probe/"
awk '$2 !~ /^(qcom_smem_alloc|qcom_smem_get|qcom_smem_state_get|qcom_smem_state_update_bits)$/' \
  "$SYMVERS" > "$OUT/probe-providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/probe" \
  KBUILD_EXTRA_SYMBOLS="$OUT/probe-providers.symvers" modules > "$OUT/probe-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_adsp_sleepmon_smem.py" \
  --stock "$STOCK" --probe "$OUT/probe/Module.symvers" --audit "$OUT/candidate/audit.json" > "$OUT/smem-review.json"
"$TEST_PYTHON" "$ROOT/tools/test_adsp_sleepmon_offline.py" \
  --stock "$STOCK" --candidate "$OUT/candidate/module/adsp_sleepmon.ko" > "$OUT/emulation.json"
echo "Offline review complete. Never load the outputs."
