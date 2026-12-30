#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 8 ]]; then
  echo "Usage: $0 headers kernel kernel-out new-output stock-synx source-hw-fence.ko source-ipclite.ko source-rproc.ko" >&2
  exit 2
fi
headers=$(realpath "$1"); kernel=$(realpath "$2"); build=$(realpath "$3")
out=$(realpath -m "$4"); stock=$(realpath "$5")
hw=$(realpath "$6"); ipc=$(realpath "$7"); rproc=$(realpath "$8")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$stock" <<'PY'
import hashlib,json,sys
from pathlib import Path
root,stock=map(Path,sys.argv[1:])
expected=json.loads((root/'validation/synx-kernel-crc-review.json').read_text())['stock_sha256']
if hashlib.sha256(stock.read_bytes()).hexdigest()!=expected:
    raise SystemExit('Unexpected stock SYNX')
PY
bash "$root/tools/build_synx_source_review.sh" "$headers" "$kernel" "$build" "$out"
python3 "$root/tools/collect_kernel_import_crc.py" "$kernel" "$build" "$out/synx-driver.o" "$stock" \
  "$out/kernel-crc-review.json" --build --build-log "$out/kernel-build.log"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 kernel/time/timeconv.o kernel/module/version.o
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-crc-review.json" --extra "$root/references/nx809j-synx-driver/kernel-extra.json" \
  --stock "$stock" --output "$out/kernel-source.symvers"
python3 "$root/tools/assemble_synx_source_symvers.py" --candidate "$out/synx-driver.o" --stock "$stock" \
  --kernel-symvers "$out/kernel-source.symvers" --hw-fence "$hw" --ipclite "$ipc" --rproc "$rproc" \
  --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
flags="-fmacro-prefix-map=$out=../vendor/qcom/opensource/synx-kernel -fdebug-prefix-map=$out=../vendor/qcom/opensource/synx-kernel -I$headers/vendor/qcom/opensource/mm-drivers/hw_fence/include -DCONFIG_QTI_HW_FENCE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -DCONFIG_EXTENSIBLE_GLCOREDATA=1"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$out/providers.symvers" modules
