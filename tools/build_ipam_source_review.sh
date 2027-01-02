#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}" "${TEST_PYTHON:?}" "${SM8750_REPO:?}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REF="$ROOT/references/nx809j-ipam-source-review"
[[ ! -e "$OUT" ]] || { echo 'OUT must be a new directory' >&2; exit 1; }
clang --version | head -1 | grep -q '12833971' || { echo 'Android Clang 12833971 required' >&2; exit 1; }
[[ "$(sha256sum "$KERNEL_OUT/.config" | cut -d' ' -f1)" == 693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b ]] || {
  echo 'Unexpected prepared kernel configuration' >&2; exit 1;
}
"$TEST_PYTHON" - "$ROOT" "$REF" "$SM8750_REPO" "$STOCK" <<'PY'
import hashlib,json,pathlib,subprocess,sys
root,ref,repo,stock=map(pathlib.Path,sys.argv[1:])
m=json.loads((ref/'sources.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rev=subprocess.check_output(['git','-C',str(repo),'rev-parse',m['revision']+'^{commit}'],text=True).strip()
if rev!=m['revision'] or sha(stock)!=m['stock_sha256']:raise SystemExit('Unexpected source or stock')
for entry in [m['compat_patch'],*m['headers'],*m['base_headers']]:
    if sha(root/entry.get('local',entry.get('path'))) != entry['sha256']:
        raise SystemExit('Changed reference file')
PY
mkdir -p "$OUT/tree"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
git -C "$SM8750_REPO" archive 94abfbeabb2b95ab17a560349970565ecfe0c1a1 vendor/qcom/opensource/dataipa/drivers/platform/msm | tar -x -C "$OUT/tree"
TREE="$OUT/tree/vendor/qcom/opensource/dataipa/drivers/platform/msm"
cp -a "$TREE/ipa" "$OUT/ipa"
cp -a "$ROOT/references/nx809j-ipanetm-source-review/include" "$OUT/ipa/include-diagnostic"
cp -a "$REF/include/." "$OUT/ipa/include-diagnostic/"
patch -s -p1 -d "$OUT/ipa" < "$REF/kernel-api-compat.patch"
{
  printf 'ccflags-y += -I$(src)/include-diagnostic -I$(src) -I$(src)/ipa_v3 -I$(src)/ipa_v3/ipahal -I$(src)/ipa_clients -I%s/include -I%s/include/linux -I%s/include/uapi -I%s/include/uapi/linux -I%s/gsi -I%s/gsi/gsihal\n' "$TREE" "$TREE" "$TREE" "$TREE" "$TREE" "$TREE"
  printf 'ccflags-y += -DCONFIG_IPA3=1 -DCONFIG_RMNET_IPA3=1 -DCONFIG_IPA_CLIENTS_MANAGER=1 -DCONFIG_RNDIS_IPA=1 -DCONFIG_NCM_IPA=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MDT_LOADER=1\n'
  printf 'ccflags-y += -DIPA_TRACE_INCLUDE_PATH=%s/ipa_v3 -DRNDIS_TRACE_INCLUDE_PATH=%s/ipa_clients\n' "$OUT/ipa" "$OUT/ipa"
  printf 'ccflags-y += -include %s/ipa/include-diagnostic/linux/firmware/qcom/qcom_scm.h -include linux/vmalloc.h\n' "$OUT"
  printf 'ccflags-y += -Wno-error=shift-count-overflow -Wno-error=unused-but-set-parameter -Wno-error=enum-compare\n'
} >> "$OUT/ipa/Kbuild"
for pass in 1 2; do
  find "$OUT/ipa" -type f \( -name '*.o' -o -name '.*.cmd' -o -name '*.symtypes' \) -delete
  make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" -j4 ARCH=arm64 LLVM=1 KBUILD_NOCMDDEP=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/ipa" CONFIG_IPA3=m CONFIG_RMNET_IPA3=y \
    CONFIG_IPA_CLIENTS_MANAGER=y CONFIG_RNDIS_IPA=y CONFIG_NCM_IPA=y ipam.o > "$OUT/build-$pass.log" 2>&1
  if [[ "$pass" == 1 ]]; then cp "$OUT/ipa/ipam.o" "$OUT/first.o"; fi
done
cmp "$OUT/first.o" "$OUT/ipa/ipam.o"
"$TEST_PYTHON" "$ROOT/tools/compare_ipam_source_objects.py" --stock "$STOCK" --candidate "$OUT/ipa/ipam.o" > "$OUT/functions.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,pathlib,sys
p=pathlib.Path(sys.argv[1]);m=json.loads((p/'functions.json').read_text())
r={k:v for k,v in m.items() if k not in ('stock_only_function_names','candidate_only_function_names')}
r.update(state='source_probe_only',two_identical_builds=True,
         stock_only_function_count=len(m['stock_only_function_names']),
         candidate_only_function_count=len(m['candidate_only_function_names']),
         warning_count=(p/'build-2.log').read_text().count('warning:'),
         module_linked=False,device_test=False)
(p/'report.json').write_text(json.dumps(r,indent=2)+'\n')
PY
