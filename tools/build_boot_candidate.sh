#!/usr/bin/env bash
# Build a registered boot-module candidate offline. Never load a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
MODULE=${1:?Pass a registered module name}
[[ "$MODULE" =~ ^[a-zA-Z0-9_-]+$ ]] || { echo "Invalid module name" >&2; exit 1; }
SCOPE=${CANDIDATE_SCOPE:-boot}
case "$SCOPE" in
 boot)
  MANIFEST="$ROOT/references/nx809j-boot-candidates/$MODULE.json"
  STOCK="${VENDOR_BOOT:?}/$MODULE.ko"
  INVENTORY_ARGS=(--boot-manifest "${BOOT_MANIFEST:?}")
  ;;
 vendor)
  MANIFEST="$ROOT/references/nx809j-vendor-candidates/$MODULE.json"
  STOCK="${VENDOR_DLK:?}/$MODULE.ko"
  INVENTORY_ARGS=(--vendor-inventory "$ROOT/inventory/vendor_dlkm.csv")
  ;;
 *) echo "Invalid candidate scope" >&2; exit 1 ;;
esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$MANIFEST" "$OUT" > "$OUT/kernel-targets.txt" <<'PY'
import hashlib, json, os, pathlib, re, shutil, sys
root, manifest, out = map(pathlib.Path, sys.argv[1:])
config = json.loads(manifest.read_text())
kernel_root = pathlib.Path(os.environ["KERNEL_SOURCE"])
for entry in config.get("included_kernel_sources", []):
    source = kernel_root / entry["kernel_path"]
    parent = kernel_root / entry["included_by"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Included kernel source hash mismatch: " + str(source))
    include = re.escape(str(source.relative_to(parent.parent)).encode())
    if not re.search(rb'^\s*#\s*include\s+"' + include + rb'"', parent.read_bytes(), re.MULTILINE):
        raise SystemExit("Kernel source inclusion not found: " + str(source))
for entry in config.get("donor_sources", []):
    source = root / entry["local_path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Donor source hash mismatch: " + str(source))
for entry in config["sources"]:
    source = root / entry["local_path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(source))
    target = out / "module" / entry["kernel_path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
for entry in config.get("source_replacements", []):
    path = entry["kernel_path"]
    if path not in {source["kernel_path"] for source in config["sources"]}:
        raise SystemExit("Replacement target is not a verified source: " + path)
    target = out / "module" / path
    data = target.read_bytes()
    before, after = entry["before"].encode(), entry["after"].encode()
    if data.count(before) != 1:
        raise SystemExit("Replacement does not match exactly once: " + path)
    target.write_bytes(data.replace(before, after))
shutil.copyfile(root / config["makefile"], out / "module/Makefile")
for entry in config["kernel_sources"]:
    if entry["symbols"]:
        print(pathlib.Path(entry["kernel_path"]).with_suffix(".o"))
for manifest_path in config.get("module_providers", {}).values():
    provider = json.loads((root / manifest_path).read_text())
    for entry in provider.get("verified_kernel_targets", []):
        print(pathlib.Path(entry["kernel_path"]).with_suffix(".o"))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
mapfile -t targets < "$OUT/kernel-targets.txt"
if (("${#targets[@]}" )); then
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
  -j1 "${targets[@]}" > "$OUT/build.log" 2>&1
fi
module_provider_args=()
if python3 -c 'import json,sys; sys.exit(not bool(json.load(open(sys.argv[1])).get("module_providers")))' "$MANIFEST"; then
 provider_stock_args=()
 if [[ -n "${VENDOR_DLK:-}" ]]; then
  provider_stock_args=(--vendor-dir "$VENDOR_DLK" --vendor-inventory "$ROOT/inventory/vendor_dlkm.csv")
 fi
 python3 "$ROOT/tools/build_module_export_providers.py" --root "$ROOT" --manifest "$MANIFEST" \
  --boot-manifest "${BOOT_MANIFEST:?}" --stock-dir "${VENDOR_BOOT:?}" "${provider_stock_args[@]}" --kernel-source "$KERNEL_SOURCE" \
  --kernel-out "$OUT/kernel-out" --output-dir "$OUT/module-providers" --report "$OUT/module-providers.json"
 module_provider_args=(--module-provider-report "$OUT/module-providers.json")
fi
python3 "$ROOT/tools/prepare_boot_candidate_symvers.py" --manifest "$MANIFEST" --stock "$STOCK" \
 "${INVENTORY_ARGS[@]}" --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" \
 --source-report "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-report "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-report "$ROOT/validation/ipc-kernel-provider-abis.json" \
 "${module_provider_args[@]}" --symvers "$OUT/providers.symvers" --output "$OUT/providers.json"
# Optional path normalization makes independent output directories comparable.
debug_map=""
if [[ "${NORMALIZE_BUILD_PATHS:-0}" = 1 ]]; then
 debug_map="-fdebug-prefix-map=$OUT=../nx809j-build"
fi
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo $debug_map" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
 -j1 modules >> "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/$MODULE.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
layout_args=()
if python3 -c 'import json,sys; sys.exit(not json.load(open(sys.argv[1])).get("layout_comparison", False))' "$MANIFEST"; then
 "$TEST_PYTHON" "$ROOT/tools/compare_aarch64_module_layout.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/layout.json"
 layout_args=(--layout "$OUT/layout.json")
fi
report_args=()
if python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(not (d.get("state") == "partial_diagnostic" and d.get("diagnostic_report") is True))' "$MANIFEST"; then
 report_args=(--allow-partial)
fi
python3 "$ROOT/tools/report_boot_candidate.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" --functions "$OUT/functions.json" --providers "$OUT/providers.json" \
 "${layout_args[@]}" "${report_args[@]}" --output "$OUT/report.json"
