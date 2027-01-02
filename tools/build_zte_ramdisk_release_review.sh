#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Rebuild an offline diagnostic using the release observed in the stock module.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${BUILD:?}" "${STOCK:?}" "${OUT:?}"
BUILD=$(realpath "$BUILD")
STOCK=$(realpath "$STOCK")
OUT=$(realpath -m "$OUT")
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo "Use a new output path without spaces" >&2; exit 1; }
release=$(modinfo -F vermagic "$STOCK" | cut -d ' ' -f 1)
[[ "$release" =~ ^6\.12\.23[A-Za-z0-9._+~-]*$ ]] || { echo "Unexpected stock release" >&2; exit 1; }
mkdir -p "$OUT/module"
cp -a --reflink=auto "$BUILD/kernel-out" "$OUT/kernel-out"
cp "$BUILD/module/Makefile" "$BUILD/module/zte_ramdisk_reboot.c" "$OUT/module/"
before=$(sha256sum "$OUT/kernel-out/.config" | cut -d ' ' -f 1)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= KERNELRELEASE="$release" prepare > "$OUT/prepare.log" 2>&1
[[ $(cat "$OUT/kernel-out/include/config/kernel.release") == "$release" ]]
[[ $(sha256sum "$OUT/kernel-out/.config" | cut -d ' ' -f 1) == "$before" ]]
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= KERNELRELEASE="$release" M="$OUT/module" \
  KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" \
  KBUILD_EXTRA_SYMBOLS="$BUILD/providers.symvers" -j1 modules > "$OUT/build.log" 2>&1
[[ $(modinfo -F vermagic "$OUT/module/zte_ramdisk_reboot.ko") == "$(modinfo -F vermagic "$STOCK")" ]]
echo "Kbuild release reproduced. Offline diagnostic only."
