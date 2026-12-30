#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "Usage: $0 kernel-source prepared-kernel-out base-providers.symvers new-output" >&2
  exit 2
fi
kernel=$(realpath "$1")
build=$(realpath "$2")
base=$(realpath "$3")
output=$(realpath -m "$4")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$output" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$kernel" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,k=map(Path,sys.argv[1:])
for e in json.loads((root/'references/nx809j-qrtr-source-review/extra-kernel-providers.json').read_text()):
    assert hashlib.sha256((k/e['kernel_path']).read_bytes()).hexdigest()==e['sha256']
for e in json.loads((root/'references/nx809j-qrtr-source-abi/sources.json').read_text()):
    assert hashlib.sha256((root/e['path']).read_bytes()).hexdigest()==e['sha256']
PY
mkdir "$output"
cp -a "$root/drivers/qrtr/." "$output/"
patch -d "$output" -p1 < "$root/references/nx809j-qrtr-source-review/stock-log-alignment.patch"
cp "$base" "$output/providers.symvers"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 lib/string.o kernel/sched/syscalls.o lib/xarray.o
for cmd in lib/.string.o.cmd kernel/sched/.syscalls.o.cmd lib/.xarray.o.cmd; do
  sed -nE 's/^#SYMVER (strncpy|sched_set_fifo_low|__xa_store|__xa_erase) (0x[0-9a-f]+)$/\2\t\1\tvmlinux\tEXPORT_SYMBOL\t/p' "$build/$cmd" >> "$output/providers.symvers"
done
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$output" KBUILD_EXTRA_SYMBOLS="$output/providers.symvers" KCFLAGS="-DCONFIG_QRTR=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QRTR_NODE_ID=1 -DCONFIG_QRTR_WAKEUP_MS=0 -I$output -I$output/include -include $output/include/uapi/linux/qrtr.h" modules
