#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline source-link audit. All build outputs are placed in a new directory.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${CLANG_BIN:?}"
: "${PREPARED_QCACLD:?}" "${CNSS2_KO:?}" "${CNSS2_SUMMARY:?}" "${PROVIDER_BUILDS:?}"
: "${EXTRA_PROVIDER_BUILDS:?}" "${CFG80211_KO:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
out=$(realpath "$OUT")
export PATH="$CLANG_BIN:$PATH"
manifest="$root/references/nx809j-qcacld3-source-link/kernel-objects.json"
cp -a --reflink=auto "$KERNEL_OUT" "$out/kernel-out"
"$TEST_PYTHON" - "$KERNEL_SOURCE" "$manifest" > "$out/targets.txt" <<'PY'
import hashlib,json,sys
from pathlib import Path
kernel,manifest=map(Path,sys.argv[1:])
for obj,row in json.loads(manifest.read_text()).items():
    for src,item in [(row["source"],row), *row.get("included_sources",{}).items()]:
        if hashlib.sha256((kernel/src).read_bytes()).hexdigest() != item["sha256"]:
            raise SystemExit("Kernel source hash mismatch: "+src)
    print(obj)
PY
mapfile -t targets < "$out/targets.txt"
make -C "$KERNEL_SOURCE" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-4}" "${targets[@]}" > "$out/kernel-build.log" 2>&1
"$TEST_PYTHON" "$root/tools/audit_qcacld3_cfg80211.py" --stock-dir "$STOCK_DIR" \
  --candidate "$CFG80211_KO" --kernel-source "$KERNEL_SOURCE" \
  --source-manifest "$root/references/nx809j-wireless-stack/sources.json" --output "$out/cfg80211-audit.json"
providers=()
for n in cnss_prealloc cnss_utils qmi_helpers; do
    d="$PROVIDER_BUILDS/$n"
    providers+=(--verified-provider "$n=$d/module/$n.ko=$d/report.json")
done
for n in qcom_iommu_util qcom_va_minidump cnss_nl; do
    d="$EXTRA_PROVIDER_BUILDS/$n"
    providers+=(--verified-provider "$n=$d/module/$n.ko=$d/report.json")
done
ipa=()
if [[ -n "${IPA_BUILD:-}" ]]; then
    ipa_build=$(realpath "$IPA_BUILD")
    ipa+=(--ipa-object-root "$ipa_build/source/drivers/platform/msm/ipa"
          --ipa-source-root "$ipa_build/source"
          --ipa-manifest "$root/references/oneplus-sm8850-dataipa-c368/manifest.json"
          --ipa-audit "$ipa_build/audit.json")
fi
if [[ -n "${IPA_FULL_BUILD:-}" ]]; then
    [[ -n "${IPA_BUILD:-}" ]] || { echo "IPA_BUILD required" >&2; exit 1; }
    ipa_full=$(realpath "$IPA_FULL_BUILD")
    ipa+=(--ipa-full-ko "$ipa_full/source/drivers/platform/msm/ipa/ipam.ko"
          --ipa-full-source "$ipa_full/source" --ipa-full-audit "$ipa_full/audit.json")
fi
last=()
if [[ -n "${LAST_PROVIDER_BUILD:-}" ]]; then
    last_build=$(realpath "$LAST_PROVIDER_BUILD")
    last+=(--last-build "$last_build" --last-audit "$last_build/audit.json")
fi
"$TEST_PYTHON" "$root/tools/prepare_qcacld3_source_link.py" --stock-dir "$STOCK_DIR" \
  --cnss2 "$CNSS2_KO" --cnss2-summary "$CNSS2_SUMMARY" --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$out/kernel-out" --kernel-manifest "$manifest" --cfg80211 "$CFG80211_KO" \
  --cfg80211-audit "$out/cfg80211-audit.json" --output "$out/providers.symvers" \
  --report "$out/providers.json" "${providers[@]}" "${ipa[@]}" "${last[@]}"
export NX_QCACLD_CHANNEL_WIDTH_LIMIT=1 NX_QCACLD_CONFIG132=1 NX_QCACLD_CONFIG_ENUM132=1
export NX_QCACLD_STOCK_DEFAULTS=1 NX_QCACLD_MICODE_DP_LAYOUT=1 NX_QCACLD_PREALLOC_RETRY=1
export NX_QCACLD_LAPB_GUARD=1 NX_QCACLD_COUNTRY_OPM=1 NX_QCACLD_EHT_SECURITY_ZTE=1
export NX_QCACLD_CHAIN_MASK_ZTE=1 NX_QCACLD_SEPARATE_LIM=1 NX_QCACLD_SEPARATE_SME=1
export NX_QCACLD_MAX_CLIENTS=32 NX_QCACLD_STOCK_PROFILE_LAYOUT=1
export NX_QCACLD_STOCK_MODULE="$STOCK_DIR/qca_cld3_peach_v2.ko"
bash "$root/tools/build_qcacld_vendor_limit_full.sh" "$PREPARED_QCACLD" "$KERNEL_SOURCE" \
  "$out/kernel-out" "$CLANG_BIN" "$out/providers.symvers" "$out/qca-build" "${JOBS:-4}"
ko="$out/qca-build/source/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
stock="$STOCK_DIR/qca_cld3_peach_v2.ko"
"$TEST_PYTHON" "$root/tools/compare_qcacld3_baseline.py" --stock "$stock" --candidate "$ko" > "$out/baseline.json"
"$TEST_PYTHON" - "$out/baseline.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d["imports"] == dict(stock_count=595,candidate_count=595,matching=595,stock_only=0,candidate_only=0,crc_differences=0)
assert all(d["metadata_matches"].values())
PY
"$TEST_PYTHON" "$root/tools/compare_qcacld3_relocations.py" --stock "$stock" --candidate "$ko" \
  --differences "$out/differences.json" > "$out/relocations.json"
"$TEST_PYTHON" "$root/tools/test_qcacld3_chain_mask_arm64.py" --stock "$stock" --candidate "$ko" \
  --summary --require-match > "$out/chain-mask.json"
if [[ ${NX_QCACLD_DEEP_AUDIT:-0} == 1 ]]; then
  "$TEST_PYTHON" "$root/tools/triage_qcacld3_source_link.py" --stock "$stock" --candidate "$ko" \
    --report "$out/relocations.json" --differences "$out/differences.json" --output "$out/triage.json"
  "$TEST_PYTHON" "$root/tools/prove_qcacld3_branch_targets.py" --stock "$stock" --candidate "$ko" \
    --triage "$out/triage.json" --objdump "$CLANG_BIN/llvm-objdump" --output "$out/branches.json"
  "$TEST_PYTHON" "$root/tools/audit_qcacld3_line_arguments.py" --stock "$stock" --candidate "$ko" \
    --output "$out/line-arguments.json"
  "$TEST_PYTHON" "$root/tools/prove_qcacld3_wmm_table.py" --stock "$stock" --candidate "$ko" \
    --objdump "$CLANG_BIN/llvm-objdump" --output "$out/wmm-table.json"
  "$TEST_PYTHON" "$root/tools/prove_qcacld3_numbered_bss.py" --stock "$stock" --candidate "$ko" \
    --output "$out/numbered-bss.json"
  "$TEST_PYTHON" "$root/tools/audit_qcacld3_source_paths.py" --candidate "$ko" \
    --source-root "$out/qca-build/source" --output "$out/paths.json"
fi
echo "Offline diagnostic only. No device operations. Output $out"
