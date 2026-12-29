#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the selected WMI-ready branch in two pinned ARM64 modules.

This is a bounded local instruction test. It does not prove the identity of
all objects or all writers in the running driver.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X19, UC_ARM64_REG_NZCV

STOCK = "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2"
CANDIDATE = "5d68781d8ae4d32722d789f06798b385af3d91ee5c16265492f223405d930900"
FUNCTION = "hdd_wlan_start_modules"
WRITER = "init_deinit_ready_event_handler"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def symbol(path, name):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64")
        matches = [s for s in elf.get_section_by_name(".symtab").get_symbol_by_name(name) or []
                   if s["st_info"]["type"] == "STT_FUNC" and s["st_size"]]
        if len(matches) != 1:
            raise ValueError("Expected one function: " + name)
        s = matches[0]
        section = elf.get_section(s["st_shndx"])
        start = s["st_value"]
        return start, section.name, section.data()[start:start + s["st_size"]]


def disassemble(path, name, objdump, start=None, end=None):
    address, section, _ = symbol(path, name)
    cmd = [objdump, "-d", "--no-show-raw-insn", "--section=" + section]
    if start is None:
        cmd += ["--disassemble-symbols=" + name]
    else:
        cmd += ["--start-address=" + hex(address + start), "--stop-address=" + hex(address + end)]
    output = subprocess.check_output([*cmd, str(path)], text=True)
    rows = {}
    for line in output.splitlines():
        m = re.match(r"^\s*([0-9a-f]+):\s+([a-z][a-z0-9.]*)\s*(.*)$", line)
        if m:
            rows[int(m[1], 16) - address] = (m[2], m[3].split("//")[0].strip())
    return rows


def local_flag_paths(rows, starts, address):
    """Follow paths after the tested branch to the next ABI call or return."""
    todo, seen, boundaries, unknown, readers = list(starts), set(), [], [], []
    neutral = {"mov", "movz", "movk", "ldr", "ldrb", "ldrh", "ldrsw", "str", "strb",
               "add", "sub", "adr", "adrp", "nop", "uxtw", "and", "orr", "eor"}
    writers = {"cmp", "cmn", "tst", "subs", "adds", "ands", "bics", "negs", "ngcs"}
    readers_ops = {"csel", "csinc", "csinv", "csneg", "cset", "csetm", "cinc",
                   "cinv", "cneg", "adc", "adcs", "sbc", "sbcs", "ccmp", "ccmn"}
    while todo:
        pos = todo.pop()
        if pos in seen:
            continue
        seen.add(pos)
        if pos not in rows:
            unknown.append([hex(pos), "outside disassembly"])
            continue
        op, operands = rows[pos]
        if op in {"bl", "blr", "ret"} or op in writers:
            boundaries.append([hex(pos), op])
            continue
        if op.startswith("b.") or op in readers_ops:
            readers.append([hex(pos), op])
            continue
        if op in {"b", "cbz", "cbnz", "tbz", "tbnz"}:
            target = re.search(r"0x([0-9a-f]+)\s*<", operands)
            if not target:
                unknown.append([hex(pos), op])
                continue
            todo.append(int(target[1], 16) - address)
            if op != "b":
                todo.append(pos + 4)
        elif op in neutral:
            todo.append(pos + 4)
        else:
            unknown.append([hex(pos), op])
    return {"boundaries": sorted(boundaries), "flag_readers": sorted(readers),
            "unknown": sorted(unknown), "visited_offsets": sorted(hex(x) for x in seen)}


