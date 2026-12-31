#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline source-linked comparison. No module loading or device access.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${PROVIDER_ROOT:?}"
: "${QRTR_KO:?}" "${QRTR_REPORT:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
manifest="$root/references/nx809j-qrtr-source-review/gunyah-kernel-sources.json"
mapfile -t targets < <(python3 - "$KERNEL_SOURCE" "$manifest" <<'PY'
import hashlib,json,sys
from pathlib import Path
kernel,manifest=map(Path,sys.argv[1:])
for source,row in json.loads(manifest.read_text()).items():
    assert hashlib.sha256((kernel/source).read_bytes()).hexdigest()==row['sha256'], source
    print(Path(source).with_suffix('.o'))
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "${targets[@]}" > "$OUT/kernel-build.log" 2>&1
args=(--provider "qrtr=$QRTR_KO=$QRTR_REPORT")
for name in gh_dbl gh_rm_drv qcom-scm; do
  args+=(--provider "$name=$PROVIDER_ROOT/provider-$name/module/$name.ko=$PROVIDER_ROOT/provider-$name/report.json")
done
"$TEST_PYTHON" "$root/tools/prepare_qrtr_gunyah_source_link.py" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" --manifest "$manifest" \
 --stock "$STOCK" --output "$OUT/providers.symvers" --report "$OUT/source-providers.json" "${args[@]}"
KERNEL_SOURCE="$KERNEL_SOURCE" KERNEL_OUT="$OUT/kernel-out" STOCK="$STOCK" \
 SYMVERS="$OUT/providers.symvers" OUT="$OUT/consumer" TEST_PYTHON="$TEST_PYTHON" \
 bash "$root/tools/build_qrtr_gunyah.sh" > "$OUT/consumer-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/compare_module_kcfi.py" --stock "$STOCK" \
 --candidate "$OUT/consumer/module/qrtr-gunyah.ko" > "$OUT/kcfi.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import hashlib,json,sys
from pathlib import Path
out=Path(sys.argv[1])
load=lambda p:json.loads((out/p).read_text())
functions=load("consumer/functions.json")
runtime=load("consumer/runtime.json")
versions=load("consumer/versions.json")
kcfi=load("kcfi.json")
sources=load("source-providers.json")
assert functions["match"] and functions["stock_symbols"] == 12
assert runtime["object_normalized_match"]
for name in ("imports","exports"):
    row=versions[name]
    assert not any(row[k] for k in ("stock_only","candidate_only","crc_differences")), name
assert versions["imports"]["stock_count"] == 58
assert not kcfi["differences"] and not kcfi["stock_only"] and not kcfi["candidate_only"]
assert len(sources["symbols"]) == 58
candidate=out/"consumer/module/qrtr-gunyah.ko"
report=dict(state="offline_source_linked_diagnostic",stock_sha256=versions["stock_sha256"],
            candidate_sha256=hashlib.sha256(candidate.read_bytes()).hexdigest(),
            function_count=12,matching_function_bytes=12,import_versions=58,export_versions=0,
            normalized_runtime_match=True,kcfi_prefixes=kcfi["shared_tag_count"],
            provider_counts={"source_built_kernel":45,"source_built_module_export":13},
            provider_limitations=["QRTR uses the stock-trace diagnostic variant, unsafe to unload."],
            device_installation=False,hardware_test=False,signed=False)
(out/"summary.json").write_text(json.dumps(report,indent=2)+"\n")
PY
