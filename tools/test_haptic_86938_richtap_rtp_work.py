#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the isolated RichTap playback worker with simulated services."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICE, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"
STOCK = {"work": 0x648, "done": 0x6c0, "done_bytes": 4, "mode": 0x6bc, "mode_bytes": 4,
         "routine": 0x11, "play_mode": 0x17, "rtp_mode": 2, "limit": 0x458, "rtp": 0x608,
         "start_buf": 0x610, "current": 0x620, "offset": 0x6b8, "func": 0x5c8,
         "set_data": 0xd0, "get_state": 0x160, "fifo_afs": 0x170, "set_aei": 0x110, "irq_clear": 0xf0}
SERVICES = {"memcpy": SERVICE, "msleep": SERVICE + 16, "richtap_rtp_start": SERVICE + 32,
            "richtap_update_fifo_data": SERVICE + 48}
METHODS = {"set_data": SERVICE + 0x100, "get_state": SERVICE + 0x120,
           "set_aei": SERVICE + 0x140, "irq_clear": SERVICE + 0x160, "fifo_afs": SERVICE + 0x180}


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = list(elf.get_section_by_name(".symtab").iter_symbols())
        sym = next(s for s in syms if s.name == "richtap_rtp_work")
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        local = {s["st_value"]: s.name for s in syms if s["st_shndx"] == idx
                 and s.name in ("richtap_rtp_start", "richtap_update_fifo_data")}
        patched = set()
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                name = table.get_symbol(rel["r_info_sym"]).name
                if rel["r_info_type"] != 283 or rel["r_addend"] or name not in SERVICES:
                    raise ValueError("Unexpected relocation " + name)
                word, = struct.unpack_from("<I", code, pos)
                delta = (SERVICES[name] - (CODE + pos)) >> 2
                struct.pack_into("<I", code, pos, (word & 0xfc000000) | (delta & 0x3ffffff))
                patched.add(pos)
        for pos in range(0, size - 3, 4):
            if pos in patched:
                continue
            word, = struct.unpack_from("<I", code, pos)
            if word >> 26 != 0x25:
                continue
            imm = word & 0x3ffffff
            if imm & (1 << 25):
                imm -= 1 << 26
            name = local.get(start + pos + imm * 4)
            if name:
                delta = (SERVICES[name] - (CODE + pos)) >> 2
                struct.pack_into("<I", code, pos, 0x94000000 | (delta & 0x3ffffff))
                patched.add(pos)
        return bytes(code)


