#!/usr/bin/env python3
"""Reproduce the NX809J type investigation in isolated Kbuild directories.

No modpost inputs are needed for the three control objects. Use an independently
built candidate with its unstripped .o and kbuild .symtypes next to the .ko.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "variants/u30-reference/zte_power_supply"
ARRAY = "zte_power_supply_get_by_phandle_array"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def run(command, **kwargs):
    return subprocess.run(command, check=True, text=True, stdout=subprocess.PIPE, **kwargs)


def records(lines):
    result = {}
    for line in lines.splitlines():
        name, body = line.split(" ", 1)
        if name in result:
            raise ValueError(f"Duplicate record {name}")
        result[name] = body
    return result


def read_versions(obj, out, gen, stock, imports):
    names = re.findall(r"\b__export_symbol_(\w+)$", run(["nm", obj]).stdout, re.M)
    if len(names) != len(stock) or set(names) != stock.keys():
        raise ValueError("Object exports differ from the reference")
    proc = run([gen, "--stable", "--symtypes", out / "types.symtypes",
                "--dump-versions", obj], input="\n".join(sorted(names)) + "\n",
               stderr=subprocess.PIPE)
    (out / "expanded.txt").write_text(proc.stderr)
    (out / "versions.txt").write_text(proc.stdout)
    versions = dict(re.findall(r"^#SYMVER (\w+) (0x[0-9a-f]{8})$", proc.stdout, re.M))
    expanded = records(proc.stderr)
    types = records((out / "types.symtypes").read_text())
    if versions.keys() != stock.keys() or expanded.keys() != stock.keys():
        raise ValueError("Incomplete DWARF expansion")
    if types != records(obj.with_suffix(".symtypes").read_text()):
        raise ValueError("Kbuild and standalone symtypes differ")
    matches = sorted(n for n in stock if versions[n] == stock[n])
    result = {
        "matching_exports": len(matches),
        "matching_consumer_imports": sum(versions[n] == crc for n, crc in imports.items()),
        "mismatches": sorted(stock.keys() - set(matches)),
        "type_records": len(types),
        "expanded_sha256": digest(json.dumps(expanded, sort_keys=True).encode()),
        "versions": dict(sorted(versions.items())),
    }
    return result, types, expanded


def diff(old, new):
    return sorted(key for key in old.keys() | new.keys() if old.get(key) != new.get(key))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("kernel-source", "kernel-out", "candidate", "out"):
        parser.add_argument("--" + option, required=True, type=Path)
    parser.add_argument("--reference", type=Path,
                        default=ROOT / "validation/zte-power-supply-device-crcs.json")
    args = parser.parse_args()
    ref = json.loads(args.reference.read_text())
    stock = {n: v["file_crc"] for n, v in ref["exports"].items()}
    imports = {n: entry["requested"] for data in ref["consumers"].values()
               for n, entry in data.items()}
    if len(stock) != 28 or len(imports) != 6 or not imports.items() <= stock.items():
        parser.error("Expected 28 device CRCs and six corroborated consumer imports")
    candidate = args.candidate.resolve()
    kernel_out = args.kernel_out.resolve()
    gen = kernel_out / "scripts/gendwarfksyms/gendwarfksyms"
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for name in ("zte_power_supply.c", "zte_power_supply_types.h", "Makefile"):
        data = (SOURCE / name).read_bytes()
        if data != (candidate.parent / name).read_bytes():
            parser.error(f"Build copy differs from current source: {name}")
        hashes[name] = digest(data)
    source = (SOURCE / "zte_power_supply.c").read_text()
    # Recreate the earlier spellings only in control copies, never in the candidate.
    start = source.index("int " + ARRAY + "(")
    end = source.index("EXPORT_SYMBOL(" + ARRAY + ")", start)
    old_body = source[start:end]
    for fragment, earlier in (("**psy,", "**psy_array,"), ("!psy ||", "!psy_array ||"),
                              ("param.psy = psy;", "param.psy = psy_array;"),
                              ("psy[--param.psy_count]", "psy_array[--param.psy_count]")):
        if old_body.count(fragment) != 1:
            parser.error("Source changed, review control edits before comparing")
        old_body = old_body.replace(fragment, earlier)
    if source.count("#include <linux/thermal.h>") != 1:
        parser.error("Review the thermal header before comparing")
    old_param = source[:start] + old_body + source[end:]
    no_thermal = old_param.replace("#include <linux/thermal.h>\n", "")
    cases = {"control": no_thermal,
             "property_only": no_thermal.replace("#include <linux/power_supply.h>",
                                                 "#include <linux/property.h>\n#include <linux/power_supply.h>"),
             "thermal": old_param, "candidate": None}
    results, types, expanded = {}, {}, {}
    for case, content in cases.items():
        folder = out / case
        folder.mkdir()
        if content is not None:
            for name in ("zte_power_supply_types.h", "Makefile"):
                (folder / name).write_bytes((SOURCE / name).read_bytes())
            (folder / "zte_power_supply.c").write_text(content)
            obj = folder / "zte_power_supply.o"
            with (folder / "kbuild.log").open("w") as log:
                subprocess.run(["make", "-C", args.kernel_source.resolve(), f"O={kernel_out}",
                                "ARCH=arm64", "LLVM=1", "KBUILD_GENDWARFKSYMS_STABLE=1",
                                "KBUILD_SYMTYPES=1", f"M={folder}", obj.name],
                               check=True, stdout=log, stderr=subprocess.STDOUT)
        else:
            obj = candidate.with_suffix(".o")
        results[case], types[case], expanded[case] = read_versions(obj, folder, gen, stock, imports)

    # Read all exports from the final ELF independently of the DWARF calculation.
    lines = run(["modprobe", "--show-exports", candidate]).stdout.splitlines()
    elf = {name: crc for crc, name in (line.split() for line in lines)}
    if len(lines) != len(stock) or elf != results["candidate"]["versions"]:
        raise ValueError("Final ELF and DWARF disagree")
    differences = {}
    for old, new in (("control", "property_only"), ("control", "thermal"),
                     ("thermal", "candidate")):
        differences[old + "_to_" + new] = {
            "symtypes_changed_or_added": diff(types[old], types[new]),
            "changed_expansions": diff(expanded[old], expanded[new]),
        }
    metadata = {field: run(["modinfo", "-F", field, candidate]).stdout.strip()
                for field in ("name", "author", "version", "vermagic")}
    report = {
        "source_sha256": hashes, "compiler": run(["clang", "--version"]).stdout.splitlines()[0],
        "kernel_config_sha256": digest((kernel_out / ".config").read_bytes()),
        "gendwarfksyms_sha256": digest(gen.read_bytes()),
        "stock_sha256": ref["modules"]["zte_power_supply"]["sha256"],
        "candidate_sha256": digest(candidate.read_bytes()), "candidate_metadata": metadata,
        "cases": results, "changes": differences,
        "consumer_imports": {n: {"expected": crc, "generated": elf[n]}
                             for n, crc in sorted(imports.items())},
        "elf_matches_generated_versions": True,
        "limitations": ["Expanded types are from local objects only.",
                        "The controls reproduce individual source differences.",
                        "CRC equality cannot establish runtime equivalence."],
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    for case, item in results.items():
        print(f"{case}: {item['matching_exports']}/28 exports, "
              f"{item['matching_consumer_imports']}/6 consumer imports")
    if elf != stock:
        raise SystemExit("Candidate exports differ from the collected module")


if __name__ == "__main__":
    main()
