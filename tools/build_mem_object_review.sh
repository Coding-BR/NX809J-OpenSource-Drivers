#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 5 ]]; then
  echo "Usage: $0 public-checkout kernel-source kernel-out new-output mem_object|si_core" >&2
  exit 2
fi
checkout=$(realpath "$1"); kernel=$(realpath "$2"); build=$(realpath "$3"); out=$(realpath -m "$4")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$checkout" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
root,checkout=map(Path,sys.argv[1:])
m=json.loads((root/'references/nx809j-kgsl-nubia/sources.json').read_text())
assert subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()==m['revision']
subprocess.run(['git','-C',str(checkout),'diff','--quiet','HEAD','--','kernel_platform/common/include'],check=True)
for f in json.loads((root/'references/nx809j-mem-object/sources.json').read_text())['files']:
    if hashlib.sha256((root/f['path']).read_bytes()).hexdigest()!=f['sha256']:
        raise SystemExit('Source hash mismatch: '+f['path'])
PY
case "$5" in
  mem_object) cp -a "$root/drivers/mem_object" "$out"; targets=(mem_object.o) ;;
  si_core) cp -a "$root/drivers/si_core_object_review" "$out"
    mkdir -p "$out/include"; cp -a "$root/drivers/mem_object/include/." "$out/include/"
    targets=(si_core.o si_core_async.o) ;;
  *) echo "Unknown target" >&2; exit 2 ;;
esac
flags="-I$out/include -I$checkout/kernel_platform/common/include"
if [[ "$5" == mem_object ]]; then
  flags+=" -fmacro-prefix-map=$out=../soc-repo/drivers/firmware/qcom/si_core/xts -fdebug-prefix-map=$out=../soc-repo/drivers/firmware/qcom/si_core/xts"
fi
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out" KCFLAGS="$flags" -j4 "${targets[@]}"
