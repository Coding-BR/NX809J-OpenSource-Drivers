#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare one AArch64 function using disassembly and direct ELF references."""
import argparse
import ast
from collections import Counter
from difflib import SequenceMatcher
from hashlib import file_digest
import json
from pathlib import Path
import re
import subprocess

from elftools.elf.elffile import ELFFile
from compare_qcacld3_relocations import read_elf


def inspect(path, name, objdump, explanations=None):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab").get_symbol_by_name(name) or []
        symbols = [s for s in symbols if s["st_info"]["type"] == "STT_FUNC" and s["st_size"]]
        if len(symbols) != 1:
            raise ValueError("Expected one function: " + name)
        start, size = symbols[0]["st_value"], symbols[0]["st_size"]
        section = elf.get_section(symbols[0]["st_shndx"]).name
    if explanations is None:
        explanations = read_elf(path, [name])["explanations"]
    details = explanations.get(name, [])
    if len(details) != 1:
        raise ValueError("Ambiguous reference list: " + name)
    refs = {pos: (typ, target) for pos, typ, target in details[0][1]}
    text = subprocess.check_output([objdump, "-dr", "--no-show-raw-insn",
                                    "--section=" + section, "--start-address=" + hex(start),
                                    "--stop-address=" + hex(start + size), str(path)], text=True)
    instructions = {}
    for line in text.splitlines():
        match = re.match(r"^\s*([0-9a-f]+):\s+\t([a-z][a-z0-9.]*)\s*(.*)$", line)
        if match:
            offset = int(match[1], 16) - start
            if 0 <= offset < size:
                instructions[offset] = (match[2], match[3].strip())
    if set(instructions) != set(range(0, size, 4)):
        raise ValueError("Incomplete disassembly")
    return start, instructions, refs


def canonicalize(info, name, bool_offset, stock):
    start, instructions, refs = info
    if bool_offset is not None and (bool_offset not in instructions or
                                    (stock and bool_offset + 4 not in instructions)):
        raise ValueError("Boolean branch offset is outside the function")

    def offset(value):
        if stock and bool_offset is not None and value >= bool_offset + 8:
            return value - 4
        return value

    def destination(operand):
        match = re.search(r"0x([0-9a-f]+) <([^>]+)>", operand)
        if not match:
            raise ValueError("Unrecognized branch operand: " + operand)
        label = match[2]
        if label == name or label.startswith(name + "+"):
            return ("local", offset(int(match[1], 16) - start))
        if not label:
            raise ValueError("Unresolved branch: " + operand)
        return ("symbol", label)

    result = []
    for pos, (op, operand) in sorted(instructions.items()):
        if bool_offset is not None and pos == bool_offset:
            if stock:
                branch, target = instructions[pos + 4]
                match = re.fullmatch(r"(w[0-9]+), #0x1", operand)
                if op != "cmp" or not match or branch != "b.ne":
                    raise ValueError("Expected cmp #1 and b.ne in stock")
                reg = match[1]
            else:
                match = re.match(r"(w[0-9]+), ", operand)
                if op != "cbz" or not match:
                    raise ValueError("Expected cbz in candidate")
                reg, target = match[1], operand
            result.append((offset(pos), ("assumed_bool_skip", reg, destination(target))))
            continue
        if stock and bool_offset is not None and pos == bool_offset + 4:
            continue
        if pos in refs:
            typ, target = refs[pos]
            # Preserve registers while replacing the relocation-owned operand.
            if op in ("b", "bl"):
                prefix = ""
            elif op in ("adr", "adrp", "add"):
                prefix = operand.rsplit(",", 1)[0]
            elif op.startswith(("ldr", "str")):
                prefix = re.sub(r", #0x[0-9a-f]+(?=\])", "", operand)
            else:
                raise ValueError("Unhandled relocated instruction: " + op)
            value = (op, prefix, typ, target)
        elif op == "adr":
            match = re.search(r"0x[0-9a-f]+(?= <)", operand)
            if not match:
                raise ValueError("Unrecognized local address: " + operand)
            value = (op, operand[:match.start()].strip().rstrip(",").strip(), destination(operand))
        elif op in ("b", "bl", "cbz", "cbnz", "tbz", "tbnz") or op.startswith("b."):
            match = re.search(r"0x[0-9a-f]+(?= <)", operand)
            if not match:
                raise ValueError("Unrecognized branch: " + operand)
            value = (op, operand[:match.start()].strip().rstrip(",").strip(),
                     destination(operand))
        else:
            value = (op, operand)
        result.append((offset(pos), value))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--function", required=True)
    parser.add_argument("--objdump", default="llvm-objdump")
    parser.add_argument("--summary-only", action="store_true")
    parser.add_argument("--call-reference-differences", action="store_true",
                        help="Include differences in named direct CALL26/JUMP26 relocations")
    parser.add_argument("--bool-branch-offset", type=lambda value: int(value, 0),
                        help="Explicitly assume a stock cmp #1/b.ne and candidate cbz are equivalent for valid bool values")
    args = parser.parse_args()
    left = inspect(args.stock, args.function, args.objdump)
    right = inspect(args.candidate, args.function, args.objdump)
    a = canonicalize(left, args.function, args.bool_branch_offset, True)
    b = canonicalize(right, args.function, args.bool_branch_offset, False)
    changes = []
    for tag, i, j, k, l in SequenceMatcher(None, [v for _, v in a], [v for _, v in b],
                                          autojunk=False).get_opcodes():
        if tag != "equal":
            changes.append({"kind": tag, "stock": a[i:j][:8], "candidate": b[k:l][:8]})
    unresolved = [sum("'unresolved'" in target for _, target in unit[2].values())
                  for unit in (left, right)]
    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()

    report = {"scope": "Direct references and disassembled instructions only. The optional boolean assumption does not prove field identity, flags liveness or runtime equivalence.",
                      "stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "function": args.function, "bool_branch_offset": args.bool_branch_offset,
                      "instruction_counts_after_normalization": [len(a), len(b)],
                      "unresolved_reference_counts": unresolved,
                      "change_groups": len(changes)}
    if not args.summary_only:
        report["first_changes"] = changes[:16]
    if args.call_reference_differences:
        def calls(unit):
            counts = Counter()
            for typ, target in unit[2].values():
                if typ not in (282, 283):
                    continue
                value = ast.literal_eval(target)
                if value[0] in ("external", "named"):
                    counts[value[2]] += 1
            return counts
        x, y = calls(left), calls(right)
        report["named_call_relocation_differences"] = {
            "stock_extra": dict(x - y), "candidate_extra": dict(y - x),
            "scope": "CALL26/JUMP26 relocations only. Locally resolved branches are excluded."}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
