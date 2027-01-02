#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}" "${TEST_PYTHON:?}" "${REDWOOD_REPO:?}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REF="$ROOT/references/nx809j-ipam-source-review"
[[ ! -e "$OUT" ]] || { echo 'OUT must be a new directory' >&2; exit 1; }
clang --version | head -1 | grep -q '12833971' || { echo 'Android Clang 12833971 required' >&2; exit 1; }
[[ "$(sha256sum "$KERNEL_OUT/.config" | cut -d' ' -f1)" == 693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b ]] || {
  echo 'Unexpected prepared kernel configuration' >&2; exit 1;
}
"$TEST_PYTHON" - "$ROOT" "$REF" "$STOCK" "$REDWOOD_REPO" <<'PY'
import hashlib,json,pathlib,subprocess,sys
root,ref,stock,repo=map(pathlib.Path,sys.argv[1:]);m=json.loads((ref/'sources.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
if sha(stock)!=m['stock_sha256']:raise SystemExit('Unexpected stock')
subprocess.run(['git','-C',str(repo),'cat-file','-e','58e4e3809fe3faa2ee6095ac7ed1b1f9c4d630c3^{commit}'],check=True)
for item in [*m['base_headers'],*m['headers']]:
    if sha(root/item.get('local',item.get('path')))!=item['sha256']:raise SystemExit('Changed header')
for item in m['reviewed_only']:
    data=subprocess.check_output(['git','-C',str(repo),'show',item['revision']+':'+item['path']])
    if hashlib.sha256(data).hexdigest()!=item['sha256']:raise SystemExit('Changed WDI source')
PY
mkdir -p "$OUT/tree"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
git -C "$REDWOOD_REPO" archive 58e4e3809fe3faa2ee6095ac7ed1b1f9c4d630c3 dataipa/drivers/platform/msm | tar -x -C "$OUT/tree"
TREE="$OUT/tree/dataipa/drivers/platform/msm"
cp -a "$TREE/ipa" "$OUT/ipa"
cp -a "$ROOT/references/nx809j-ipanetm-source-review/include" "$OUT/ipa/include-diagnostic"
cp -a "$REF/include/." "$OUT/ipa/include-diagnostic/"
{
  printf 'ccflags-y += -I$(src)/include-diagnostic -I$(src) -I$(src)/ipa_v3 -I$(src)/ipa_v3/ipahal -I$(src)/ipa_clients -I%s/include -I%s/include/linux -I%s/include/uapi -I%s/include/uapi/linux -I%s/gsi -I%s/gsi/gsihal\n' "$TREE" "$TREE" "$TREE" "$TREE" "$TREE" "$TREE"
  printf 'ccflags-y += -DCONFIG_IPA3=1 -DCONFIG_RMNET_IPA3=1 -DCONFIG_IPA_CLIENTS_MANAGER=1 -DCONFIG_RNDIS_IPA=1 -DCONFIG_NCM_IPA=1 -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MDT_LOADER=1\n'
  printf 'ccflags-y += -DIPA_TRACE_INCLUDE_PATH=%s/ipa_v3 -DRNDIS_TRACE_INCLUDE_PATH=%s/ipa_clients\n' "$OUT/ipa" "$OUT/ipa"
  printf 'ccflags-y += -include %s/ipa/include-diagnostic/linux/firmware/qcom/qcom_scm.h -include linux/vmalloc.h\n' "$OUT"
  printf 'ccflags-y += -Wno-error=shift-count-overflow -Wno-error=unused-but-set-parameter -Wno-error=enum-compare\n'
} >> "$OUT/ipa/Kbuild"
echo 'subdir-ccflags-y := $(ccflags-y)' >> "$OUT/ipa/Kbuild"
for pass in 1 2; do
  find "$OUT/ipa" -type f \( -name '*.o' -o -name '.*.cmd' -o -name '*.symtypes' \) -delete
  make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" -j4 ARCH=arm64 LLVM=1 KBUILD_NOCMDDEP=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/ipa" CONFIG_IPA3=m CONFIG_RMNET_IPA3=y \
    CONFIG_IPA_CLIENTS_MANAGER=y CONFIG_RNDIS_IPA=y CONFIG_NCM_IPA=y \
    ipa_v3/ipa_wdi3_i.o ipa_clients/ipa_wdi3.o > "$OUT/build-$pass.log" 2>&1
  if [[ "$pass" == 1 ]]; then
    cp "$OUT/ipa/ipa_v3/ipa_wdi3_i.o" "$OUT/first-internal.o"
    cp "$OUT/ipa/ipa_clients/ipa_wdi3.o" "$OUT/first-client.o"
  fi
done
cmp "$OUT/first-internal.o" "$OUT/ipa/ipa_v3/ipa_wdi3_i.o"
cmp "$OUT/first-client.o" "$OUT/ipa/ipa_clients/ipa_wdi3.o"
"$TEST_PYTHON" "$ROOT/tools/check_ipam_wdi_abi.py" --stock "$STOCK" \
  --internal-object "$OUT/ipa/ipa_v3/ipa_wdi3_i.o" \
  --client-object "$OUT/ipa/ipa_clients/ipa_wdi3.o" > "$OUT/wdi-abi.json"
for spec in 'ipa_v3/ipa_wdi3_i:ipa3_get_outstanding_buffers_wdi3' 'ipa_clients/ipa_wdi3:ipa_wdi_get_outstanding_buffers'; do
  object=${spec%:*}; name=${spec#*:}
  "$TEST_PYTHON" "$ROOT/tools/compare_ipanetm_source_objects.py" --stock "$STOCK" \
    --candidate "$OUT/ipa/$object.o" --function "$name" > "$OUT/$name.json"
done
