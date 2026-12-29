#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QCACLD3 function and table bytes with direct relocations normalized."""
import argparse
from bisect import bisect_right, bisect_left
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from hashlib import sha256, file_digest
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

TABLES = ("wlan_hdd_cfg80211_ops", "hdd_wiphy_vendor_commands",
          "wlan_hdd_cfg80211_vendor_events", "wlan_drv_ops", "pld_pcie_ops",
          "tlv_ops", "runtime_pm_ops", "con_mode_ops", "con_mode_ftm_ops")
PATHS = ("wifimac.dat", "WCNSS_qcom_cfg.ini", "wlan_mac.bin")
ENTRY = ("init_module", "cleanup_module", "hdd_driver_load", "hdd_driver_unload",
         "hdd_update_mac_config", "hdd_populate_random_mac_addr", "hdd_wlan_start_modules",
         "wlan_hdd_cfg80211_testmode", "ucfg_mgmt_rx_srng_init", "wlan_ipa_logging_sock_init")
# Relocation widths observed in allocated AArch64 sections of this module.
# Unknown types remain unresolved instead of being guessed.
RELOC_WIDTHS = {0: 0, 257: 8, 260: 8, 261: 4, 275: 4, 277: 4,
                278: 4, 283: 4, 284: 4, 285: 4, 286: 4}


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def read_elf(path, explain_names=()):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if (elf.elfclass != 64 or not elf.little_endian or elf["e_machine"] != "EM_AARCH64"
                or elf["e_type"] != "ET_REL"):
            raise ValueError("Expected a little-endian AArch64 relocatable module")
        sections = list(elf.iter_sections())
        data = {i: s.data() for i, s in enumerate(sections)
                if s["sh_flags"] & 2 and s["sh_type"] != "SHT_NOBITS"}
        symtab = elf.get_section_by_name(".symtab")
        names = sections[symtab["sh_link"]].data()
        syms = []
        ranges = defaultdict(list)
        for n, info, _, idx, start, size in struct.iter_unpack("<IBBHQQ", symtab.data()):
            name = names[n:names.index(b"\0", n)].decode()
            syms.append((idx, start, name))
            if name and size and info & 15 in (1, 2) and idx < len(sections):
                ranges[idx].append((start, start+size, name, info & 15))
        starts = {}
        for i, rows in ranges.items():
            rows.sort()
            starts[i] = [r[0] for r in rows]
        rels = defaultdict(list)
        for sec in sections:
            idx = sec["sh_info"]
            if sec["sh_type"] != "SHT_RELA" or idx not in data:
                continue
            if sections[sec["sh_link"]].name != ".symtab" or sec["sh_entsize"] != 24:
                raise ValueError("Unexpected relocation format")
            rels[idx].extend((pos, info & 0xffffffff, info >> 32, add)
                             for pos, info, add in struct.iter_unpack("<QQq", sec.data()))
        build_id = next(n["n_desc"] for n in elf.get_section_by_name(".note.gnu.build-id").iter_notes()
                        if n["n_type"] == "NT_GNU_BUILD_ID")
        snames = [s.name for s in sections]
        executable = {i for i, s in enumerate(sections) if s["sh_flags"] & 4}
        for rows in rels.values():
            rows.sort()

    def target(si, add):
        idx, addr, name = syms[si]
        off = addr + add
        if idx == 0 or idx >= len(snames):
            return ("external", idx, name, off)
        if snames[idx] in (".rodata.str1.1", ".rodata.str") and 0 <= off < len(data[idx]):
            end = data[idx].find(b"\0", off)
            if end >= 0:
                return ("literal", data[idx][off:end])
        j = bisect_right(starts.get(idx, []), off)-1
        if j >= 0:
            start, end, label, kind = ranges[idx][j]
            if start <= off < end:
                return ("named", snames[idx], label, off-start)
        # Do not assume the same anonymous offset in two objects means the same target.
        return ("unresolved", snames[idx], off)

    def normalized_bytes(idx, start, end, entries):
        blob = bytearray(data[idx][start:end])
        unsupported = 0
        for pos, typ, _, _ in entries:
            width = RELOC_WIDTHS.get(typ)
            if width is None:
                unsupported += 1
                continue
            lo = pos - start
            if width and 0 <= lo and lo + width <= len(blob):
                blob[lo:lo + width] = b"\0" * width
            elif width:
                unsupported += 1
        return sha256(blob).hexdigest(), unsupported

    funcs, tables, explanations = defaultdict(list), {}, defaultdict(list)
    coverage = Counter()
    for idx, rows in ranges.items():
        if idx not in data:
            continue
        rr = rels[idx]
        for start, end, name, kind in rows:
            if kind == 1 and name not in TABLES:
                continue
            if kind == 2 and idx not in executable:
                continue
            if end > len(data[idx]):
                raise ValueError("Invalid symbol extent: " + name)
            entries = rr[bisect_left(rr, (start,)):bisect_left(rr, (end,))]
            refs = tuple((pos-start, typ, target(si, add)) for pos, typ, si, add in entries)
            normalized, unsupported = normalized_bytes(idx, start, end, entries)
            unresolved = sum(t[0] == "unresolved" for _, _, t in refs) + unsupported
            if kind == 2:
                coverage["function_relocation_entries"] += len(refs)
                coverage["unresolved_targets"] += unresolved
                funcs[name].append((end-start, normalized, sha256(repr(refs).encode()).hexdigest(), unresolved))
                if name in explain_names:
                    explanations[name].append((normalized, tuple((pos, typ, repr(dst))
                                                                  for pos, typ, dst in refs)))
            else:
                key = snames[idx] + "/" + name
                if key in tables:
                    raise ValueError("Ambiguous table: " + key)
                tables[key] = (end-start, normalized, refs, unresolved)
    return dict(build_id=build_id, coverage=dict(coverage), funcs=funcs, tables=tables, explanations=explanations,
                paths=sorted(s.decode() for idx, blob in data.items()
                             if snames[idx].startswith(".rodata.str")
                             for s in set(blob.split(b"\0"))
                             if s.startswith(b"wlan/qca_cld/") and s.endswith(tuple(n.encode() for n in PATHS))))


