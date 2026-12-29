#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a registered candidate with source-generated kernel CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path, option):
    result = subprocess.run(["modprobe", option, str(path)], text=True, capture_output=True)
    if result.returncode and not (not result.stdout and "No data available" in result.stderr):
        raise RuntimeError(result.stderr)
    return {name: crc for crc, name in (line.split() for line in result.stdout.splitlines())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "test-python", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--module", required=True)
    a = parser.parse_args()
    if not re.fullmatch(r"[a-z0-9_]+", a.module):
        raise SystemExit("Invalid module name")
    reference = ROOT / "references" / ("nx809j-" + a.module.replace("_", "-"))
    config = json.loads((reference / "diagnostic.json").read_text())
    kernel, out = a.kernel_source.resolve(), a.output.resolve()
    if sha(a.stock) != config["stock_sha256"]:
        raise SystemExit("Unexpected stock module")
    manifest = json.loads((reference / "kernel-providers.json").read_text())
    sources = json.loads((reference / "sources.json").read_text())
    for entry in manifest:
        if sha(kernel / entry["kernel_path"]) != entry["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + entry["kernel_path"])
    for entry in sources:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            raise SystemExit("Candidate source hash mismatch: " + entry["path"])
    out.mkdir()
    build = out / "kernel-out"
    shutil.copytree(a.kernel_out, build, symlinks=True)
    make = ["make", "-C", str(kernel), "O=" + str(build), "ARCH=arm64", "LLVM=1",
            "KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
            "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES="]

    def run(cmd, log):
        with (out / log).open("w") as stream:
            subprocess.run(cmd, stdout=stream, stderr=subprocess.STDOUT, check=True)

    targets = [str(Path(e["kernel_path"]).with_suffix(".o")) for e in manifest]
    run(make + ["-j1", *targets], "kernel-build.log")
    imports = versions(a.stock, "--show-modversions")
    found = {}
    for entry in manifest:
        obj = build / Path(entry["kernel_path"]).with_suffix(".o")
        generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$",
                                    obj.with_name("." + obj.name + ".cmd").read_text(), re.M))
        for name, crc in entry["symbols"].items():
            if generated.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name)
            if name in imports and imports[name] != crc:
                raise SystemExit("Stock CRC mismatch: " + name)
            found[name] = {"crc": crc, "source": entry["kernel_path"]}
    if set(found) != set(imports) | set(config["extra_imports"]):
        raise SystemExit("Kernel import coverage mismatch")
    symvers = out / "providers.symvers"
    symvers.write_text("".join(f"{v['crc']}\t{n}\tvmlinux\tEXPORT_SYMBOL\t\n"
                               for n, v in sorted(found.items())))
    module = out / "module"
    module.mkdir()
    for entry in sources:
        source = ROOT / entry["path"]
        shutil.copyfile(source, module / source.name)
    flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/zte "
             f"-fdebug-prefix-map={module}=../soc-repo/drivers/zte "
             f"-fdebug-prefix-map={build}=../nx809j-kernel-out")
    run(make + ["M=" + str(module), "KCFLAGS=" + flags, "KBUILD_EXTRA_SYMBOLS=" + str(symvers),
                "modules"], "module-build.log")
    candidate = module / (a.module + ".ko")
    actual = versions(candidate, "--show-modversions")
    if actual != {**imports, **{n: found[n]["crc"] for n in config["extra_imports"]}}:
        raise SystemExit("Unexpected candidate import set")
    exports_match = versions(candidate, "--show-exports") == versions(a.stock, "--show-exports")
    if not exports_match:
        raise SystemExit("Export CRC mismatch")
    for label, script, extra in (
        ("functions", "compare_ledtrig_functions.py", []),
        ("runtime", "compare_module_runtime.py", ["--codetag-lines", "--named-bss"]),
    ):
        with (out / (label + ".json")).open("w") as stream:
            subprocess.run([str(a.test_python), str(ROOT / "tools" / script), "--stock", str(a.stock),
                            "--candidate", str(candidate), *extra], stdout=stream, check=True)
    functions = json.loads((out / "functions.json").read_text())
    runtime = json.loads((out / "runtime.json").read_text())
    matches = sum(bool(v["stock"] and v["candidate"] and v["direct_external_branches_match"]
                       and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]) for v in functions.values())
    report = {"stock_sha256": sha(a.stock), "candidate_sha256": sha(candidate),
              "kernel_source_imports": len(imports), "additional_imports": config["extra_imports"],
              "export_versions_match": exports_match, "matching_raw_functions": matches,
              "function_count": len(functions), "normalized_runtime_match": runtime["object_normalized_match"],
              "state": "partial_diagnostic", "device_test": False,
              "scope": config["scope"]}
    if config.get("emulation_tool"):
        subprocess.run([str(a.test_python), str(ROOT / "tools" / config["emulation_tool"]),
                        "--stock", str(a.stock), "--candidate", str(candidate),
                        "--output", str(out / "emulation.json")],
                       stdout=subprocess.DEVNULL, check=True)
        emulation = json.loads((out / "emulation.json").read_text())
        report["emulation_cases"] = emulation["cases"]
        report["emulation_differences"] = len(emulation["differences"])
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
