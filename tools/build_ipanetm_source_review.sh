#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}" "${TEST_PYTHON:?}"
: "${ONEPLUS_REPO:?}" "${SM8750_REPO:?}" "${REDWOOD_REPO:?}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REF="$ROOT/references/nx809j-ipanetm-source-review"
[[ ! -e "$OUT" ]] || { echo 'OUT must be a new directory' >&2; exit 1; }
clang --version | head -1 | grep -q '12833971' || {
  echo 'Android Clang 12833971 is required' >&2; exit 1;
}
[[ "$(sha256sum "$KERNEL_OUT/.config" | cut -d' ' -f1)" == 693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b ]] || {
  echo 'Unexpected prepared kernel configuration' >&2; exit 1;
}
"$TEST_PYTHON" - "$REF" "$ONEPLUS_REPO" "$SM8750_REPO" "$REDWOOD_REPO" "$STOCK" <<'PY'
import hashlib, json, pathlib, subprocess, sys
ref = pathlib.Path(sys.argv[1])
manifest = json.loads((ref / 'sources.json').read_text())
roots = dict(zip(('oneplus', 'sm8750', 'redwood'), map(pathlib.Path, sys.argv[2:5])))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
for name, root in roots.items():
    entry = manifest['variants'][name]
    revision = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    if revision != entry['revision']:
        raise SystemExit('Unexpected revision: ' + name)
    for item in entry['compiled_tree_files']:
        if sha(root / item['path']) != item['sha256']:
            raise SystemExit('Changed source: ' + item['path'])
    source = entry['source']
    if sha(ref / name / 'ipa_net.c') != source['sha256'] or sha(root / source['path']) != source['sha256']:
        raise SystemExit('Changed source: ' + name)
for header in manifest['kernel_headers']:
    if sha(ref / 'include' / header['path']) != header['sha256']:
        raise SystemExit('Changed header: ' + header['path'])
if sha(pathlib.Path(sys.argv[5])) != manifest['stock_sha256']:
    raise SystemExit('Unexpected stock module')
PY
mkdir -p "$OUT"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for variant in oneplus sm8750 redwood; do
  case "$variant" in
    oneplus) tree="$ONEPLUS_REPO/vendor/qcom/opensource/dataipa/drivers/platform/msm" ;;
    sm8750) tree="$SM8750_REPO/vendor/qcom/opensource/dataipa/drivers/platform/msm" ;;
    redwood) tree="$REDWOOD_REPO/dataipa/drivers/platform/msm" ;;
  esac
  dir="$OUT/$variant"
  mkdir -p "$dir"
  cp -a "$REF/include" "$dir/include"
  cp "$REF/$variant/ipa_net.c" "$dir/ipa_net.c"
  {
    printf 'obj-m += ipanetm.o\nipanetm-y := ipa_net.o\n'
    printf 'ccflags-y += -I$(src)/include -I%s/ipa -I%s/ipa/ipa_v3 -I%s/ipa/ipa_v3/ipahal -I%s/ipa/ipa_clients -I%s/include -I%s/include/linux -I%s/include/uapi -I%s/include/uapi/linux -I%s/gsi -I%s/gsi/gsihal\n' "$tree" "$tree" "$tree" "$tree" "$tree" "$tree" "$tree" "$tree" "$tree" "$tree"
    printf 'ccflags-y += -DCONFIG_IPA3=1 -DCONFIG_RMNET_IPA3=1 -DCONFIG_IPA_CLIENTS_MANAGER=1 -DCONFIG_RNDIS_IPA=1 -DCONFIG_NCM_IPA=1 -DCONFIG_IPC_LOGGING=1\n'
  } > "$dir/Makefile"
  for pass in 1 2; do
    rm -f "$dir/ipa_net.o" "$dir/.ipa_net.o.cmd"
    make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_NOCMDDEP=1 \
      KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
      CONFIG_DEBUG_INFO_BTF_MODULES= M="$dir" ipa_net.o > "$dir/build-$pass.log" 2>&1
    if [[ "$pass" == 1 ]]; then cp "$dir/ipa_net.o" "$dir/first.o"; fi
  done
  "$TEST_PYTHON" - "$REF" "$variant" "$tree" "$dir/.ipa_net.o.cmd" <<'PY'
import json, pathlib, re, sys
ref, name, tree, command = sys.argv[1:]
manifest = json.loads((pathlib.Path(ref) / 'sources.json').read_text())['variants'][name]
root = pathlib.Path(tree)
prefix = pathlib.Path(manifest['dataipa_msm_path']).parts
for _ in prefix:
    root = root.parent
used = {str(pathlib.Path(p).relative_to(root)) for p in
        re.findall(re.escape(str(root)) + r'/[^\s\\]+', pathlib.Path(command).read_text())
        if pathlib.Path(p).is_file()}
expected = {item['path'] for item in manifest['compiled_tree_files']}
if used != expected:
    raise SystemExit('Compiled source dependency set changed: ' + name)
PY
  cmp "$dir/first.o" "$dir/ipa_net.o"
  "$TEST_PYTHON" "$ROOT/tools/compare_ipanetm_source_objects.py" --stock "$STOCK" \
    --candidate "$dir/ipa_net.o" > "$OUT/$variant-functions.json"
done
"$TEST_PYTHON" - "$OUT" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
variants = {}
for name in ('oneplus', 'sm8750', 'redwood'):
    data = json.loads((out / (name + '-functions.json')).read_text())
    variants[name] = {key: {'stock_bytes': value['stock_bytes'],
                             'candidate_bytes': value['candidate_bytes'],
                             'different_words': len(value['differences']),
                             'normalized_words_match': value['normalized_words_match']}
                      for key, value in data['functions'].items()}
data = json.loads((out / 'sm8750-functions.json').read_text())
report = {'state': 'source_probe_only', 'stock_sha256': data['stock_sha256'],
          'candidate_object_sha256': data['candidate_object_sha256'],
          'scope': 'Object-level comparison only. No module linked or installed.',
          'two_identical_builds_per_variant': True, 'variants': variants}
(out / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
PY
