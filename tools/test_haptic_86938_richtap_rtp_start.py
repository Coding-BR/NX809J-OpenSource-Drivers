#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare RichTap RTP start sequences with simulated chip and sleep services."""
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
STOCK = {"lock": 0x2f0, "func": 0x5c8, "play_mode": 0x98, "play_go": 0x60,
         "get_glb_state": 0x160, "play_stop": 0x38, "rtp_mode": 2}
CANDIDATE = {"lock": 0x2d0, "func": 0x528, "play_mode": 0x80, "play_go": 0x50,
             "get_glb_state": 0x138, "play_stop": 0x28, "rtp_mode": 3}
SERVICES = {"mutex_lock": SERVICE, "mutex_unlock": SERVICE + 16,
            "usleep_range_state": SERVICE + 32, "_printk": SERVICE + 48}
METHODS = {"play_mode": SERVICE + 0x100, "play_go": SERVICE + 0x120,
           "get_glb_state": SERVICE + 0x140, "play_stop": SERVICE + 0x160}


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sym = next(s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == "richtap_rtp_start")
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        strings, addresses = {}, {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                symbol = table.get_symbol(rel["r_info_sym"])
                kind, addend = rel["r_info_type"], rel["r_addend"]
                if symbol.name in SERVICES:
                    target = SERVICES[symbol.name] + addend
                elif isinstance(symbol["st_shndx"], int):
                    section = elf.get_section(symbol["st_shndx"])
                    if not section.name.startswith(".rodata"):
                        raise ValueError("Unexpected data reference")
                    offset = symbol["st_value"] + addend
                    key = (symbol["st_shndx"], offset)
                    if key not in addresses:
                        address = DATA + 0x8000 + 0x100 * len(addresses)
                        addresses[key] = address
                        strings[address] = section.data()[offset:].split(b"\0", 1)[0] + b"\0"
                    target = addresses[key]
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
                    raise ValueError("Unexpected relocation type " + str(kind))
                struct.pack_into("<I", code, pos, word)
        return bytes(code), strings


def run(image, layout, ready_after, high_bits):
    code, strings = image
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x10000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for address, data in strings.items():
        uc.mem_write(address, data)
    haptic, functions = DATA + 0x1000, DATA + 0x3000
    uc.mem_write(haptic + layout["func"], struct.pack("<Q", functions))
    for name, address in METHODS.items():
        uc.mem_write(functions + layout[name], struct.pack("<Q", address))
        hash_value = (0x784b3854 if name == "get_glb_state" else
                      0x847a0830 if name == "play_stop" else 0x1d0adf6e)
        uc.mem_write(address - 4, struct.pack("<I", hash_value))
    for address in (*SERVICES.values(), *METHODS.values()):
        uc.mem_write(address, struct.pack("<I", 0xd65f03c0))
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, haptic)
    events, reads = [], 0
    names = {v: k for k, v in {**SERVICES, **METHODS}.items()}

    def service(machine, pc, size, context):
        nonlocal reads
        name = names[pc]
        x = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
        result = 0
        if name in ("mutex_lock", "mutex_unlock"):
            if x[0] != haptic + layout["lock"]:
                raise AssertionError("Unexpected mutex")
            events.append([name])
        elif name == "usleep_range_state":
            events.append([name, *x])
        elif name == "_printk":
            data = bytearray()
            for i in range(128):
                byte = bytes(machine.mem_read(x[0] + i, 1))
                if byte == b"\0":
                    break
                data.extend(byte)
            if b"no RTP_GO" in data:
                events.append(["log_timeout"])
            elif b"RTP_GO" in data:
                events.append(["log_ready"])
            else:
                raise AssertionError("Unexpected log message")
        else:
            if x[0] != haptic:
                raise AssertionError("Unexpected chip")
            if name == "play_mode":
                if x[1] != layout["rtp_mode"]:
                    raise AssertionError("Unexpected RTP mode")
                events.append([name, "RTP"])
            elif name == "play_go":
                events.append([name, x[1] & 255])
            elif name == "get_glb_state":
                reads += 1
                result = (high_bits | 8) if ready_after is not None and reads > ready_after else (high_bits | 7)
                events.append([name, result])
            else:
                events.append([name])
        machine.reg_write(arm.UC_ARM64_REG_X0, result)

    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE + 0x1ff)
    uc.emu_start(CODE, STOP, count=100000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("RTP start did not return")
    return {"return": uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    if stock_sha != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = extract(a.stock), extract(a.candidate)
    cases = []
    for ready_after in (0, 1, 2, 198, 199, 200, None):
        for high_bits in (0, 0x10, 0xf0):
            before = run(old, STOCK, ready_after, high_bits)
            after = run(new, CANDIDATE, ready_after, high_bits)
            if before != after:
                raise AssertionError(f"RTP start differs for {ready_after=}, {high_bits=}")
            trace = json.dumps(after["events"], separators=(",", ":")).encode()
            cases.append({"ready_after": ready_after, "high_bits": high_bits, "match": True,
                          "return": after["return"], "events": len(after["events"]),
                          "trace_sha256": hashlib.sha256(trace).hexdigest()})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "stock_layout_inferred": STOCK, "candidate_layout": CANDIDATE, "cases": cases,
              "scope": "Simulated callbacks and sleeps. RTP mode values and log categories are normalized. No hardware or real timing."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
