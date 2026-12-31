#!/usr/bin/env bash
# Two clean local links using the same build path. No device access or signing.
set -euo pipefail
if [[ $# != 8 ]]; then
  echo "Usage: $0 public-checkout kernel-source prepared-kernel-out new-output stock.ko smcinvoke.ko qcom-scm.ko qseecom-proxy.ko" >&2
  exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
out=$(realpath -m "$4")
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
mkdir "$out"
for n in 1 2; do
  bash "$root/tools/link_hdcp_review.sh" "$1" "$2" "$3" "$out/link" "$5" "$6" "$7" "$8" > "$out/build-$n.log" 2>&1
  cp "$out/link/module/hdcp_qseecom_dlkm.ko" "$out/build-$n.ko"
  if [[ $n == 1 ]]; then rm -rf "$out/link"; fi
done
cmp "$out"/build-{1,2}.ko
for tool in compare_all_function_symbols check_synx_kcfi compare_module_runtime compare_module_versions compare_module_metadata; do
  extra=()
  if [[ $tool == compare_module_runtime ]]; then extra+=(--named-bss); fi
  python3 "$root/tools/$tool.py" --stock "$5" --candidate "$out/link/module/hdcp_qseecom_dlkm.ko" "${extra[@]}" > "$out/$tool.json"
done
python3 - "$out" <<'PYTEST'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
read=lambda n:json.loads((p/(n+'.json')).read_text())
f,k,r,v,m=map(read,('compare_all_function_symbols','check_synx_kcfi','compare_module_runtime','compare_module_versions','compare_module_metadata'))
assert f['match'] and k['matching']==k['function_exports']
assert r['match'] and r['object_normalized_match']
assert all(not x['stock_only'] and not x['candidate_only'] and not x['crc_differences'] for x in (v['imports'],v['exports']))
assert all(x['match'] for x in m['metadata'].values())
PYTEST
sha256sum "$out"/build-{1,2}.ko
echo "PASS identical clean builds; inspect comparison reports"
