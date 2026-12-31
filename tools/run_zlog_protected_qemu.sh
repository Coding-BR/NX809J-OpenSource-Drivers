#!/usr/bin/env bash
# Isolated ARM64 kernel test. Never accesses the phone.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${OUT:?}"
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo 'OUT must be new without spaces' >&2; exit 1; }
ROOT=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT/tree/variants/protected" "$OUT/tree/drivers/zte_misc" "$OUT/tree/tests/kernel" "$OUT/initramfs"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/variants/protected/"{zte_misc,zlog_common,zlog_test} "$OUT/tree/variants/protected/"
# The generic guest mutex layout differs from the NX809J ABI. All guest
# modules use the same header; retain the production assertions in the repo.
python3 - "$OUT/tree/variants/protected/zlog_common/zlog_common.h" <<'PYTEST'
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text()
old = "#ifndef ZLOG_COMMON_HOST_TEST\nstatic_assert"
assert old in s
p.write_text(s.replace(old, "#if 0 /* NX809J layout assertions, generic guest only */\nstatic_assert", 1))
PYTEST
cp "$ROOT/drivers/zte_misc/zte_misc.h" "$OUT/tree/drivers/zte_misc/"
cp -a "$ROOT/tests/kernel/zlog_protected" "$OUT/tree/tests/kernel/"
# Inject allocation failures only into the isolated guest copy.
python3 - "$OUT/tree/variants/protected/zlog_test/zlog_test.c" <<'PYTEST'
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text()
marker = "#define ZTEST_LOG"
assert s.count(marker) == 1
s = s.replace(marker, "extern bool zlog_test_fail_alloc(unsigned int index);\n\n" + marker)
allocation = '\t\tqueues[i] = alloc_workqueue('
assert s.count(allocation) == 1
s = s.replace(allocation, "\t\tif (zlog_test_fail_alloc(i)) {\n"
              "\t\t\tret = -ENOMEM;\n\t\t\tgoto destroy_queues;\n\t\t}\n" + allocation)
p.write_text(s)
PYTEST
T="$OUT/tree/tests/kernel/zlog_protected"
: > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$T" ZLOG_TEST_SUPPORT=1 modules
cat "$T/Module.symvers" >> "$OUT/providers.symvers"
cp "$T/zlog_test_support.ko" "$OUT/initramfs/"
for module in zte_misc zlog_common zlog_test; do
  M="$OUT/tree/variants/protected/$module"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$M" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
  cat "$M/Module.symvers" >> "$OUT/providers.symvers"
  cp "$M/$module.ko" "$OUT/initramfs/"
done
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$T" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
cp "$T/zlog_lifetime_test.ko" "$OUT/initramfs/"
cp "$T/zlog_node_collision.ko" "$OUT/initramfs/"
"${CROSS_CC:-aarch64-linux-gnu-gcc}" -static -pthread -O2 -Wall -Wextra -Werror \
  -Wno-unused-parameter "$T/init.c" -o "$OUT/initramfs/init"
python3 "$ROOT/tools/make_zte_qemu_initramfs.py" --directory "$OUT/initramfs" --output "$OUT/initramfs.cpio.gz" --suite zlog_protected
runs=${QEMU_RUNS:-1}
[[ "$runs" =~ ^[1-9][0-9]*$ ]] || { echo 'Invalid QEMU_RUNS' >&2; exit 1; }
for ((n=1; n<=runs; n++)); do
  log="$OUT/console.log"
  (( n == 1 )) || log="$OUT/console-$n.log"
  timeout --kill-after=5 "${QEMU_TIMEOUT:-180}" qemu-system-aarch64 -machine virt -cpu cortex-a57 -smp 4 -m 1024 \
    -nographic -no-reboot -kernel "$KERNEL_OUT/arch/arm64/boot/Image" \
    -initrd "$OUT/initramfs.cpio.gz" -append 'console=ttyAMA0 rdinit=/init loglevel=7 panic=-1' \
    > "$log" 2>&1
  for marker in CALLBACK_DRAINED FAULT_PATHS SMP_4 REPORT_DELIVERED PASS; do
    grep -q "ZLOG-QEMU: $marker" "$log"
  done
  if grep -E 'BUG:|WARNING:|Oops:|Kernel panic|ZLOG-QEMU: FAIL|CALLBACK_NOT_DRAINED' "$log"; then
    echo 'Kernel warning or failure detected' >&2
    exit 1
  fi
done
echo "PASS: $runs isolated zlog lifecycle run(s) ($OUT)"
