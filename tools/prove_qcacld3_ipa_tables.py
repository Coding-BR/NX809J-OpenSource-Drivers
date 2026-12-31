#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prove two bounded IPA tables using their indexed accesses."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from audit_qcacld3_ipa_objects import digest, functions, references
from compare_module_kcfi import inspect as kcfi

# Both source switches index six 32-bit entries. The bounds are also visible
# in the matching AArch64 function bodies.
TABLES = {
    "ethernet_protocol": (("ipa3_eth_get_prot",), (1, 1, 9, 9, 10, 5)),
    "mac_attribute": (("ipa_flt_generate_mac_eq", "ipa_fltrt_generate_mac_hw_rule_bdy"),
                      (1 << 18, 1 << 17, 1 << 20, 1 << 19, 1 << 30, 1 << 29)),
}


def read_table(path, refs, names):
    offsets = set()
    for name in names:
        local = {t[2] for _, _, t in refs[name]
                 if t[0:2] == ("unresolved", ".rodata")}
        if len(local) != 1:
            raise ValueError("Ambiguous table reference: " + name)
        offsets.update(local)
    if len(offsets) != 1:
        raise ValueError("Functions do not share the expected table")
    start = offsets.pop()
    with path.open("rb") as f:
        elf = ELFFile(f)
        idx = elf.get_section_index(".rodata")
        data = elf.get_section(idx).data()[start:start + 24]
        if len(data) != 24:
            raise ValueError("Truncated table")
        for sec in elf.iter_sections():
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] == idx:
                if any(start <= r["r_offset"] < start + 24 for r in sec.iter_relocations()):
                    raise ValueError("Unexpected relocation in table")
    return start, data


def prove(stock, candidate):
    names = {name for group, _ in TABLES.values() for name in group}
    a, b = references(stock, names), references(candidate, names)
    fa, fb, ka, kb = functions(stock), functions(candidate), kcfi(stock), kcfi(candidate)
    result = {}
    for label, (group, expected) in TABLES.items():
        old_offset, old = read_table(stock, a, group)
        new_offset, new = read_table(candidate, b, group)
        if old != new or struct.unpack("<6I", old) != expected:
            raise ValueError("Table contents differ: " + label)
        def normalized(refs, offset, name):
            return [(pos, typ, ("table",) if dst == ("unresolved", ".rodata", offset) else dst)
                    for pos, typ, dst in refs[name]]
        checks = {}
        for name in group:
            raw = bool(fa.get(name) and fa.get(name) == fb.get(name))
            refs = normalized(a, old_offset, name) == normalized(b, new_offset, name)
            tag = (ka.get(name) == kb.get(name)) if name in ka or name in kb else None
            if not raw or not refs or tag is False:
                raise ValueError("Function comparison failed: " + name)
            checks[name] = dict(raw_match=raw, normalized_references_match=refs, kcfi_match=tag)
        result[label] = dict(bytes=24, entries=6, values=list(expected),
                             sha256=hashlib.sha256(old).hexdigest(),
                             stock_offset=old_offset, candidate_offset=new_offset, functions=checks)
    return dict(stock_sha256=digest(stock), candidate_sha256=digest(candidate), tables=result,
                limitation="Only these indexed tables and their direct function references were checked.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    result = prove(a.stock, a.candidate)
    with a.output.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")


if __name__ == "__main__":
    main()
