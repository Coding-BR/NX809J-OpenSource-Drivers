#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare RichTap FIFO copying using valid simulated buffers and chip services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICE, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"
STOCK = {"rtp": 0x608, "current": 0x620, "offset": 0x6b8, "mode": 0x6bc,
         "mode_bytes": 4, "func": 0x5c8, "set_rtp_data": 0xd0}
SERVICES = {"memcpy": SERVICE, "usleep_range_state": SERVICE + 16, "_printk": SERVICE + 32}
SET_DATA = SERVICE + 0x100


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sym = next(s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == "richtap_update_fifo_data")
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                symbol, kind = table.get_symbol(rel["r_info_sym"]), rel["r_info_type"]
                if symbol.name in SERVICES:
                    target = SERVICES[symbol.name] + rel["r_addend"]
                elif isinstance(symbol["st_shndx"], int) and kind in (275, 277):
                    if not elf.get_section(symbol["st_shndx"]).name.startswith(".rodata"):
                        raise ValueError("Unexpected data reference")
                    # Log strings are not inspected by the simulated printk.
                    target = DATA + 0x1f000
                else:
                    raise ValueError("Unexpected relocation " + symbol.name)
                word, = struct.unpack_from("<I", code, pos)
                if kind == 275:
                    delta = (target >> 12) - ((CODE + pos) >> 12)
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                elif kind == 283:
                    word = (word & 0xfc000000) | (((target - (CODE + pos)) >> 2) & 0x3ffffff)
                else:
                    raise ValueError("Unexpected relocation type")
                struct.pack_into("<I", code, pos, word)
        return bytes(code)


def run(code, layout, lengths, statuses, offset, length, mode, publish_on_sleep):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x20000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for addr in (*SERVICES.values(), SET_DATA):
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(SET_DATA - 4, struct.pack("<I", 0xc6a7b29b))
    haptic, funcs, nodes, output = (DATA + x for x in (0x1000, 0x3000, 0x4000, 0xa000))
    stride = 0x500
    def put64(address, val):
        uc.mem_write(address, struct.pack("<Q", val))
    def put16(address, val):
        uc.mem_write(address, struct.pack("<H", val))
    put64(haptic + layout["rtp"], output)
    put64(haptic + layout["current"], nodes)
    put64(haptic + layout["func"], funcs)
    put64(funcs + layout["set_rtp_data"], SET_DATA)
    put16(haptic + layout["offset"], offset)
    uc.mem_write(haptic + layout["mode"], mode.to_bytes(layout["mode_bytes"], "little"))
    for i in range(16):
        node = nodes + i * stride
        uc.mem_write(node, bytes([statuses[i] if i < len(statuses) else 0xaa]))
        put16(node + 2, lengths[i] if i < len(lengths) else 0)
        put64(node + 8, nodes + ((i + 1) % 16) * stride)
        uc.mem_write(node + 0x18, bytes((i * 19 + j) & 255 for j in range(1000)))
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, haptic)
    uc.reg_write(arm.UC_ARM64_REG_X1, length)
    events, sleeps = [], 0

    def service(machine, pc, size, context):
        nonlocal sleeps
        x = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
        result = 0
        if pc == SERVICES["memcpy"]:
            dst, src, count = x
            if not output <= dst <= output + 16000 or not nodes <= src < nodes + 16 * stride or count > 1000:
                raise AssertionError("Unexpected copy")
            events.append(["memcpy", dst - output, (src - nodes) // stride,
                           (src - nodes) % stride, count])
            if count:
                machine.mem_write(dst, bytes(machine.mem_read(src, count)))
            result = dst
        elif pc == SERVICES["usleep_range_state"]:
            events.append(["sleep", *x])
            sleeps += 1
            if publish_on_sleep and sleeps == publish_on_sleep:
                machine.mem_write(nodes, b"\x55")
        elif pc == SERVICES["_printk"]:
            events.append(["invalid_data_log"])
        elif pc == SET_DATA:
            if x[0] != haptic or x[1] != output or x[2] > 16000:
                raise AssertionError("Unexpected chip write")
            events.append(["set_rtp_data", x[2]])
        machine.reg_write(arm.UC_ARM64_REG_X0, result)

    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SET_DATA)
    uc.emu_start(CODE, STOP, count=100000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("FIFO helper did not return")
    cursor, = struct.unpack("<Q", uc.mem_read(haptic + layout["current"], 8))
    pos, = struct.unpack("<H", uc.mem_read(haptic + layout["offset"], 2))
    return {"events": events, "cursor_index": (cursor - nodes) // stride, "offset": pos,
            "nodes_sha256": hashlib.sha256(uc.mem_read(nodes, 16 * stride)).hexdigest(),
            "output_sha256": hashlib.sha256(uc.mem_read(output, 16000)).hexdigest()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "candidate-layout", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    if stock_sha != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    layout = json.loads(a.candidate_layout.read_text())
    old, new = extract(a.stock), extract(a.candidate)
    scenarios = [
        ([5, 7], [0x55, 0x55], 0, n, 1, 0) for n in (0, 1, 5, 6, 12, 13)
    ] + [
        ([5, 7], [0x55, 0x55], 2, n, mode, 0)
        for n in (1, 3, 4, 10) for mode in (0, 1)
    ] + [
        ([5, 7], [status, 0x55], 0, n, mode, publish)
        for status, publish in ((0xaa, 0), (0xff, 0), (0xff, 1), (0xff, 3))
        for n in (0, 6) for mode in (0, 1)
    ]
    cases = []
    for lengths, statuses, offset, length, mode, publish in scenarios:
        before = run(old, STOCK, lengths, statuses, offset, length, mode, publish)
        after = run(new, layout, lengths, statuses, offset, length, mode, publish)
        if before != after:
            raise AssertionError(f"FIFO differs: {lengths=}, {statuses=}, {offset=}, {length=}, {mode=}, {publish=}")
        cases.append({"lengths": lengths, "statuses": statuses, "offset": offset, "length": length,
                      "mode": mode, "publish_on_sleep": publish, "match": True})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "stock_layout_inferred": STOCK, "candidate_layout": layout, "cases": cases,
              "scope": "Valid linked buffers and mocked copies, sleeps and chip writes. Candidate adds bounds checks. No hardware or concurrency validation."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
