#!/usr/bin/env python3
"""Compare exported data and recursively referenced named objects offline."""
import argparse
import hashlib
import json
import re
from elftools.elf.elffile import ELFFile

from compare_export_objects import extract, inspect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--object", nargs="+", required=True)
    parser.add_argument("--verified-function", nargs="*", default=[])
    parser.add_argument("--verified-import", nargs="*", default=[])
    args = parser.parse_args()
    # Tracepoint objects carry relocations in their own ELF section.
    extra = (".rela__tracepoints",)
    old, new = inspect(args.stock, extra_sections=extra), inspect(args.candidate, extra_sections=extra)
    verified = set(args.verified_function)
    def undefined(path):
        with open(path, "rb") as stream:
            table = ELFFile(stream).get_section_by_name(".symtab")
            return {s.name for s in table.iter_symbols() if s["st_shndx"] == "SHN_UNDEF"}
    imports = set(args.verified_import) & undefined(args.stock) & undefined(args.candidate)
    pending = list(args.object)
    results = {}
    while pending:
        name = pending.pop()
        if name in results:
            continue
        a, b = extract(args.stock, name, old), extract(args.candidate, name, new)
        if a != b or a[0] not in (".rodata", ".data", ".bss", ".rodata.str1.1", "__tracepoints"):
            raise SystemExit("Data object differs or has an unsupported section: " + name)
        targets = set()
        for _, _, _, target in a[2]:
            if target.startswith("string:"):
                targets.add(target)
                continue
            match = re.fullmatch(r"([A-Za-z_][A-Za-z_0-9]*)\+([0-9a-f]+)", target)
            if not match:
                raise SystemExit("Unresolved data relocation: " + target)
            target_name, offset = match[1], int(match[2], 16)
            if target_name in imports and offset == 0:
                targets.add(target)
                continue
            if target_name in verified and offset == 0:
                targets.add(target)
                continue
            pending.append(target_name)
            targets.add(target)
        results[name] = {"sha256": hashlib.sha256(a[1]).hexdigest(),
                         "size": len(a[1]), "relocations": len(a[2]),
                         "targets": sorted(targets)}
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
