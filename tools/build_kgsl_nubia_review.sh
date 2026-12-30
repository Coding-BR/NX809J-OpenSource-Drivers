#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 && $# != 5 ]]; then
  echo "Usage: $0 public-checkout kernel-source prepared-kernel-out new-output [canoe-without-synx|canoe-hfi-v2]" >&2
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
flags="-I$checkout/kernel_platform/common/include -I$checkout/vendor/qcom/opensource/mm-drivers/hw_fence/include -include $out/scm-extra.h"
variables=()
case "${5:-baseline}" in
  baseline) ;;
  canoe-without-synx|canoe-hfi-v2)
    while read -r v; do
      [[ "${5:-baseline}" == canoe-without-synx && "$v" == CONFIG_QCOM_KGSL_SYNX=y ]] && continue
      variables+=("$v")
      flags+=" -D${v%=y}=1"
    done < <(grep -E '^CONFIG_[A-Z0-9_]+=y$' "$out/config/canoe_perf_gpuconf")
    if [[ "${5:-baseline}" == canoe-hfi-v2 ]]; then
      patch -d "$out" -p1 < "$root/references/nx809j-kgsl-nubia/hfi-v2.patch"
      echo 'struct synx_import_indv_params;' >> "$out/scm-extra.h"
      flags="-I$checkout/vendor/qcom/opensource/synx-kernel/msm/synx $flags"
    fi
    ;;
  *) echo "Unknown profile" >&2; exit 2 ;;
esac
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 M="$out" KGSL_PATH="$out" CONFIG_QCOM_KGSL=m "${variables[@]}" KCFLAGS="$flags" -j8 msm_kgsl.o
