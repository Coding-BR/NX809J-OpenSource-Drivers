#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Stock-lifecycle diagnostic only. Unsafe to unload. Never loads or installs a module.
set -euo pipefail
if [[ $# != 6 ]]; then
  echo "Usage: $0 kernel-source prepared-kernel-out source-built-base.json new-output" >&2
  exit 2
fi
kernel=$(realpath "$1")
build=$(realpath "$2")
base=$(realpath "$3")
output=$(realpath -m "$4")
ipc=$(realpath "$5")
ipc_report=$(realpath "$6")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$output" ]] || { echo "Output must be new" >&2; exit 2; }
clang --version | head -1 | grep -q '12833971' || { echo "Android Clang r536225 build 12833971 required" >&2; exit 2; }
python3 - "$root" "$kernel" "$base" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,kernel,base=map(Path,sys.argv[1:])
record=json.loads((root/"references/qrtr-web-crosscheck-2026-12-31.json").read_text())["base_provider_evidence"]
base_data="".join(json.loads(base.read_text())["lines"]).encode()
assert hashlib.sha256(base_data).hexdigest()==record["sha256"], "Unrecognized base provider evidence"
for entry in json.loads((root/'references/nx809j-qrtr-source-abi/sources.json').read_text()):
    assert hashlib.sha256((root/entry['path']).read_bytes()).hexdigest()==entry['sha256'], entry['path']
for entry in json.loads((root/'references/nx809j-qrtr-source-review/power-kernel-providers.json').read_text()):
    assert hashlib.sha256((kernel/entry['source']).read_bytes()).hexdigest()==entry['sha256'], entry['source']
PY
mkdir "$output"
cp -a "$root/drivers/qrtr/." "$output/"
patch --batch --forward -d "$output" -p1 < "$root/references/nx809j-qrtr-source-review/stock-log-alignment.patch"
patch --batch --forward -d "$output" -p1 < "$root/references/nx809j-qrtr-source-review/power-debug-review.patch"
patch --batch --forward -d "$output" -p1 < "$root/references/nx809j-qrtr-source-review/stock-trace-lifecycle.patch"
make_args=(-C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES=)
make "${make_args[@]}" -j4 kernel/tracepoint.o kernel/rcu/srcutree.o kernel/rcu/tree.o
python3 "$root/tools/link_qrtr_source_ipc.py" "$base" "$ipc" "$ipc_report" "$output/providers.symvers"
python3 - "$root" "$build" "$output/providers.symvers" <<'PY'
import json,sys
from pathlib import Path
root,build,output=map(Path,sys.argv[1:])
rows=json.loads((root/'references/nx809j-qrtr-source-review/power-kernel-providers.json').read_text())
known={line.split()[1] for line in output.read_text().splitlines() if line.strip()}
with output.open('a') as out:
    for row in rows:
        if not row['symbols']:
            continue
        cmd=build/row['command']
        versions={parts[1]:parts[2] for line in cmd.read_text().splitlines()
                  if line.startswith('#SYMVER ') and (parts:=line.split())}
        for name,expected in row['symbols'].items():
            assert versions.get(name)==expected, (name,versions.get(name),expected)
            if name not in known:
                out.write(f'{versions[name]}\t{name}\tvmlinux\tEXPORT_SYMBOL_GPL\t\n')
                known.add(name)
PY
make "${make_args[@]}" M="$output" KBUILD_EXTRA_SYMBOLS="$output/providers.symvers" \
  KCFLAGS="-DCONFIG_QRTR=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QRTR_NODE_ID=1 -DCONFIG_QRTR_WAKEUP_MS=0 -I$output -I$output/include -include $output/include/uapi/linux/qrtr.h -fmacro-prefix-map=$output=../soc-repo/net/qrtr -fdebug-prefix-map=$output=../soc-repo/net/qrtr -fdebug-prefix-map=$build=../nx809j-kernel-out" modules
