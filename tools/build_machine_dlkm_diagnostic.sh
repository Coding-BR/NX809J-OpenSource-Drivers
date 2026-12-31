#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Uses stock CRC providers for diagnosis and never installs a module.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_MODULE:?}" "${STOCK_SYMVERS:?}" "${OUT:?}"
root_dir=$(cd "$(dirname "$0")/.." && pwd)
out_dir=$(realpath -m "$OUT")
case "$out_dir" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 2;; esac
mkdir -p "$out_dir"
if [[ -e "$out_dir/module" ]]; then
    echo "Output module directory already exists" >&2
    exit 2
fi
python3 - "$root_dir/variants/nx809j-machine-dlkm-port" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
for name, spec in json.loads((root/'sources.json').read_text())['files'].items():
    if hashlib.sha256((root/name).read_bytes()).hexdigest() != spec['local_sha256']:
        raise SystemExit('Source hash mismatch: '+name)
PY
cp -a "$root_dir/variants/nx809j-machine-dlkm-port" "$out_dir/module"
python3 "$root_dir/tools/prepare_module_symvers.py" --input "$STOCK_SYMVERS" \
    --output "$out_dir/diagnostic-stock-providers.symvers" --exclude "$STOCK_MODULE" \
    > "$out_dir/providers.log"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$out_dir/module" NX809J_ROOT="$root_dir" \
    KCFLAGS="-ffile-prefix-map=$out_dir/module=nx809j-machine" \
    KBUILD_EXTRA_SYMBOLS="$out_dir/diagnostic-stock-providers.symvers" modules \
    > "$out_dir/build.log" 2>&1
echo "Offline diagnostic build: $out_dir/module/machine_dlkm.ko"
echo "Stock CRC providers were used. Do not load this diagnostic module."
