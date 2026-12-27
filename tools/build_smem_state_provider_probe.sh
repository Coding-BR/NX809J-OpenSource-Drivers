#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build the Linux SMEM provider for offline CRC inspection only. Never load it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
test -n "$KERNEL_SOURCE" && test -n "$KERNEL_OUT" && test -n "$SYMVERS" && test -n "$OUT"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
SOURCE="$ROOT/references/nx809j-smp2p-sleepstate/abi-probe/provider/smem_state.c"
echo "39360f4a65caf991621d7c19438b500cb0bd807d617491bd95fbda9cfb0b3265  $SOURCE" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$SOURCE" "$OUT/smem_state.c"
printf '#include <linux/module.h>\nMODULE_LICENSE("GPL");\n' > "$OUT/license.c"
printf 'obj-m += smem_state_probe.o\nsmem_state_probe-y := smem_state.o license.o\nccflags-y += -DCONFIG_QCOM_SMEM_STATE=1\n' > "$OUT/Makefile"
awk '$2 !~ /^(qcom_smem_state_|devm_qcom_smem_state_)/' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" KBUILD_MODPOST_WARN=1 modules 2>&1 | tee "$OUT/build.log"
echo "Offline provider probe only. Never load this module."
