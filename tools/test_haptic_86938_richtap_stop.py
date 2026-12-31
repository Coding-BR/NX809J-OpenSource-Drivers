#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the isolated RichTap stop worker with simulated chip callbacks."""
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
STOCK = {"work": 0x668, "mode": 0x6bc, "mode_bytes": 4, "lock": 0x2f0, "func": 0x5c8,
         "irq_clear": 0xf0, "play_stop": 0x38, "set_rtp_aei": 0x110}
SERVICES = {"mutex_lock": SERVICE, "mutex_unlock": SERVICE + 16}
METHODS = {"irq_clear": SERVICE + 0x100, "play_stop": SERVICE + 0x120,
           "set_rtp_aei": SERVICE + 0x140}


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sym = next(s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == "richtap_stop_work")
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
                name = table.get_symbol(rel["r_info_sym"]).name
                if rel["r_info_type"] != 283 or rel["r_addend"] or name not in SERVICES:
                    raise ValueError("Unexpected relocation in stop worker")
                word, = struct.unpack_from("<I", code, pos)
                delta = (SERVICES[name] - (CODE + pos)) >> 2
                struct.pack_into("<I", code, pos, (word & 0xfc000000) | (delta & 0x3ffffff))
        return bytes(code)


def run(code, layout, state):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x10000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    haptic, functions = DATA + 0x1000, DATA + 0x3000
    def put64(address, value):
        uc.mem_write(address, struct.pack("<Q", value))
    put64(haptic + layout["func"], functions)
    uc.mem_write(haptic + layout["mode"], state.to_bytes(layout["mode_bytes"], "little"))
    for name, address in METHODS.items():
        put64(functions + layout[name], address)
        # Matching compiler type hashes for the simulated indirect calls.
        type_hash = 0x1d0adf6e if name == "set_rtp_aei" else 0x847a0830
        uc.mem_write(address - 4, struct.pack("<I", type_hash))
    for address in (*SERVICES.values(), *METHODS.values()):
        uc.mem_write(address, struct.pack("<I", 0xd65f03c0))
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, haptic + layout["work"])
    events = []
    names = {v: k for k, v in {**SERVICES, **METHODS}.items()}

    def service(machine, pc, size, context):
        name = names[pc]
        arg = machine.reg_read(arm.UC_ARM64_REG_X0)
        expected = haptic + layout["lock"] if name.startswith("mutex_") else haptic
        if arg != expected:
            raise AssertionError("Unexpected callback argument")
        current = int.from_bytes(machine.mem_read(haptic + layout["mode"], layout["mode_bytes"]), "little")
        event = [name, current]
        if name == "set_rtp_aei":
            event.append(machine.reg_read(arm.UC_ARM64_REG_X1) & 0xffffffff)
        events.append(event)

    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE + 0x1ff)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Stop worker did not return")
    final = int.from_bytes(uc.mem_read(haptic + layout["mode"], layout["mode_bytes"]), "little")
    return {"events": events, "state": final}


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
    cases = []
    for state in (0, 1):
        before, after = run(old, STOCK, state), run(new, layout, state)
        if before != after:
            raise AssertionError(f"Stop worker differs for {state=}: {before=} {after=}")
        cases.append({"initial_state": state, "match": True, "result": after})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "stock_layout_inferred": STOCK, "candidate_layout": layout, "cases": cases,
              "scope": "Isolated worker with mocked mutex and chip callbacks. No scheduling or hardware validation."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
