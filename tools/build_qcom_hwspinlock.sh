#!/usr/bin/env bash
# Build and compare the Qualcomm hardware spinlock module locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${BOOT_MANIFEST:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$OUT/module" <<'PY'
import hashlib, json, pathlib, shutil, sys
root, dest = map(pathlib.Path, sys.argv[1:])
entry = json.loads((root / "references/nx809j-qcom-hwspinlock/sources.json").read_text())
source = root / entry["local_path"]
if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
    raise SystemExit("Source hash mismatch")
target = dest / entry["kernel_path"]
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(source, target)
PY
cp "$ROOT/drivers/qcom_hwspinlock/Makefile" "$OUT/module/Makefile"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 \
 drivers/mfd/syscon.o drivers/of/device.o drivers/base/regmap/regmap-mmio.o \
 drivers/base/regmap/regmap.o drivers/hwspinlock/hwspinlock_core.o > "$OUT/build.log" 2>&1
STOCK="$VENDOR_BOOT/qcom_hwspinlock.ko"
python3 "$ROOT/tools/prepare_qcom_hwspinlock_symvers.py" --stock "$STOCK" --boot-manifest "$BOOT_MANIFEST" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" \
 --kernel-providers "$ROOT/references/nx809j-qcom-hwspinlock/kernel-providers.json" \
 --source-report "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-report "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-report "$ROOT/validation/ipc-kernel-provider-abis.json" \
 --symvers "$OUT/providers.symvers" --output "$OUT/providers.json"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
 -j1 modules >> "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/qcom_hwspinlock.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
python3 "$ROOT/tools/report_qcom_hwspinlock_candidate.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" --functions "$OUT/functions.json" --providers "$OUT/providers.json" --output "$OUT/report.json"