def compare_tables(a, b):
    rows = {}
    for key in sorted(a.keys() | b.keys()):
        if key not in a or key not in b:
            rows[key] = {"match": False, "missing": "candidate" if key in a else "stock"}
            continue
        x, y = a[key], b[key]
        rows[key] = dict(stock_size=x[0], candidate_size=y[0], stock_refs=len(x[2]), candidate_refs=len(y[2]),
                         non_relocation_bytes_match=x[1] == y[1], targets_match=x[2] == y[2], unresolved=[x[3], y[3]],
                         match=x == y and x[3] == 0)
    return rows


def compare(a, b):
    def matches(x, y):
        return (bool(x) and Counter(x) == Counter(y) and all(not row[3] for row in x))
    f, g = a["funcs"], b["funcs"]
    shared = f.keys() & g.keys()
    equal = sorted(n for n in shared if matches(f[n], g[n]))
    different = sorted((f.keys() | g.keys()) - set(equal))
    tables = compare_tables(a["tables"], b["tables"])
    return {
        "scope": "Function and selected table bytes with supported relocation-owned fields zeroed, plus direct ELF relocation tuples by section, target name and offset or literal. Unknown relocation kinds and unresolved targets prevent a match. Anonymous section offsets can cause false mismatches. No transitive data, runtime or firmware equivalence.",
        "stock_build_id": a["build_id"], "candidate_build_id": b["build_id"],
        "matching_function_names_with_references": len(equal),
        "nonmatching_or_unresolved_names": len(different),
        "stock_coverage": a["coverage"], "candidate_coverage": b["coverage"],
        "stock_paths": a["paths"], "candidate_paths": b["paths"],
        "expected_paths_match": a["paths"] == b["paths"] == sorted("wlan/qca_cld/peach_v2/" + n for n in PATHS),
        "selected_functions": {n: dict(stock_sizes=[v[0] for v in f.get(n, [])],
                                        candidate_sizes=[v[0] for v in g.get(n, [])],
                                        match=matches(f.get(n, []), g.get(n, [])))
                               for n in ENTRY if n in f or n in g},
        "selected_tables": tables,
        "review_required": True,
    }, different


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--differences", type=Path)
    parser.add_argument("--explain-function", action="append", default=[],
                        help="Include a bounded direct-reference difference for this function")
    args = parser.parse_args()
    a, b = read_elf(args.stock, args.explain_function), read_elf(args.candidate, args.explain_function)
    report, different = compare(a, b)
    if args.explain_function:
        details = {}
        for name in args.explain_function:
            left, right = a["explanations"].get(name, []), b["explanations"].get(name, [])
            if len(left) != 1 or len(right) != 1:
                details[name] = {"entries": [len(left), len(right)]}
                continue
            x, y = left[0][1], right[0][1]
            changes = []
            for tag, i, j, k, l in SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
                if tag != "equal":
                    changes.append({"kind": tag, "stock": x[i:j][:8], "candidate": y[k:l][:8]})
            details[name] = {"normalized_bytes_match": left[0][0] == right[0][0],
                             "reference_counts": [len(x), len(y)], "change_groups": len(changes),
                             "first_changes": changes[:8]}
        report["function_explanations"] = details
    report.update(stock_sha256=digest(args.stock), candidate_sha256=digest(args.candidate))
    if args.differences:
        args.differences.write_text(json.dumps(different, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
