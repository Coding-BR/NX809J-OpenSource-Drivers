#!/usr/bin/env bash
# Build and test the native modules in an isolated ARM64 QEMU guest.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT to a fully built generic test kernel}"
: "${OUT:?Set OUT to a new directory without spaces}"
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo 'Invalid OUT' >&2; exit 1; }
ROOT=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT/tree/variants" "$OUT/tree/drivers/zte_misc" "$OUT/tree/tests/kernel" "$OUT/initramfs"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/variants/protected" "$OUT/tree/variants/"
cp "$ROOT/drivers/zte_misc/zte_misc.h" "$OUT/tree/drivers/zte_misc/"
cp -a "$ROOT/tests/kernel/zte_misc_protected" "$OUT/tree/tests/kernel/"
MISC="$OUT/tree/variants/protected/zte_misc"
TEST="$OUT/tree/tests/kernel/zte_misc_protected"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$MISC" modules
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$TEST" \
  KBUILD_EXTRA_SYMBOLS="$MISC/Module.symvers" modules
cp "$MISC/zte_misc.ko" "$TEST/zte_misc_lifecycle_test.ko" "$OUT/initramfs/"
"${CROSS_CC:-aarch64-linux-gnu-gcc}" -static -O2 -Wall -Wextra -Werror \
  "$TEST/init.c" -o "$OUT/initramfs/init"
python3 "$ROOT/tools/make_zte_qemu_initramfs.py" --directory "$OUT/initramfs" --output "$OUT/initramfs.cpio.gz"
timeout "${QEMU_TIMEOUT:-180}" qemu-system-aarch64 -machine virt -cpu cortex-a57 -m 1024 \
  -nographic -no-reboot -kernel "$KERNEL_OUT/arch/arm64/boot/Image" \
  -initrd "$OUT/initramfs.cpio.gz" -append 'console=ttyAMA0 rdinit=/init loglevel=7 panic=-1' \
  > "$OUT/console.log" 2>&1
[[ $(grep -c 'zte-lifecycle-test: PASS' "$OUT/console.log") == 10 ]]
grep -q 'ZTE-QEMU: VERSION coding-br-protected-1' "$OUT/console.log"
grep -q 'ZTE-QEMU: PASS' "$OUT/console.log"
if grep -E 'BUG:|WARNING:|Oops:|Kernel panic|ZTE-QEMU: FAIL' "$OUT/console.log"; then
  echo 'Kernel warning or failure detected' >&2
  exit 1
fi
echo "PASS: isolated ARM64 kernel lifecycle test ($OUT/console.log)"
