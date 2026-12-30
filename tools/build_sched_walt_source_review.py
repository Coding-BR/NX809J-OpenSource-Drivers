#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build a partial SM8850 sched-walt object for offline source comparison."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/nx809j-sched-walt-source-review"
OLD = "#if (!IS_ENABLED(CONFIG_OPLUS_FEATURE_SCHED_EXT))\n\tif (!cluster->enable)\n#else\n\tif (!cluster->enable || scx_enabled())\n\t\treturn cluster->num_cpus;\n#endif"
NEW = "#if (!IS_ENABLED(CONFIG_OPLUS_FEATURE_SCHED_EXT))\n\tif (!cluster->enable)\n#else\n\tif (!cluster->enable || scx_enabled())\n#endif\n\t\treturn cluster->num_cpus;"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def elf_info(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        return {
            "function_symbols": sum(s["st_info"]["type"] == "STT_FUNC"
                                    and isinstance(s["st_shndx"], int) for s in symbols),
            "undefined": {s.name for s in symbols if s.name and s["st_shndx"] == "SHN_UNDEF"},
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    config = json.loads((REF / "build.json").read_text())
    manifest = json.loads((REF / "source-manifest.json").read_text())
    if sha(a.stock) != config["stock_sha256"]:
        raise SystemExit("Stock hash mismatch")
    compiler = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    if config["clang_build"] not in compiler:
        raise SystemExit("Required Android Clang build unavailable")
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage = out / "source"
    for entry in manifest["files"]:
        source = ROOT / entry["local_path"]
        if sha(source) != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + entry["path"])
        dest = stage / entry["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    walt = stage / "kernel/sched/walt"
    ctl = walt / "core_ctl.c"
    text = ctl.read_text()
    if text.count(OLD) != 1:
        raise SystemExit("Unexpected core_ctl source")
    ctl.write_text(text.replace(OLD, NEW))
    names = config["module_sources"]
    if not all(re.fullmatch(r"[a-z0-9_-]+", n) for n in names):
        raise SystemExit("Invalid source list")
    (walt / "Makefile").write_text(
        "obj-m += sched-walt.o\n"
        "sched-walt-y := " + " ".join(n + ".o" for n in names) + "\n"
        f"ccflags-y += -I$(src) -I$(src)/.. -I$(src)/../../../include -I{a.kernel_source.resolve()} "
        f"-I{a.kernel_source.resolve()}/kernel/sched -DCONFIG_SCHED_WALT=1 -Wno-error=unused-function\n")
    build = out / "kernel-out"
    shutil.copytree(a.kernel_out, build, symlinks=True)
    command = ["make", "-j4", "-C", str(a.kernel_source.resolve()), "O=" + str(build),
               "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
               "KBUILD_SYMTYPES=1", "CONFIG_DEBUG_INFO_BTF=",
               "CONFIG_DEBUG_INFO_BTF_MODULES=", "M=" + str(walt), "sched-walt.o"]
    with (out / "build.log").open("w") as log:
        subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = walt / "sched-walt.o"
    stock_info, candidate_info = elf_info(a.stock), elf_info(obj)
    functions = inspect(str(a.stock))
    candidate = inspect(str(obj))
    common = functions.keys() & candidate.keys()
    raw = sorted(n for n in common if functions[n]["raw_sha256"] == candidate[n]["raw_sha256"])
    normalized = sorted(n for n in common if
                        functions[n]["normalized_internal_calls_sha256"] ==
                        candidate[n]["normalized_internal_calls_sha256"])
    branch_matches = sorted(n for n in common if functions[n]["external_branches"] ==
                            candidate[n]["external_branches"] and
                            functions[n]["indirect_calls"] == candidate[n]["indirect_calls"])
    stock_exports = dict((n, c) for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-exports", str(a.stock.resolve())], text=True).splitlines()))
    exports = {}
    for name in names:
        cmd = (walt / ("." + name + ".o.cmd")).read_text()
        for symbol, crc in re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M):
            if symbol in exports and exports[symbol] != crc:
                raise SystemExit("Conflicting export CRC: " + symbol)
            exports[symbol] = crc
    report = {
        "state": "partial_object_diagnostic", "device_test": False, "installed": False,
        "stock_sha256": sha(a.stock), "object_sha256": sha(obj),
        "source_manifest_sha256": sha(REF / "source-manifest.json"),
        "build_config_sha256": sha(REF / "build.json"), "compiler": compiler,
        "stock_function_symbols": stock_info["function_symbols"],
        "candidate_function_symbols": candidate_info["function_symbols"],
        "stock_unique_function_names": len(functions), "candidate_unique_function_names": len(candidate),
        "shared_function_names": len(common), "raw_matches": len(raw),
        "normalized_internal_call_matches": len(normalized),
        "raw_and_branch_matches": len(set(raw) & set(branch_matches)),
        "normalized_and_branch_matches": len(set(normalized) & set(branch_matches)),
        "stock_only_functions": sorted(functions.keys() - candidate.keys()),
        "candidate_only_functions": sorted(candidate.keys() - functions.keys()),
        "raw_differences": sorted(functions.keys() - set(raw)),
        "normalized_differences": sorted(functions.keys() - set(normalized)),
        "stock_only_imports": sorted(stock_info["undefined"] - candidate_info["undefined"]),
        "candidate_only_imports": sorted(candidate_info["undefined"] - stock_info["undefined"]),
        "stock_export_crcs": stock_exports, "source_export_crcs": exports,
        "matching_stock_export_crcs": sum(exports.get(n) == c for n, c in stock_exports.items()),
        "sched_walt_oscillate": {
            "raw_match": "sched_walt_oscillate" in raw,
            "source_crc": exports.get("sched_walt_oscillate"),
            "stock_crc": stock_exports.get("sched_walt_oscillate")},
        "limitations": [
            "Linked relocatable object only. No verified loadable module or complete import CRC audit.",
            "Source comparison by unique function name collapses duplicate symbol names.",
            "Raw code hashes and branch counts do not prove data, relocation or runtime equivalence.",
            "Nubia-specific scheduler functions and tracepoints remain missing.",
            "Optional WALT stats and OPLUS features are disabled. The core_ctl conditional was corrected."
        ]
    }
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("state", "raw_matches",
          "normalized_internal_call_matches", "matching_stock_export_crcs")}, sort_keys=True))


if __name__ == "__main__":
    main()
