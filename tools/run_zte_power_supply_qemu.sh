#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Exercise the native wrapper and synthetic supplies inside an ARM64 guest only.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the test kernel source tree}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the built ARM64 QEMU kernel directory}"
: "${OUT:?Set OUT to a new local directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
KERNEL_SOURCE=$(realpath -e "$KERNEL_SOURCE")
KERNEL_OUT=$(realpath -e "$KERNEL_OUT")
OUT=$(realpath -m "$OUT")
[[ ! -e "$OUT" && "$OUT" != *" "* && "$OUT" != *:* ]] || { echo 'Invalid OUT' >&2; exit 1; }
[[ "$KERNEL_SOURCE" -ef "$KERNEL_OUT/source" ]] || { echo 'KERNEL_SOURCE mismatch' >&2; exit 1; }
IMAGE="$KERNEL_OUT/arch/arm64/boot/Image"
[[ -s "$IMAGE" && -s "$KERNEL_OUT/Module.symvers" ]] || { echo 'Incomplete kernel build' >&2; exit 1; }
mkdir -p "$OUT/tree/variants/u30-reference" "$OUT/tree/tests/kernel" "$OUT/initramfs"
cp -a "$ROOT/variants/u30-reference/zte_power_supply" "$OUT/tree/variants/u30-reference/"
cp -a "$ROOT/tests/kernel/zte_power_supply" "$OUT/tree/tests/kernel/"
PSY="$OUT/tree/variants/u30-reference/zte_power_supply"
TEST="$OUT/tree/tests/kernel/zte_power_supply"
# Only the virtual build uses the guest's generic device layout.
build=(-C "$KERNEL_SOURCE" "O=$KERNEL_OUT" ARCH=arm64 LLVM=1 KCFLAGS=-DZTE_POWER_SUPPLY_QEMU_TEST)
make "${build[@]}" M="$PSY" modules
make "${build[@]}" M="$TEST" KBUILD_EXTRA_SYMBOLS="$PSY/Module.symvers" modules
cp "$PSY/zte_power_supply.ko" "$TEST/zte_power_supply_test.ko" "$OUT/initramfs/"
"${CROSS_CC:-aarch64-linux-gnu-gcc}" -static -O2 -Wall -Wextra -Werror \
  "$TEST/init.c" -o "$OUT/initramfs/init"
python3 "$ROOT/tools/make_zte_qemu_initramfs.py" --suite zte_power_supply \
  --directory "$OUT/initramfs" --output "$OUT/initramfs.cpio.gz"
sha256sum "$IMAGE" "$KERNEL_OUT/.config" "$KERNEL_OUT/Module.symvers" \
  "$PSY"/{Makefile,zte_power_supply.c,zte_power_supply_types.h} \
  "$TEST"/{Makefile,init.c,zte_power_supply_test.c} \
  "$ROOT/tools"/{make_zte_qemu_initramfs.py,run_zte_power_supply_qemu.sh} \
  "$OUT"/initramfs/* "$OUT/initramfs.cpio.gz" > "$OUT/inputs.sha256"
timeout "${QEMU_TIMEOUT:-180}" qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1024 \
  -nographic -no-reboot -nic none -kernel "$IMAGE" -initrd "$OUT/initramfs.cpio.gz" \
  -append 'console=ttyAMA0 rdinit=/init loglevel=7 panic=-1' > "$OUT/console.log" 2>&1 || {
    tail -60 "$OUT/console.log" >&2
    exit 1
  }
if grep -E 'BUG:|WARNING:|Oops:|Kernel panic|CFI failure|ZTE-PSY: FAIL|zte-psy-test: FAIL' "$OUT/console.log" ||
   [[ $(grep -c 'zte-psy-test: PASS' "$OUT/console.log") != 10 ]] ||
   [[ $(grep -c 'ZTE-PSY: cycle' "$OUT/console.log") != 10 ]] ||
   ! grep -q 'ZTE-PSY: PASS' "$OUT/console.log"; then
  tail -60 "$OUT/console.log" >&2
  exit 1
fi
echo "PASS: ARM64 zte_power_supply QEMU test, 10 cycles ($OUT/console.log)"
