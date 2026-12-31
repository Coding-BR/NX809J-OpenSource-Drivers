#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Rebuild from pinned sources and a source-generated provider table. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
clang --version | head -1 | grep -q 12833971
echo "76adc216512ed7bee30b1bbae91d5014f7aa821fff53963ef82344ae0da15dbb  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
KERNEL_OUT=$(cd "$KERNEL_OUT" && pwd -P)
for pass in 1 2; do
    module="$OUT/build-$pass"
    mkdir "$module"
    "$TEST_PYTHON" - "$ROOT" "$module" <<'PY'
import hashlib,json,shutil,sys
from pathlib import Path
root,output=map(Path,sys.argv[1:])
entries=json.loads((root/'references/nx809j-sps-drv-source-abi/sources.json').read_text())
for entry in entries:
    source=root/entry['path']
    target=Path(entry['target'])
    if target.is_absolute() or '..' in target.parts or hashlib.sha256(source.read_bytes()).hexdigest()!=entry['sha256']:
        raise SystemExit('Invalid pinned source: '+str(source))
    dest=output/target
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,dest)
PY
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
        KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
        CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
        KCFLAGS="-fmacro-prefix-map=$module=../soc-repo/drivers/soc/qcom/sps -fdebug-prefix-map=$module=../soc-repo/drivers/zte -fdebug-prefix-map=$KERNEL_OUT=../nx809j-kernel-out -DCONFIG_SPS=1 -DCONFIG_SPS_SUPPORT_NDP_BAM=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCE_OPTIMIZED_BAM=1 -I$module -I$module/include" \
        KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules > "$module/build.log" 2>&1
done
cmp "$OUT/build-1/sps_drv.ko" "$OUT/build-2/sps_drv.ko"
candidate="$OUT/build-1/sps_drv.ko"
for tool in compare_ledtrig_functions compare_module_versions compare_module_metadata compare_module_runtime; do
    args=()
    if [[ "$tool" == compare_module_runtime ]]; then args=(--codetag-lines --named-bss); fi
    "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$candidate" "${args[@]}" > "$OUT/$tool.json"
done
"$TEST_PYTHON" "$ROOT/tools/check_zte_misc_kcfi.py" --stock "$STOCK" --candidate "$candidate" \
    $(printf -- '--symbol %s ' $(cat "$ROOT/references/nx809j-sps-drv-source-abi/diagnostic.json" | \
      "$TEST_PYTHON" -c 'import json,sys; print(*json.load(sys.stdin)["kcfi_symbols"])')) > "$OUT/kcfi.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
out=Path(sys.argv[1])
load=lambda n:json.loads((out/(n+'.json')).read_text())
functions=load('compare_ledtrig_functions')
assert len(functions)==131 and all(v['stock'] and v['candidate'] and
    v['direct_external_branches_match'] and
    v['stock']['raw_sha256']==v['candidate']['raw_sha256'] for v in functions.values())
versions=load('compare_module_versions')
for group,expected in [('imports',72),('exports',35)]:
    v=versions[group]
    assert len(v['matching'])==expected and not any(v[k] for k in ('stock_only','candidate_only','crc_differences'))
assert load('compare_module_runtime')['object_normalized_match']
kcfi=load('kcfi')
assert len(kcfi)==35 and all(v['match'] for v in kcfi.values())
PY
