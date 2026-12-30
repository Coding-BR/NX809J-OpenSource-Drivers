#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "Usage: $0 public-checkout kernel-source kernel-out new-output" >&2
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
for name in ('nx809j-smcinvoke','nx809j-si-core','nx809j-mem-object'):
    for f in json.loads((root/'references'/name/'sources.json').read_text())['files']:
        if hashlib.sha256((root/f['path']).read_bytes()).hexdigest()!=f['sha256']:
            raise SystemExit('Source hash mismatch: '+f['path'])
PY
cp -a "$root/drivers/smcinvoke_dlkm" "$out"
flags="-I$out -I$out/si_core_xts -I$out/linux -I$out/include -I$out/include/linux -I$out/include/uapi -I$out/include/uapi/linux -I$root/drivers/si_core_module/include -I$root/drivers/mem_object/include -I$checkout/kernel_platform/common/include -DCONFIG_QCOM_SI_CORE=1 -DCONFIG_QSEECOM_PROXY=1 -DCONFIG_QSEECOM_COMPAT=1 -fmacro-prefix-map=$out=../vendor/qcom/opensource/securemsm-kernel/smcinvoke -fdebug-prefix-map=$out=../vendor/qcom/opensource/securemsm-kernel/smcinvoke"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out" KCFLAGS="$flags" -j4 smcinvoke_dlkm.o
