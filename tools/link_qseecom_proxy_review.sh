#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "Usage: $0 kernel-source prepared-kernel-out new-output stock.ko" >&2
  exit 2
fi
kernel=$(realpath "$1"); build=$(realpath "$2"); out=$(realpath -m "$3"); stock=$(realpath "$4")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$stock" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,stock=map(Path,sys.argv[1:])
manifest=root/'references/nx809j-qseecom-proxy-source-abi'
for row in json.loads((manifest/'evidence.json').read_text())['sources']:
    if hashlib.sha256((root/row['path']).read_bytes()).hexdigest()!=row['sha256']:
        raise SystemExit('Source hash mismatch: '+row['path'])
expected=json.loads((root/'validation/qseecom-proxy-strict-upgrade-candidate.json').read_text())['stock_sha256']
if hashlib.sha256(stock.read_bytes()).hexdigest()!=expected:
    raise SystemExit('Stock hash mismatch')
PY
mkdir "$out"
cp -a "$root/drivers/qseecom_proxy" "$out/module"
mkdir -p "$out/module/drivers/misc"
mv "$out/module/qseecom_proxy.c" "$out/module/drivers/misc/qseecom_proxy.c"
flags="-I$out/module -I$out/module/include -I$kernel/include -I$kernel/drivers/misc -fmacro-prefix-map=$out/module=../drivers/misc -fdebug-prefix-map=$out/module=../drivers/misc"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 \
  kernel/module/version.o kernel/printk/printk.o lib/ratelimit.o
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$out/module" KCFLAGS="$flags" -j4 qseecom_proxy.o
python3 - "$root" "$out" <<'PY'
import json,sys
from pathlib import Path
root,out=map(Path,sys.argv[1:])
rows=json.loads((root/'references/nx809j-qseecom-proxy-source-abi/kernel-providers.json').read_text())
extra=[{'target':r['build_target'],'source':r['kernel_path'],'sha256':r['sha256'],
        'symbols':list(r['symbols'])} for r in rows]
(out/'kernel-extra.json').write_text(json.dumps(extra,indent=2)+'\n')
(out/'kernel-report.json').write_text('{"symbols": {}}\n')
PY
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-report.json" --extra "$out/kernel-extra.json" --stock "$stock" --output "$out/kernel-source.symvers"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$out/module" KCFLAGS="$flags" \
  KBUILD_EXTRA_SYMBOLS="$out/kernel-source.symvers" -j4 modules
python3 "$root/tools/compare_all_function_symbols.py" --stock "$stock" --candidate "$out/module/qseecom_proxy.ko" > "$out/functions.json"
python3 "$root/tools/check_synx_kcfi.py" --stock "$stock" --candidate "$out/module/qseecom_proxy.ko" > "$out/kcfi.json"
python3 "$root/tools/compare_module_runtime.py" --stock "$stock" --candidate "$out/module/qseecom_proxy.ko" --named-bss > "$out/runtime.json"
python3 "$root/tools/compare_module_versions.py" --stock "$stock" --candidate "$out/module/qseecom_proxy.ko" > "$out/versions.json"
python3 "$root/tools/compare_module_metadata.py" --stock "$stock" --candidate "$out/module/qseecom_proxy.ko" > "$out/metadata.json"
python3 - "$out" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
read=lambda n:json.loads((p/(n+'.json')).read_text())
f,k,r,v,m=map(read,('functions','kcfi','runtime','versions','metadata'))
if not f['match'] or not (r['match'] or r['object_normalized_match']) or k['matching']!=k['function_exports'] or not all(x['match'] for x in m['metadata'].values()) or not all(not x['stock_only'] and not x['candidate_only'] and not x['crc_differences'] for x in v.values() if isinstance(x,dict)):
    raise SystemExit('Offline comparison differs; inspect reports')
print('QSEE proxy offline:',f['stock_symbols'],'functions,',k['matching'],'KCFI')
PY
