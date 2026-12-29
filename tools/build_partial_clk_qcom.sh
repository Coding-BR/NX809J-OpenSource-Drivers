#!/usr/bin/env bash
# Build the full clock source probe with diagnostic import CRCs. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${OUT:?}" "${STOCK:?}" "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$OUT" "$STOCK" <<'PY'
import hashlib, json, pathlib, shutil, subprocess, sys
root, out, stock = map(pathlib.Path, sys.argv[1:])
m = json.loads((root / "references/nx809j-partial-candidates/clk-qcom.json").read_text())
if hashlib.sha256(stock.read_bytes()).hexdigest() != m["stock_sha256"]:
    raise SystemExit("Unexpected stock module")
for e in m.get("donor_sources", []) + m["sources"]:
    src = root / e["local_path"]
    if hashlib.sha256(src.read_bytes()).hexdigest() != e["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(src))
    if "kernel_path" in e:
        dst = out / "module" / e["kernel_path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
for e in m["source_replacements"]:
    dst = out / "module" / e["kernel_path"]
    data = dst.read_bytes()
    before, after = e["before"].encode(), e["after"].encode()
    if data.count(before) != 1:
        raise SystemExit("Replacement must match once")
    dst.write_bytes(data.replace(before, after))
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
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$OUT/module/clk-qcom.ko" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$OUT/module/clk-qcom.ko" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_arm64_function_branches.py" --stock "$STOCK" --candidate "$OUT/module/clk-qcom.ko" > "$OUT/branches.json"
python3 - "$OUT" "$STOCK" <<'PY'
import hashlib, json, pathlib, subprocess, sys
out, stock = map(pathlib.Path, sys.argv[1:])
f = json.loads((out / "functions.json").read_text())
def exports(path):
    lines = subprocess.check_output(["modprobe", "--show-exports", str(path)], text=True)
    return {name: crc for crc, name in (l.split() for l in lines.splitlines())}
a, b = exports(stock), exports(out / "module/clk-qcom.ko")
bad = [n for n, x in f.items() if x["stock"] and
       (not x["candidate"] or x["stock"]["raw_sha256"] != x["candidate"]["raw_sha256"])]
report = dict(stock_sha256=hashlib.sha256(stock.read_bytes()).hexdigest(),
              stock_function_count=sum(bool(x["stock"]) for x in f.values()),
              matching_function_bytes=sum(bool(x["stock"] and x["candidate"] and x["stock"]["raw_sha256"] == x["candidate"]["raw_sha256"]) for x in f.values()),
              mismatching_functions=bad, stock_export_count=len(a),
              matching_export_crcs=sum(b.get(n) == crc for n, crc in a.items()),
              normalized_runtime_match=json.loads((out / "runtime.json").read_text())["object_normalized_match"],
              signed=False, scope="Diagnostic import CRCs. Partial clock source probe. No device testing.")
branches = json.loads((out / "branches.json").read_text())
report.update(branch_comparison="validation/clk-qcom-branch-comparison.json",
              branch_normalized_matches=branches["branch_normalized_matches"],
              branch_unresolved_count=len(branches["unresolved_functions"]))
(out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
print(f"{report['matching_function_bytes']}/{report['stock_function_count']} functions, "
      f"{report['matching_export_crcs']}/{report['stock_export_count']} export CRCs")
PY
