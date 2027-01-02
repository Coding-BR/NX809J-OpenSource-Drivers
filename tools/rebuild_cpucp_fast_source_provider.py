#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild CPUCP FAST using a source-built, still-partial WALT provider."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-cpucp-fast-source-abi"
STOCK = "aeadb478eac0095face803846ef7c55813c840851488fef5208dfa7045e8d4b1"
CONFIG = "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b"
WALT = "984a49072bb966135fdb2247239476e071af51a3ae7967eed8826f6ad502549a"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel", "kernel-out", "clang-bin", "stock", "kernel-crcs", "walt-object",
                 "walt-report", "walt-stock", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    for name, value in vars(a).items():
        setattr(a, name, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in " ()"):
        p.error("Use a new output path without spaces or parentheses")
    if sha(a.stock) != STOCK or sha(a.kernel_out / ".config") != CONFIG or sha(a.walt_object) != WALT:
        p.error("Unexpected stock, kernel configuration or WALT object")
    report = json.loads(a.walt_report.read_text())
    check = report["sched_walt_oscillate"]
    if (report["object_sha256"] != WALT or sha(a.walt_stock) != report["stock_sha256"]
            or not check["raw_match"] or check["source_crc"] != check["stock_crc"]):
        p.error("WALT source comparison failed")
    cmd = a.walt_object.parent / ".walt_lb.o.cmd"
    matches = re.findall(r"^#SYMVER sched_walt_oscillate (0x[0-9a-f]+)$", cmd.read_text(), re.M)
    if matches != [check["source_crc"]]:
        p.error("WALT source CRC differs")
    imports = dict((n, c) for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(a.stock)], text=True).splitlines()))
    if imports.get("sched_walt_oscillate") != matches[0]:
        p.error("WALT import CRC differs")
    plan = json.loads((REF / "device-kernel-crc-plan-20270102.json").read_text())
    expected = {n: c for obj in plan["objects"] for n, c in obj["symbols"].items()}
    kr = [l.split("\t") for l in a.kernel_crcs.read_text().splitlines()]
    if {r[1]: r[0] for r in kr} != expected or len(kr) != len(expected):
        p.error("Kernel CRC plan differs")
    if {**expected, "sched_walt_oscillate": matches[0]} != imports:
        p.error("Import coverage differs")
    sources = json.loads((REF / "sources.json").read_text())
    for entry in sources:
        if sha(ROOT / entry["path"]) != entry["sha256"]:
            p.error("Source hash differs")
    env = os.environ.copy()
    env["PATH"] = str(a.clang_bin) + os.pathsep + env["PATH"]
    env["LD_LIBRARY_PATH"] = str(a.clang_bin.parent / "lib") + os.pathsep + env.get("LD_LIBRARY_PATH", "")
    a.output.mkdir(parents=True)
    # modpost identifies the export class in the linked source object. Its
    # object-only CRC is zero, so the Kbuild-generated SYMVER above is used.
    with tempfile.TemporaryDirectory(dir=a.output) as tmp:
        t = Path(tmp)
        (t / "vmlinux.o").symlink_to(a.walt_object)
        (t / ".vmlinux.objs").write_text(str(a.walt_object) + "\n")
        subprocess.run([str(a.kernel_out / "scripts/mod/modpost"), "-M", "-m", "-o",
                        "Module.symvers", "vmlinux.o"], cwd=t, check=True, capture_output=True)
        export = [l.split("\t") for l in (t / "Module.symvers").read_text().splitlines()
                  if l.split("\t")[1] == "sched_walt_oscillate"]
    if len(export) != 1 or export[0][3:] != ["EXPORT_SYMBOL_GPL", ""]:
        p.error("Unexpected WALT export class")
    symvers = a.output / "providers.symvers"
    symvers.write_text(a.kernel_crcs.read_text() + "\t".join(
        [matches[0], "sched_walt_oscillate", "sched-walt", export[0][3], export[0][4]]) + "\n")
    modules = []
    for label in ("a", "b"):
        folder = a.output / label
        folder.mkdir()
        ko, module = folder / "kernel-out", folder / "module"
        shutil.copytree(a.kernel_out, ko, symlinks=True)
        module.mkdir()
        for name in ("Makefile", "cpucp_fast.c", "walt.h"):
            shutil.copyfile(ROOT / "drivers/cpucp_fast" / name, module / name)
        conf = ko / ".config"
        text = conf.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error("Unexpected local version")
        conf.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        base = ["make", "-C", str(a.kernel), "O=" + str(ko), "ARCH=arm64", "LLVM=1"]
        flags = (f"-fmacro-prefix-map={module}=../soc-repo/drivers/soc/qcom "
                 f"-fdebug-prefix-map={module}=../soc-repo/drivers/zte -fdebug-prefix-map={ko}=../nx809j-kernel-out")
        for stage, args in (("sync", ["syncconfig"]), ("prepare", ["prepare"]),
                            ("module", ["KBUILD_GENDWARFKSYMS_STABLE=1", "KBUILD_SYMTYPES=1",
                                        "CONFIG_DEBUG_INFO_BTF=", "CONFIG_DEBUG_INFO_BTF_MODULES=",
                                        "M=" + str(module), "KBUILD_EXTRA_SYMBOLS=" + str(symvers),
                                        "KCFLAGS=" + flags, "modules"])):
            with (folder / (stage + ".log")).open("w") as log:
                subprocess.run(base + args, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
        modules.append(module / "cpucp_fast.ko")
    hashes = [sha(m) for m in modules]
    if hashes[0] != hashes[1]:
        raise SystemExit("Independent builds differ")
    for label, tool, opts in (("functions", "compare_ledtrig_functions.py", []),
                              ("runtime", "compare_module_runtime.py", ["--codetag-lines"]),
                              ("versions", "compare_module_versions.py", []),
                              ("metadata", "compare_module_metadata.py", []),
                              ("kcfi", "compare_module_kcfi.py", [])):
        result = subprocess.check_output([sys.executable, str(ROOT / "tools" / tool),
                                          "--stock", str(a.stock), "--candidate", str(modules[0]), *opts], text=True)
        (a.output / (label + ".json")).write_text(result)
    result = {"stock_sha256": STOCK, "build_sha256": hashes, "identical": True,
              "walt_object_sha256": WALT, "walt_export_crc": matches[0],
              "provider_status": "partial_object_diagnostic", "device_test": False,
              "limits": ["WALT has unresolved functions and imports. No loadable WALT module was validated."]}
    (a.output / "build-review.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
