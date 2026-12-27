#!/usr/bin/env python3
"""Build a local, hash-checked NX769J reference for static comparison only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile

from audit_zte_power_supply_abi import versions, sha256
from trace_zte_power_supply_types import records

ROOT = Path(__file__).resolve().parents[1]
SUPPLY = "drivers/vendor/common/power/zte_supply/"
HEADER = "include/vendor/common/zte_power_supply.h"
UEVENT = ("zte_power_supply_uevent(struct device *dev",
          "zte_power_supply_uevent(const struct device *dev")
# Minimal 6.12 API and compiler updates. No edits to any exported type or prototype.
EDITS = {
    HEADER: [UEVENT],
    SUPPLY + "zte_power_supply_core.c": [
        ("desc->properties[i] == POWER_SUPPLY_PROP_USB_TYPE",
         "(int)desc->properties[i] == POWER_SUPPLY_PROP_USB_TYPE"),
        ("class_create(THIS_MODULE, ", "class_create("),
    ],
    SUPPLY + "zte_power_supply_sysfs.c": [
        UEVENT,
        ("psp == POWER_SUPPLY_PROP_TYPE", "(int)psp == POWER_SUPPLY_PROP_TYPE"),
        ("array_size:%d", "array_size:%zu"),
        ("add_prop_uevent(dev, env", "add_prop_uevent((struct device *)dev, env"),
    ],
}


def prepare(source, output):
    manifest = json.loads((ROOT / "references/zte-nx769j/official.json").read_text())
    hashes = {row["name"]: row["sha256"] for row in manifest["files"]}
    for name, changes in EDITS.items():
        raw = (source / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != hashes["kernel_platform/msm-kernel/" + name]:
            raise ValueError(f"NX769J source hash mismatch for {name}")
        text = raw.decode()
        for before, after in changes:
            if text.count(before) != 1:
                raise ValueError(f"Unexpected source pattern in {name}")
            text = text.replace(before, after)
        dest = output / (name if name == HEADER else Path(name).name)
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text(text)
    (output / "Makefile").write_text(
        "obj-m := zte_power_supply.o\n"
        "zte_power_supply-objs := zte_power_supply_core.o zte_power_supply_sysfs.o\n"
        "ccflags-y += -I$(src)/include\n")


def functions(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        for symbol in elf.get_section_by_name(".symtab").iter_symbols():
            if (symbol["st_info"]["type"] != "STT_FUNC" or not symbol["st_size"]
                    or not isinstance(symbol["st_shndx"], int)):
                continue
            section = elf.get_section(symbol["st_shndx"]).data()
            start = symbol["st_value"]
            if symbol.name in result or start + symbol["st_size"] > len(section):
                raise ValueError(f"Ambiguous or invalid function {symbol.name}")
            result[symbol.name] = section[start:start + symbol["st_size"]]
    return result


def compare(stock, other):
    exports = versions(stock, "--show-exports")
    generated = versions(other, "--show-exports")
    first, second = functions(stock), functions(other)
    return {
        "sha256": sha256(other),
        "export_count": len(generated),
        "matching_export_crcs": sum(generated.get(n) == v for n, v in exports.items()),
        "identical_exports": exports == generated,
        "identical_import_versions": versions(stock, "--show-modversions") ==
                                     versions(other, "--show-modversions"),
        "same_named_function_bytes": sum(first[n] == second.get(n) for n in first),
        "different_or_missing": sorted(n for n in first if first[n] != second.get(n)),
        "additional_functions": sorted(second.keys() - first.keys()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("msm-kernel", "kernel-source", "kernel-out", "stock", "candidate", "out"):
        parser.add_argument("--" + option, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = args.stock.resolve(), args.candidate.resolve()
    filtered = candidate.parent.parent / "kernel-filtered.symvers"
    expected = versions(stock, "--show-exports")
    if len(expected) != 28 or any(row.split()[1] in expected
                                  for row in filtered.read_text().splitlines() if row.strip()):
        parser.error("Expected 28 exports absent from the diagnostic input")
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    prepare(args.msm_kernel, out)
    with (out / "build.log").open("w") as log:
        subprocess.run(["make", "-C", args.kernel_source.resolve(), f"O={args.kernel_out.resolve()}",
                        "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
                        f"M={out}", "KBUILD_SYMTYPES=1", f"KBUILD_EXTRA_SYMBOLS={filtered}",
                        "modules"], check=True, stdout=log, stderr=subprocess.STDOUT)
    gen = args.kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    expansions = []
    objects = (out / "zte_power_supply_core.o", candidate.with_suffix(".o"))
    for obj in objects:
        p = subprocess.run([gen, "--stable", "--dump-versions", obj], capture_output=True,
                           input="\n".join(sorted(expected)) + "\n", text=True, check=True)
        result = records(p.stderr)
        if result.keys() != expected.keys():
            raise ValueError("Incomplete expanded type comparison")
        expansions.append(result)
    symtypes = [records(o.with_suffix(".symtypes").read_text()) for o in objects]
    report = {
        "stock_sha256": sha256(stock),
        "stock_named_functions": len(functions(stock)),
        "nx769j_port": compare(stock, out / "zte_power_supply.ko"),
        "nx809j_candidate": compare(stock, candidate),
        "matching_expanded_types": sum(expansions[0][n] == expansions[1][n] for n in expected),
        "identical_symtypes": symtypes[0] == symtypes[1],
        "symtypes_records": [len(s) for s in symtypes],
        "limitations": [
            "The NX769J is a different phone. The port is for static comparison only.",
            "Function bytes in relocatable ELF files exclude relocation targets and runtime patching.",
            "Identical bytes do not prove behavior. Different bytes do not necessarily change behavior.",
            "Both builds use the same diagnostic input for imported kernel symbols.",
        ],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))
    if (not report["identical_symtypes"] or report["matching_expanded_types"] != 28
            or not all(report[k]["identical_exports"] for k in ("nx769j_port", "nx809j_candidate"))):
        raise SystemExit("Reference comparison differs")


if __name__ == "__main__":
    main()
