#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 6 ]]; then
  echo "Usage: $0 kernel-source kernel-out new-output stock.ko core_ctl.o pmu_lib.o" >&2
  exit 2
fi
kernel=$(realpath "$1"); build=$(realpath "$2"); out=$(realpath -m "$3")
stock=$(realpath "$4"); core=$(realpath "$5"); pmu=$(realpath "$6")
root=$(cd "$(dirname "$0")/.." && pwd)
expected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stock_sha256"])' \
  "$root/validation/msm-performance-kernel-crc.json")
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
[[ "$(sha256sum "$stock" | cut -d' ' -f1)" == "$expected" ]] || { echo "Stock hash mismatch" >&2; exit 2; }
mkdir -p "$out"
bash "$root/tools/build_msm_performance_review.sh" "$kernel" "$build" "$out/module"
python3 "$root/tools/collect_kernel_import_crc.py" "$kernel" "$build" "$out/module/msm_performance.o" "$stock" \
  "$out/kernel-crc.json" --build --build-log "$out/kernel-build.log"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 kernel/module/version.o
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-crc.json" --extra "$root/references/nx809j-msm-performance/kernel-extra.json" \
  --stock "$stock" --output "$out/kernel-source.symvers"
python3 "$root/tools/assemble_msm_performance_symvers.py" --stock "$stock" --candidate "$out/module/msm_performance.o" \
  --kernel-build "$build" --kernel-symvers "$out/kernel-source.symvers" --core-ctl "$core" --pmu "$pmu" \
  --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
flags="-fmacro-prefix-map=$out/module=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$out/module=../soc-repo/drivers/soc/qcom -I$out/module/include -DCONFIG_MSM_PERFORMANCE=1 -DCONFIG_SCHED_WALT=1 -DCONFIG_QCOM_PMU_LIB=1"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out/module" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$out/providers.symvers" modules
python3 - "$stock" "$out/module/msm_performance.ko" <<'PY'
import subprocess,sys
def versions(path, option):
    lines=subprocess.check_output(['modprobe',option,path],text=True).splitlines()
    return {name:crc.lower() for crc,name in (line.split() for line in lines)}
for option in ('--show-modversions','--show-exports'):
    if versions(sys.argv[1],option)!=versions(sys.argv[2],option):
        raise SystemExit('Linked version table differs: '+option)
print('Linked import and export versions match stock')
PY
