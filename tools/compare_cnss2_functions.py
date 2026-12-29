#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AArch64 function bodies with symbolic relocations and assertion lines."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import json
import re
import hashlib
from pathlib import Path

from elftools.elf.elffile import ELFFile


def inspect(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sections = list(elf.iter_sections())
        data = {i: sec.data() for i, sec in enumerate(sections)
                if sec["sh_flags"] & 2 and sec["sh_type"] != "SHT_NOBITS"}
        symbols = list(elf.get_section_by_name(".symtab").iter_symbols())
        ranges = defaultdict(list)
        functions = []
        for sym in symbols:
            idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
            kind = sym["st_info"]["type"]
            if isinstance(idx, int) and size and kind in ("STT_FUNC", "STT_OBJECT"):
                ranges[idx].append((start, start + size, sym.name, kind))
                if kind == "STT_FUNC":
                    functions.append((idx, start, size, sym.name))
        for entries in ranges.values():
            entries.sort()
        starts = {idx: [row[0] for row in entries] for idx, entries in ranges.items()}

        def locate(idx, offset):
            if idx not in ranges:
                return None
            pos = bisect_right(starts[idx], offset) - 1
            if pos >= 0:
                start, end, name, kind = ranges[idx][pos]
                if offset < end:
                    return name, offset - start, kind
            return None

        def base_target(sym, addend):
            idx, offset = sym["st_shndx"], sym["st_value"] + addend
            if not isinstance(idx, int):
                return "external", sym.name, addend
            section = sections[idx].name
            if section in (".rodata.str1.1", "__ksymtab_strings"):
                raw = data[idx]
                end = raw.find(b"\0", offset)
                if 0 <= offset <= end:
                    return "string", raw[offset:end].hex()
            found = locate(idx, offset)
            if found:
                return "symbol", found[0], found[1]
            if sym.name and sym["st_info"]["type"] not in ("STT_SECTION", "STT_NOTYPE"):
                return "symbol", sym.name, addend
            return "section", section, offset

        relocations = defaultdict(dict)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA" and sec["sh_info"] in data:
                table = sections[sec["sh_link"]]
                for rel in sec.iter_relocations():
                    relocations[sec["sh_info"]][rel["r_offset"]] = (
                        rel["r_info_type"], table.get_symbol(rel["r_info_sym"]), rel["r_addend"])

        # LLVM emits anonymous arrays of code pointers in .rodata for switches.
        # Resolve only contiguous, unnamed ABS64 runs pointing to code or strings.
        tables = {}
        rodata = next((i for i, sec in enumerate(sections) if sec.name == ".rodata"), None)
        if rodata is not None:
            offsets = []
            for pos, (kind, sym, addend) in sorted(relocations[rodata].items()):
                idx = sym["st_shndx"]
                if (kind == 257 and isinstance(idx, int) and sections[idx].name in (".text", ".rodata.str1.1", ".rodata.str")
                        and locate(rodata, pos) is None):
                    offsets.append(pos)
            runs = []
            for pos in offsets:
                if not runs or pos != runs[-1][-1] + 8:
                    runs.append([])
                runs[-1].append(pos)
            for run in runs:
                if len(run) < 2 or any(data[rodata][run[0]:run[-1] + 8]):
                    continue
                entries = tuple(base_target(relocations[rodata][pos][1],
                                            relocations[rodata][pos][2]) for pos in run)
                for i, pos in enumerate(run):
                    tables[pos] = ("code_pointer_table", entries, i)

        # Preserve the bytes and relative offsets of anonymous constant blocks.
        blobs = []
        if rodata is not None:
            raw = data[rodata]
            occupied = [(start, end) for start, end, _, _ in ranges.get(rodata, [])]
            occupied += [(pos, pos + 8) for pos in relocations[rodata]]
            cursor = 0
            for start, end in sorted(occupied) + [(len(raw), len(raw))]:
                if cursor < start and any(raw[cursor:start]):
                    blob = raw[cursor:start]
                    blobs.append((cursor, start, hashlib.sha256(blob).hexdigest()))
                cursor = max(cursor, end)
        blob_starts = [start for start, _, _ in blobs]

        def target(sym, addend):
            idx, offset = sym["st_shndx"], sym["st_value"] + addend
            if idx == rodata and offset in tables:
                return tables[offset]
            if idx == rodata:
                i = bisect_right(blob_starts, offset) - 1
                if i >= 0:
                    start, end, digest = blobs[i]
                    if offset < end:
                        return "constant_block", digest, offset - start
            return base_target(sym, addend)

        result = defaultdict(Counter)
        for idx, start, size, name in functions:
            if size % 4 or start + size > len(data[idx]):
                raise ValueError("Invalid function size: " + name)
            words = []
            for pos in range(start, start + size, 4):
                word = int.from_bytes(data[idx][pos:pos + 4], "little")
                rel = relocations[idx].get(pos)
                if rel:
                    kind, sym, addend = rel
                    if kind in (282, 283):
                        word &= 0xfc000000
                    words.append((word, kind, target(sym, addend)))
                elif word & 0x7c000000 == 0x14000000:
                    immediate = word & 0x3ffffff
                    if immediate & 0x2000000:
                        immediate -= 0x4000000
                    found = locate(idx, pos + immediate * 4)
                    if found and found[2] == "STT_FUNC" and found[0] != name:
                        words.append((word & 0xfc000000, 283 if word & 0x80000000 else 282,
                                      ("symbol", found[0], found[1])))
                    else:
                        words.append(word)
                else:
                    words.append(word)

            # Only normalize __LINE__ in the recognized assertion logging call.
            for i in range(4, len(words) - 1):
                word, call = words[i], words[i + 1]
                if not isinstance(word, int) or word & 0xffe0001f != 0x52800006:
                    continue
                if call != (0x94000000, 283, ("external", "cnss_debug_ipc_log_print", 0)):
                    # Defined functions can also be referenced through their symbol.
                    if call != (0x94000000, 283, ("symbol", "cnss_debug_ipc_log_print", 0)):
                        continue
                expected = ("string", b"ASSERT at line %d\n".hex())
                if any(isinstance(x, tuple) and len(x) == 3 and x[2] == expected
                       for x in words[max(0, i - 5):i]):
                    words[i] = ("assertion_source_line", 6)
            # The RDDM timer log passes a source line as its second variadic argument.
            for i in range(4, len(words) - 1):
                word, call = words[i], words[i + 1]
                if not isinstance(word, int) or word & 0xffe0001f != 0x52800007:
                    continue
                calls = ((0x94000000, 283, ("external", "cnss_debug_ipc_log_print", 0)),
                         (0x94000000, 283, ("symbol", "cnss_debug_ipc_log_print", 0)))
                if not any(x in calls for x in words[i + 1:i + 4]):
                    continue
                formats = {b"Start RDDM timer @%s(%d), ret %d\n".hex(),
                           b"Delete RDDM timer @%s(%d), ret %d\n".hex()}
                if any(isinstance(x, tuple) and len(x) == 3 and x[2][0] == "string"
                       and x[2][1] in formats for x in words[max(0, i - 10):i]):
                    words[i] = ("timer_source_line", 7)
            # The timer helper receives __func__ and __LINE__ from its callers.
            timer_helpers = {"__cnss_start_rddm_timer", "__cnss_del_rddm_timer"}
            for i in range(1, len(words)):
                prev, call = words[i - 1], words[i]
                if (isinstance(prev, int) and prev & 0xffe0001f == 0x52800002
                        and isinstance(call, tuple) and len(call) == 3
                        and call[0] == 0x94000000 and call[1] == 283
                        and call[2][0] in ("symbol", "external") and call[2][1] in timer_helpers):
                    words[i - 1] = ("timer_helper_source_line", 2)

            # Fortify diagnostics embed the source line in an otherwise identical string.
            for i, word in enumerate(words):
                if isinstance(word, tuple) and len(word) == 3 and word[2][0] == "string":
                    value = bytes.fromhex(word[2][1])
                    if re.fullmatch(rb'field "req->shadow_reg_v3" at ../vendor/qcom/opensource/wlan/platform/cnss2/qmi.c:[0-9]+', value):
                        words[i] = (word[0], word[1], ("fortify_source_line", value.rsplit(b":", 1)[0]))
            result[name][tuple(words)] += 1
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report-only", action="store_true")
    args = parser.parse_args()
    stock, candidate = inspect(args.stock), inspect(args.candidate)
    shared = stock.keys() & candidate.keys()
    same = {name for name in shared if stock[name] == candidate[name]}
    report = {
        "stock_names": len(stock), "candidate_names": len(candidate),
        "matching_normalized_names": len(same),
        "stock_only": sorted(stock.keys() - candidate.keys()),
        "candidate_only": sorted(candidate.keys() - stock.keys()),
        "different": sorted(shared - same),
        "normalization": "AArch64 symbolic references, constant blocks and recognized diagnostic source lines",
    }
    report["match"] = stock == candidate
    print(json.dumps(report, indent=2))
    if not report["match"] and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
