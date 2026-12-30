#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile pinned DWC3 MSM sources as an offline ARM64 object and compare them."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "references/nx809j-dwc3-msm-source-probe"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def undefined(path):
    lines = subprocess.check_output(["nm", "-u", str(path)], text=True).splitlines()
    return {line.split()[-1] for line in lines} - {"__this_module"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--variant", choices=("oneplus", "lineage", "zte-online"), default="oneplus")
    args = parser.parse_args()
    inputs = json.loads((REFERENCE / "build-inputs.json").read_text())
    if sha(args.stock) != inputs["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    if sha(args.kernel_out / ".config") != inputs["kernel_config_sha256"]:
        raise SystemExit("Unexpected kernel configuration")
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    if inputs["clang_build"] not in compiler:
        raise SystemExit("Required Android Clang build is unavailable")
    headers = json.loads((REFERENCE / "kernel-headers.json").read_text())
    for entry in headers:
        if sha(args.kernel_source / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel header mismatch: " + entry["kernel_path"])
    base_variant = "oneplus" if args.variant == "zte-online" else args.variant
    sources = [e for e in json.loads((REFERENCE / "sources.json").read_text())
               if e["variant"] == base_variant]
    for entry in sources:
        if sha(REFERENCE / entry["path"]) != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])

    output = args.output.resolve()
    output.mkdir()
    module = output / "module"
    module.mkdir()
    for entry in sources:
        dest = module / entry["target"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REFERENCE / entry["path"], dest)
    if args.variant == "zte-online":
        patch = REFERENCE / "nx809j-online-control.patch"
        if sha(patch) != inputs["online_patch_sha256"]:
            raise SystemExit("Online control patch hash mismatch")
        subprocess.run(["patch", "--batch", "--forward", "-p1", "-i", str(patch)],
                       cwd=module, check=True)
    (module / "Makefile").write_text(
        "obj-m += dwc3_msm.o\n"
        "dwc3_msm-y := dwc3-msm-core.o dwc3-msm-ops.o debug_ipc.o\n")
    kernel_out = output / "kernel-out"
    shutil.copytree(args.kernel_out, kernel_out, symlinks=True)
    kernel = args.kernel_source.resolve()
    defines = " ".join("-D" + name + "=1" for name in inputs["config_defines"])
    flags = (f"-I{module}/include -I{kernel} {defines} "
             "-Wno-error=macro-redefined -Wno-error=shift-count-overflow")
    command = ["make", "-C", str(kernel), "O=" + str(kernel_out), "ARCH=arm64",
               "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
               "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
               "M=" + str(module), "KCFLAGS=" + flags, "dwc3_msm.o"]
    with (output / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    candidate = module / "dwc3_msm.o"
    for script, name in (("compare_ledtrig_functions.py", "functions.json"),
                         ("compare_module_kcfi.py", "kcfi.json")):
        with (output / name).open("w") as stream:
            result = subprocess.run([str(args.test_python), str(ROOT / "tools" / script),
                                     "--stock", str(args.stock.resolve()),
                                     "--candidate", str(candidate)], stdout=stream)
        if result.returncode:
            # The KCFI comparator returns 1 when it reports differing tags.
            if (script != "compare_module_kcfi.py" or result.returncode != 1
                    or not json.loads((output / name).read_text())["differences"]):
                raise SystemExit("Comparison failed: " + script)
    functions = json.loads((output / "functions.json").read_text())
    shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
    def matches(field):
        return sum(v["stock"][field] == v["candidate"][field]
                   and v["direct_external_branches_match"] for v in shared)
    old, new = undefined(args.stock), undefined(candidate)
    kcfi = json.loads((output / "kcfi.json").read_text())
    report = {
        "variant": args.variant, "state": "source_object_probe",
        "device_test": False, "module_built": False, "stock_sha256": sha(args.stock),
        "object_sha256": sha(candidate), "compiler": compiler,
        "kernel_config_sha256": inputs["kernel_config_sha256"],
        "stock_functions": sum(bool(v["stock"]) for v in functions.values()),
        "candidate_functions": sum(bool(v["candidate"]) for v in functions.values()),
        "shared_functions": len(shared),
        "raw_and_external_branch_matches": matches("raw_sha256"),
        "normalized_and_external_branch_matches": matches("normalized_internal_calls_sha256"),
        "shared_kcfi_tags": kcfi["shared_tag_count"], "kcfi_differences": kcfi["differences"],
        "stock_only_functions": sorted(n for n, v in functions.items() if v["stock"] and not v["candidate"]),
        "candidate_only_functions": sorted(n for n, v in functions.items() if v["candidate"] and not v["stock"]),
        "stock_undefined_names": len(old), "candidate_undefined_names": len(new),
        "stock_only_undefined_names": sorted(old - new),
        "candidate_only_undefined_names": sorted(new - old),
        "scope": "Relocatable object only. No module CRC, runtime or device validation.",
    }
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
