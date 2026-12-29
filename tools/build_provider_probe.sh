#!/usr/bin/env bash
# Build a diagnostic provider from pinned sources. Never loads a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${MANIFEST:?}" "${STOCK:?}" "${OUT:?}" "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$MANIFEST" "$STOCK" "$OUT" <<'PY'
import hashlib, json, pathlib, shutil, subprocess, sys
root, manifest, stock, out = map(pathlib.Path, sys.argv[1:])
m = json.loads(manifest.read_text())
if hashlib.sha256(stock.read_bytes()).hexdigest() != m["stock_sha256"]:
    raise SystemExit("Unexpected stock module")
for e in m.get("donor_sources", []) + m["sources"]:
    source = root / e["local_path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != e["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(source))
    if "kernel_path" in e:
        dest = out / "module" / e["kernel_path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
for e in m.get("source_replacements", []):
    dest = out / "module" / e["kernel_path"]
    data = dest.read_bytes()
    before, after = e["before"].encode(), e["after"].encode()
    if data.count(before) != 1:
        raise SystemExit("Replacement must match once")
    dest.write_bytes(data.replace(before, after))
shutil.copyfile(root / m["makefile"], out / "module/Makefile")
versions = subprocess.check_output(["modprobe", "--show-modversions", str(stock)], text=True)
(out / "diagnostic.symvers").write_text("".join(
    f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
    for crc, name in (line.split() for line in versions.splitlines())))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" \
 KBUILD_EXTRA_SYMBOLS="$OUT/diagnostic.symvers" KBUILD_MODPOST_WARN=1 -j1 modules > "$OUT/build.log" 2>&1
MODULE=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["module"])' "$MANIFEST")
CANDIDATE="$OUT/module/$MODULE.ko"
for tool in compare_ledtrig_functions compare_module_runtime compare_arm64_function_branches; do
 "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/$tool.json"
done
python3 - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json, pathlib, subprocess, sys
out, stock, candidate = map(pathlib.Path, sys.argv[1:])
def exports(path):
    lines = subprocess.check_output(["modprobe", "--show-exports", str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in lines.splitlines())}
a, b = exports(stock), exports(candidate)
branches = json.loads((out / "compare_arm64_function_branches.json").read_text())
runtime = json.loads((out / "compare_module_runtime.json").read_text())
report = dict(scope="Diagnostic import CRCs. Offline probe only, no device testing.",
              stock_functions=branches["stock_functions"], raw_matches=branches["raw_matches"],
              branch_normalized_matches=branches["branch_normalized_matches"],
              unresolved_functions=branches["unresolved_functions"], stock_exports=len(a),
              matching_export_crcs=sum(b.get(name) == crc for name, crc in a.items()),
              normalized_runtime_match=runtime["object_normalized_match"], signed=False)
(out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report))
PY
