#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Map candidate-only imports to ARM64 functions or data sections."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection


def map_imports(path, names):
    refs = {name: Counter() for name in names}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected an ARM64 object")
        symtab = elf.get_section_by_name(".symtab")
        functions = defaultdict(list)
        for sym in symtab.iter_symbols():
            section = sym["st_shndx"]
            if sym["st_info"]["type"] == "STT_FUNC" and isinstance(section, int) and sym["st_size"]:
                functions[section].append((sym["st_value"], sym["st_value"] + sym["st_size"], sym.name))
        for relsec in elf.iter_sections():
            if not isinstance(relsec, RelocationSection):
                continue
            section_index = relsec["sh_info"]
            section = elf.get_section(section_index)
            symbols = elf.get_section(relsec["sh_link"])
            for rel in relsec.iter_relocations():
                sym = symbols.get_symbol(rel["r_info_sym"])
                if sym.name not in refs or sym["st_shndx"] != "SHN_UNDEF":
                    continue
                offset = rel["r_offset"]
                owners = [name for start, end, name in functions[section_index] if start <= offset < end]
                owner = sorted(owners)[0] if owners else "section:" + section.name
                refs[sym.name][owner] += 1
    return {name: dict(sorted(counts.items())) for name, counts in sorted(refs.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    report = json.loads(a.report.read_text())
    digest = hashlib.sha256(a.candidate.read_bytes()).hexdigest()
    if digest != report["candidate_object_sha256"]:
        raise SystemExit("Candidate hash does not match the report")
    result = {"candidate_sha256": digest, "scope": "Direct ELF relocations only. "
              "Indirect calls and data-flow are not traced.",
              "candidate_only_imports": map_imports(a.candidate, report["candidate_only_import_names"])}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
