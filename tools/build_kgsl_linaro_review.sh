#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 5 && $# != 6 ]]; then
  echo "Usage: $0 linaro-checkout nubia-checkout kernel-source prepared-kernel-out new-output [16.0.r4|16.0.r15]" >&2
  exit 2
fi
linaro=$(realpath "$1")
nubia=$(realpath "$2")
kernel=$(realpath "$3")
build=$(realpath "$4")
out=$(realpath -m "$5")
release=${6:-16.0.r15}
[[ "$release" == 16.0.r4 || "$release" == 16.0.r15 ]] || { echo "Unknown release" >&2; exit 2; }
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
revision=$(python3 - "$root" "$linaro" "$nubia" "$release" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
root,linaro,nubia=map(Path,sys.argv[1:4])
release=sys.argv[4]
m=json.loads((root/'references/nx809j-kgsl-linaro/sources.json').read_text())
n=json.loads((root/'references/nx809j-kgsl-nubia/sources.json').read_text())
for path,rev in ((linaro,m['revisions'][release]),(nubia,n['revision'])):
    subprocess.run(['git','-C',str(path),'cat-file','-e',rev+'^{commit}'],check=True)
subprocess.run(['git','-C',str(nubia),'diff','--quiet',n['revision'],'--','kernel_platform/common/include','vendor/qcom/opensource/mm-drivers/hw_fence/include','vendor/qcom/opensource/synx-kernel/msm/synx'],check=True)
assert hashlib.sha256((root/'references/nx809j-kgsl-linaro/kernel-6.12-review.patch').read_bytes()).hexdigest()==m['patch_sha256']
print(m['revisions'][release])
PY
)
mkdir "$out"
git -C "$linaro" archive "$revision" | tar -x -C "$out"
patch -d "$out" -p1 < "$root/references/nx809j-kgsl-nubia/hfi-v2.patch"
patch -d "$out" -p1 < "$root/references/nx809j-kgsl-linaro/kernel-6.12-review.patch"
python3 - "$root" "$out" "$release" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,out=map(Path,sys.argv[1:3])
release=sys.argv[3]
manifest=json.loads((root/'references/nx809j-kgsl-linaro/sources.json').read_text())
for f in manifest['files']:
    expected=f['sha256_r4_adapted'] if release=='16.0.r4' else f['adapted_sha256']
    if hashlib.sha256((out/f['path']).read_bytes()).hexdigest()!=expected:
        raise SystemExit('Adapted source hash mismatch: '+f['path'])
PY
cp "$root/references/nx809j-kgsl-nubia/scm-extra.h" "$out/scm-extra.h"
cat >> "$out/scm-extra.h" <<'EOF'
struct synx_import_indv_params;
#define CONFIG_QCOM_ADRENO_DEFAULT_GOVERNOR "msm-adreno-tz"
#define CONFIG_QCOM_KGSL_IDLE_TIMEOUT 80
EOF
flags="-I$kernel/drivers/devfreq -I$nubia/vendor/qcom/opensource/synx-kernel/msm/synx -I$nubia/kernel_platform/common/include -I$nubia/vendor/qcom/opensource/mm-drivers/hw_fence/include -include $out/scm-extra.h -DCONFIG_QCOM_IOMMU_UTIL=1"
variables=()
while read -r v; do
  variables+=("$v")
  flags+=" -D${v%=y}=1"
done < <(grep -E '^CONFIG_[A-Z0-9_]+=y$' "$root/variants/nx809j-kgsl-nubia/config/canoe_perf_gpuconf")
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 M="$out" KGSL_PATH="$out" CONFIG_QCOM_KGSL=m "${variables[@]}" KCFLAGS="$flags" -j8 msm_kgsl.o
