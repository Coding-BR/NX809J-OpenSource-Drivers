#!/usr/bin/env bash
# Build and compare the Gunyah HVC candidate locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/hvc-gunyah" "$OUT/module"
args=()
for symbol in gh_rm_register_notifier gh_rm_unregister_notifier ghd_rm_get_vmid gh_rm_get_vm_name \
 gh_rm_console_open gh_rm_console_close gh_rm_console_write gh_rm_console_flush; do
 args+=(--inferred "$symbol=gh_rm_drv")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" "${args[@]}"
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
 KCFLAGS="-fmacro-prefix-map=$M=../hvc-repo/drivers/tty/hvc -I$M/include -I$KERNEL_SOURCE/drivers/tty/hvc -DCONFIG_GH_RM_DRV_MODULE=1 -DCONFIG_GUNYAH_QCOM_TRUSTED_VM_MODULE=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/hvc_gunyah.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/test_hvc_gunyah.py" | tee "$OUT/host-test.txt"