def emulate(path, stock):
    _, _, body = symbol(path, FUNCTION)
    start, call, skip = 0x694, (0x6b4 if stock else 0x6b0), (0x6b8 if stock else 0x6b4)
    code = body[start:skip + 4]
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    code_base, data_base, inner, info = 0x100000, 0x210000, 0x220000, 0x230000
    uc.mem_map(code_base, 0x1000)
    uc.mem_write(code_base, code)
    uc.mem_map(data_base, 0x30000)
    outcome = []
    def hook(engine, pc, size, user):
        offset = pc - code_base + start
        if offset in (call, skip):
            outcome.append("call" if offset == call else "skip")
            engine.emu_stop()
    uc.hook_add(UC_HOOK_CODE, hook)
    results = {}
    for mode in ("null_outer", "null_inner", "value"):
        for value in (range(256) if mode == "value" else [0]):
            decisions = set()
            for flags in range(16):
                uc.mem_write(data_base, struct.pack("<Q", 0 if mode == "null_outer" else inner))
                uc.mem_write(inner + 0xaf0, struct.pack("<Q", 0 if mode == "null_inner" else info))
                uc.mem_write(info + 0x1e5, bytes([value]))
                uc.reg_write(UC_ARM64_REG_X19, data_base)
                uc.reg_write(UC_ARM64_REG_NZCV, flags << 28)
                outcome.clear()
                uc.emu_start(code_base, code_base + len(code), count=24)
                if len(outcome) != 1:
                    raise ValueError("Execution did not reach a checked boundary")
                decisions.add(outcome[0])
            if len(decisions) != 1:
                raise ValueError("Decision depended on incoming NZCV")
            results[(mode, value)] = decisions.pop()
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--source-root", required=True, type=Path)
    p.add_argument("--objdump", default="llvm-objdump")
    a = p.parse_args()
    if digest(a.stock) != STOCK or digest(a.candidate) != CANDIDATE:
        raise SystemExit("Input hashes differ from the reviewed build")
    local = {}
    for label, path, starts in [("stock", a.stock, [0x6b0, 0x6b8]),
                                ("candidate", a.candidate, [0x6ac, 0x6b4])]:
        address, _, _ = symbol(path, FUNCTION)
        rows = disassemble(path, FUNCTION, a.objdump, 0x694, 0x710)
        local[label] = local_flag_paths(rows, starts, address)
        writer = disassemble(path, WRITER, a.objdump)
        stores = []
        for pos, (op, operands) in writer.items():
            if op == "strb" and re.search(r"\[x[0-9]+, #0x1e5\]", operands):
                prior = [[hex(x), *writer[x]] for x in range(pos - 12, pos, 4) if x in writer]
                stores.append({"offset": hex(pos), "instruction": [op, operands], "preceding": prior})
        local[label]["ready_handler_stores_at_0x1e5"] = stores
    source = a.source_root / "vendor/qcom/opensource/wlan/qca-wifi-host-cmn"
    files = ["target_if/core/inc/target_if.h", "target_if/init_deinit/src/init_event_handler.c"]
    source_info = {name: digest(source / name) for name in files}
    header = (source / files[0]).read_text()
    handler = (source / files[1]).read_text()
    if not re.search(r"\bbool\s+wmi_ready\s*;", header):
        raise SystemExit("Expected boolean field declaration")
    if "tgt_hdl->info.wmi_ready = true;" not in handler or "tgt_hdl->info.wmi_ready = false;" not in handler:
        raise SystemExit("Expected ready-handler assignments")
    left, right = emulate(a.stock, True), emulate(a.candidate, False)
    mismatches = [v for (mode, v), decision in left.items()
                  if mode == "value" and decision != right[(mode, v)]]
    boolean_matches = all(left[("value", v)] == right[("value", v)] for v in (0, 1))
    null_matches = all(left[(m, 0)] == right[(m, 0)] for m in ("null_outer", "null_inner"))
    report = {"stock_sha256": STOCK, "candidate_sha256": CANDIDATE,
              "function": FUNCTION, "source_sha256": source_info,
              "source_revision": subprocess.check_output(["git", "-C", str(a.source_root), "rev-parse", "HEAD"], text=True).strip(),
              "boolean_values_match": boolean_matches, "null_pointer_paths_match": null_matches,
              "byte_values_tested": 256, "incoming_nzcv_values_tested": 16,
              "different_byte_values": mismatches, "local_flag_analysis": local,
              "limitations": ["Only the selected instruction window was emulated.",
                              "The same offset and ready-handler store support field identification; all stock writers and object identity are not proven.",
                              "Calls are treated as ABI boundaries for local flag liveness. Callee behavior and hardware were not tested."]}
    if not boolean_matches or not null_matches or mismatches != list(range(2, 256)):
        raise SystemExit("Unexpected branch decisions")
    for label, evidence in local.items():
        if evidence["flag_readers"] or evidence["unknown"]:
            raise SystemExit("Unresolved local flag flow: " + label)
        stores = evidence["ready_handler_stores_at_0x1e5"]
        if not any(["mov", "w8, #0x1"] == row[1:] for store in stores for row in store["preceding"]):
            raise SystemExit("Expected ready-handler store was not found: " + label)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