def run(code, layout, lengths, statuses, limit, start_ok, routine, play_rtp, states, publish, afs=0):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x3000), (SERVICE, 0x1000), (DATA, 0x20000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for addr in (*SERVICES.values(), *METHODS.values()):
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    for name, addr in METHODS.items():
        h = 0xc6a7b29b if name == "set_data" else 0x784b3854 if name in ("get_state", "fifo_afs") else (
            0x1d0adf6e if name == "set_aei" else 0x847a0830)
        uc.mem_write(addr - 4, struct.pack("<I", h))
    haptic, funcs, nodes, output = (DATA + x for x in (0x1000, 0x3000, 0x4000, 0xa000))
    stride = 0x500
    def put(offset, val, size=8):
        uc.mem_write(haptic + offset, val.to_bytes(size, "little"))
    put(layout["rtp"], output)
    put(layout["start_buf"], nodes)
    put(layout["current"], nodes)
    put(layout["func"], funcs)
    put(layout["limit"], limit, 4)
    put(layout["routine"], routine, 1)
    put(layout["done"], 1, layout["done_bytes"])
    put(layout["mode"], 0, layout["mode_bytes"])
    for name, addr in METHODS.items():
        uc.mem_write(funcs + layout[name], struct.pack("<Q", addr))
    for i in range(16):
        node = nodes + i * stride
        uc.mem_write(node, bytes([statuses[i] if i < len(statuses) else 0xaa]))
        uc.mem_write(node + 2, struct.pack("<h", lengths[i] if i < len(lengths) else 0))
        uc.mem_write(node + 8, struct.pack("<Q", nodes + ((i + 1) % 16) * stride))
        uc.mem_write(node + 0x18, bytes((i * 19 + j) & 255 for j in range(1000)))
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, haptic + layout["work"])
    events, sleeps, reads = [], 0, 0
    names = {v: k for k, v in {**SERVICES, **METHODS}.items()}

    def service(machine, pc, size, context):
        nonlocal sleeps, reads
        name = names[pc]
        x = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
        result = 0
        if name == "memcpy":
            dst, src, length = x
            if not output <= dst <= output + 16000 or not nodes <= src < nodes + 16 * stride or length > 1000:
                raise AssertionError("Unexpected copy")
            events.append([name, dst - output, (src - nodes) // stride, (src - nodes) % stride, length])
            if length:
                machine.mem_write(dst, bytes(machine.mem_read(src, length)))
            result = dst
        elif name == "msleep":
            sleeps += 1
            events.append([name, x[0]])
            if publish and sleeps == publish:
                machine.mem_write(nodes, b"\x55")
        elif name == "richtap_rtp_start":
            if x[0] != haptic:
                raise AssertionError("Unexpected start")
            events.append([name])
            result = start_ok
            if start_ok:
                machine.mem_write(haptic + layout["play_mode"], bytes([layout["rtp_mode"] if play_rtp else 0]))
        elif name == "richtap_update_fifo_data":
            if x[0] != haptic:
                raise AssertionError("Unexpected FIFO")
            events.append([name, x[1] & 0xffffffff])
            machine.mem_write(haptic + layout["current"], struct.pack("<Q", nodes + stride))
            machine.mem_write(haptic + layout["offset"], bytes(2))
        elif name == "set_data":
            if x[0] != haptic or x[1] != output or x[2] > 16000:
                raise AssertionError("Unexpected chip data")
            events.append([name, x[2], hashlib.sha256(machine.mem_read(output, x[2])).hexdigest()])
        elif name == "fifo_afs":
            if x[0] != haptic:
                raise AssertionError("Unexpected FIFO status")
            result = afs
            events.append([name, result])
        elif name == "get_state":
            if x[0] != haptic:
                raise AssertionError("Unexpected chip state")
            result = states[min(reads, len(states) - 1)]
            reads += 1
            events.append([name, result])
        elif name == "set_aei":
            if x[0] != haptic:
                raise AssertionError("Unexpected chip interrupt")
            events.append([name, x[1] & 255])
        else:
            if x[0] != haptic:
                raise AssertionError("Unexpected chip clear")
            events.append([name])
        machine.reg_write(arm.UC_ARM64_REG_X0, result)

    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE + 0x1ff)
    try:
        uc.emu_start(CODE, STOP, count=100000)
    except Exception as exc:
        raise RuntimeError(f"Emulation failed at PC {uc.reg_read(arm.UC_ARM64_REG_PC):#x}, {lengths=}, {statuses=}, {routine=}, {play_rtp=}, {events=}") from exc
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Worker did not return")
    def get(off, size):
        return int.from_bytes(uc.mem_read(haptic + off, size), "little")
    cursor = get(layout["current"], 8)
    return {"events": events, "cursor": (cursor - nodes) // stride, "offset": get(layout["offset"], 2),
            "done": get(layout["done"], layout["done_bytes"]), "mode": get(layout["mode"], layout["mode_bytes"]),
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
        ([4, 8], [0x55, 0x55], 16, 0, 1, 1, [0], 0),
        ([4, 8], [0x55, 0x55], 16, 1, 0, 1, [0], 0),
        ([4, 8], [0x55, 0x55], 16, 1, 1, 1, [0], 0),
        ([20], [0x55], 16, 1, 1, 1, [1, 0], 0),
        ([20], [0x55], 16, 1, 1, 0, [0], 0),
        ([4], [0xaa], 16, 1, 1, 1, [0], 0),
        ([4], [0xff], 16, 1, 1, 1, [0], 2),
        ([4], [0xff], 16, 1, 1, 1, [0], 0),
        ([4, 8], [0x55, 0x55], 16, 1, 1, 1, [0], 0, 1),
    ]
    rng = random.Random(86938)
    for _ in range(64):
        lengths = [rng.randint(1, 32) for _ in range(rng.randint(1, 5))]
        statuses = [0x55] * len(lengths)
        publish = rng.choice((0, 1, 2, 3))
        if publish:
            statuses[0] = 0xff
        scenarios.append((lengths, statuses, rng.randint(1, sum(lengths) + 5),
                          rng.choice((0, 1)), rng.choice((0, 1)), rng.choice((0, 1)),
                          rng.choice(([0], [1, 0])), publish, rng.choice((0, 0, 1))))
    cases = []
    for args in scenarios:
        before, after = run(old, STOCK, *args), run(new, layout, *args)
        if before != after:
            raise AssertionError(f"Worker differs for {args}: {before=} {after=}")
        cases.append({"input": args, "match": True, "events": len(after["events"]),
                      "trace_sha256": hashlib.sha256(json.dumps(after["events"]).encode()).hexdigest()})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "stock_layout_inferred": STOCK, "candidate_layout": layout, "cases": cases,
              "scope": "Valid buffers and simulated start, FIFO and chip services. Field meanings inferred. No hardware or scheduling validation."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
