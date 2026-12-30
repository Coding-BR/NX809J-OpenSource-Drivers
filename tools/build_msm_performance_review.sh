#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 3 ]]; then
  echo "Usage: $0 kernel-source prepared-kernel-out new-output" >&2
  exit 2
fi
kernel=$(realpath "$1"); build=$(realpath "$2"); out=$(realpath -m "$3")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" <<'PY'
import hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1])
m=json.loads((root/'references/nx809j-msm-performance/sources.json').read_text())
for f in m['files']:
    if hashlib.sha256((root/f['path']).read_bytes()).hexdigest()!=f['sha256']:
        raise SystemExit('Source hash mismatch: '+f['path'])
PY
cp -a "$root/drivers/msm_performance" "$out"
flags="-fmacro-prefix-map=$out=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$out=../soc-repo/drivers/soc/qcom -I$out/include -DCONFIG_MSM_PERFORMANCE=1 -DCONFIG_SCHED_WALT=1 -DCONFIG_QCOM_PMU_LIB=1"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  KBUILD_SYMTYPES=1 M="$out" KCFLAGS="$flags" -j4 msm_performance.o
