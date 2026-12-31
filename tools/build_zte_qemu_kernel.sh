#!/usr/bin/env bash
# Build a generic ARM64 test kernel in a new local directory. No device access.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the kernel source tree}"
: "${OUT:?Set OUT to a new local directory}"
[[ ! -e "$OUT" ]] || { echo 'OUT must not exist' >&2; exit 1; }
mkdir -p "$OUT/kernel-build"
OUT=$(cd "$OUT" && pwd)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-build" ARCH=arm64 LLVM=1 tinyconfig
"$KERNEL_SOURCE/scripts/config" --file "$OUT/kernel-build/.config" \
  -e 64BIT -e BLOCK -e MODULES -e MODULE_UNLOAD -d MODVERSIONS -d MODULE_SIG -d KASAN -d CFI_CLANG \
  -e PRINTK -e BUG -e MULTIUSER -e COREDUMP -e BINFMT_ELF -e BINFMT_SCRIPT -e BLK_DEV_INITRD \
  -e RD_GZIP -e SYSFS -e PROC_FS -e DEVTMPFS -e DEVTMPFS_MOUNT -e TTY \
  -e SERIAL_AMBA_PL011 -e SERIAL_AMBA_PL011_CONSOLE -e OF -e GPIOLIB -e OF_GPIO \
  -e POWER_SUPPLY -e PM -e POSIX_TIMERS -e HIGH_RES_TIMERS \
  -e ARM_PSCI_FW -e ARM_ARCH_TIMER -e ARM_GIC -e ARM_GIC_V3
if [[ ${ZLOG:-0} == 1 ]]; then
  "$KERNEL_SOURCE/scripts/config" --file "$OUT/kernel-build/.config" -e RTC_CLASS -d RTC_HCTOSYS -e FUTEX -e FUTEX_PI
fi
if [[ ${HARDENED:-0} == 1 ]]; then
  "$KERNEL_SOURCE/scripts/config" --file "$OUT/kernel-build/.config" \
    -e CFI_CLANG -e CFI_ICALL_NORMALIZE_INTEGERS -e MODVERSIONS -e GENKSYMS
fi
make -C "$KERNEL_SOURCE" O="$OUT/kernel-build" ARCH=arm64 LLVM=1 olddefconfig
make -C "$KERNEL_SOURCE" O="$OUT/kernel-build" ARCH=arm64 LLVM=1 \
  -j"${JOBS:-8}" Image modules
