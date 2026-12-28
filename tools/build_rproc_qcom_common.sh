#!/usr/bin/env bash
# Build and compare a local candidate without accessing a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK}"
: "${GLINK_SMEM_PROVIDER:?Set GLINK_SMEM_PROVIDER}"
: "${GLINK_PROVIDER:?Set GLINK_PROVIDER}"
: "${SMD_PROVIDER:?Set SMD_PROVIDER}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/rproc_qcom_common" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qcom_glink_smem=$GLINK_SMEM_PROVIDER" \
 --provider "qcom_glink=$GLINK_PROVIDER" --provider "qcom_smd=$SMD_PROVIDER" \
 --inferred qcom_smem_get=smem
flags="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/remoteproc -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -I$KERNEL_SOURCE/drivers/remoteproc"
flags+=" -include $OUT/module/include/linux/remoteproc/qcom_rproc.h -include $OUT/module/include/linux/rpmsg/qcom_glink.h -include $OUT/module/include/linux/rpmsg/qcom_smd.h"
flags+=" -DCONFIG_RPROC_SSR_NOTIF_TIMEOUT=10000 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_SMD=1"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/rproc_qcom_common.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/verify_rproc_qcom_common_abi.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --glink-smem "$GLINK_SMEM_PROVIDER" --glink "$GLINK_PROVIDER" --smd "$SMD_PROVIDER" > "$OUT/abi.json"
"$TEST_PYTHON" - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json, subprocess, sys
from pathlib import Path
p = Path(sys.argv[1])
assert json.loads((p / "runtime.json").read_text())["object_normalized_match"]
functions = json.loads((p / "functions.json").read_text())
assert functions and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
def query(flag, path):
    r = subprocess.run(["modprobe", flag, path], capture_output=True, text=True)
    if r.returncode and "No data available" not in r.stderr:
        raise RuntimeError(r.stderr)
    return sorted(r.stdout.splitlines())
assert query("--show-modversions", sys.argv[2]) == query("--show-modversions", sys.argv[3])
assert query("--show-exports", sys.argv[2]) == query("--show-exports", sys.argv[3])
deps = lambda x: set(filter(None, subprocess.check_output(["modinfo", "-F", "depends", x], text=True).strip().split(",")))
assert deps(sys.argv[2]) == deps(sys.argv[3])
PY
"$TEST_PYTHON" "$ROOT/tools/test_rproc_qcom_common.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed."
