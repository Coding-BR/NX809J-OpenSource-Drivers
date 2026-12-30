#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "Usage: $0 public-checkout kernel-source prepared-kernel-out new-output" >&2
  exit 2
fi
checkout=$(realpath "$1")
kernel=$(realpath "$2")
build=$(realpath "$3")
out=$(realpath -m "$4")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$checkout" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
root,checkout=map(Path,sys.argv[1:])
m=json.loads((root/'references/nx809j-kgsl-nubia/sources.json').read_text())
assert subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()==m['revision']
for f in m['files']:
    assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
subprocess.run(['git','-C',str(checkout),'diff','--quiet','HEAD','--','kernel_platform/common/include','vendor/qcom/opensource/mm-drivers/hw_fence/include'],check=True)
PY
mkdir "$out"
cp -a "$root/variants/nx809j-kgsl-nubia/." "$out/"
cp "$root/references/nx809j-kgsl-nubia/scm-extra.h" "$out/"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 M="$out" KGSL_PATH="$out" CONFIG_QCOM_KGSL=m KCFLAGS="-I$checkout/kernel_platform/common/include -I$checkout/vendor/qcom/opensource/mm-drivers/hw_fence/include -include $out/scm-extra.h" -j8 msm_kgsl.o
