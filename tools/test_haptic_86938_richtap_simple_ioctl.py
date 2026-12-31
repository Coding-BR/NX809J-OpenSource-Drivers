#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected RichTap ioctl commands using simulated user copies."""
import argparse
from collections import deque
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICES, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"
CALLS = {"_printk": SERVICES, "__arch_copy_to_user": SERVICES + 16,
         "__stack_chk_fail": SERVICES + 32, "queue_work_on": SERVICES + 80}
GAIN = SERVICES + 64


def extract(path, symbol):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        table = elf.get_section_by_name(".symtab")
        sym = table.get_symbol_by_name(symbol)[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            symbols = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size or rel["r_info_type"] != 283:
                    continue
                name = symbols.get_symbol(rel["r_info_sym"]).name
                target = CALLS.get(name, SERVICES + 48)
                delta = (target - (CODE + pos)) >> 2
                struct.pack_into("<I", code, pos, 0x94000000 | (delta & 0x3ffffff))
        return bytes(code)


def run(code, stock, cmd, fail, gain=None, queue_result=None, missing_queue=False, f0=None):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x4000), (SERVICES, 0x1000), (DATA, 0x8000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for addr in (*CALLS.values(), SERVICES + 48, GAIN):
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(GAIN - 4, struct.pack("<I", 0x1d0adf6e))
    task, file, haptic, user = (DATA + n for n in (0x1000, 0x2000, 0x3000, 0x5000))
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.mem_write(file + 0x20, struct.pack("<Q", haptic))
    funcs = DATA + 0x4000
    uc.mem_write(haptic + (0x5c8 if stock else 1320), struct.pack("<Q", funcs))
    uc.mem_write(funcs + (0x88 if stock else 120), struct.pack("<Q", GAIN))
    if f0 is not None:
        uc.mem_write(haptic + (0x60 if stock else 108), struct.pack("<I", f0))
    queue = DATA + 0x6000
    if not missing_queue:
        uc.mem_write(haptic + (0x448 if stock else 1128), struct.pack("<Q", queue))
    uc.mem_write(user, bytes([0xa5]) * 4)
    pointer = 0 if fail == "null" else user
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    needs_haptic = gain is not None or queue_result is not None or f0 is not None
    uc.reg_write(arm.UC_ARM64_REG_X0, file if stock else haptic if needs_haptic else cmd)
    uc.reg_write(arm.UC_ARM64_REG_X1, cmd if stock else gain if gain is not None else pointer)
    uc.reg_write(arm.UC_ARM64_REG_X2, (gain if gain is not None else pointer) if stock else 0)
    copies, gains, queues, recent = [], [], [], deque(maxlen=12)

    def hook(machine, pc, size, unused):
        recent.append(hex(pc - CODE))
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        base, reg = word & ~31, word & 31
        # Model the task pointer and the user-access register transitions.
        if base in (0xd5384100, 0xd53b4220, 0xd5382020):
            value = task if base == 0xd5384100 else 0
            machine.reg_write(arm.UC_ARM64_REG_X0 + reg, value)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif base in (0xd5182000, 0xd5182020, 0xd51b4220) or word in (0xd50343df, 0xd5033fdf):
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == SERVICES + 16:
            dst, src, n = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if n != 4:
                raise AssertionError("Unexpected user copy length")
            copies.append(n)
            result = n if fail or dst != user else 0
            if not result:
                machine.mem_write(dst, bytes(machine.mem_read(src, n)))
            machine.reg_write(arm.UC_ARM64_REG_X0, result)
        elif pc == GAIN:
            if machine.reg_read(arm.UC_ARM64_REG_X0) != haptic:
                raise AssertionError("Unexpected gain target")
            gains.append(machine.reg_read(arm.UC_ARM64_REG_X1) & 255)
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == CALLS["queue_work_on"]:
            cpu, wq, work = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if cpu != 32 or wq != queue or work != haptic + (0x668 if stock else 1456):
                raise AssertionError(f"Unexpected queue arguments {cpu=}, {wq=:#x}, {work=:#x}")
            queues.append([cpu, "stop_worker"])
            machine.reg_write(arm.UC_ARM64_REG_X0, queue_result)
        elif pc in (SERVICES + 32, SERVICES + 48):
            raise AssertionError("Unexpected external service")

    uc.hook_add(UC_HOOK_CODE, hook)
    try:
        uc.emu_start(CODE, STOP, count=2000)
    except Exception as exc:
        raise RuntimeError(f"Emulation failed at {uc.reg_read(arm.UC_ARM64_REG_PC):#x}, {stock=}, {cmd=:#x}, {fail=}, {recent=}") from exc
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Ioctl did not return")
    value = uc.reg_read(arm.UC_ARM64_REG_X0)
    if value & (1 << 63):
        value -= 1 << 64
    return {"return": value, "user_bytes": bytes(uc.mem_read(user, 4)).hex(),
            "copies": copies, "gains": gains, "queues": queues}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old = extract(a.stock, "richtap_file_unlocked_ioctl")
    new = extract(a.candidate, "richtap_simple_ioctl")
    cases = []
    for cmd in (0x5203, 0x5206, 0x5213):
        for fail in ("none", "copy_failure", "null") if cmd == 0x5203 else ("none",):
            # A truthy failure value asks the mock to reject the copy.
            failure = False if fail == "none" else fail
            before, after = run(old, True, cmd, failure), run(new, False, cmd, failure)
            if before != after:
                raise AssertionError(f"{cmd:#x} {fail}: {before=} {after=}")
            cases.append({"command": hex(cmd), "copy": fail, "match": True, **after})
    gain_code = extract(a.candidate, "richtap_gain_ioctl")
    for gain in (0, 1, 127, 128, 129, 255, (1 << 64) - 1):
        before = run(old, True, 0x5205, False, gain)
        after = run(gain_code, False, 0x5205, False, gain)
        if before != after:
            raise AssertionError(f"Gain {gain}: {before=} {after=}")
        cases.append({"command": "0x5205", "gain": gain, "match": True, **after})
    stop_code = extract(a.candidate, "richtap_queue_stop_ioctl")
    for queued in (0, 1):
        before = run(old, True, 0x5212, False, queue_result=queued)
        after = run(stop_code, False, 0x5212, False, queue_result=queued)
        if before != after:
            raise AssertionError(f"Queue result {queued}: {before=} {after=}")
        cases.append({"command": "0x5212", "queue_result": queued, "match": True, **after})
    missing = run(stop_code, False, 0x5212, False, queue_result=0, missing_queue=True)
    if missing["return"] != -19 or missing["queues"]:
        raise AssertionError(f"Missing queue guard failed: {missing}")
    f0_code = extract(a.candidate, "richtap_f0_ioctl")
    for value, failure in ((0, False), (1735, False), (0xffffffff, False),
                           (1735, "copy_failure"), (1735, "null")):
        before = run(old, True, 0x5211, failure, f0=value)
        after = run(f0_code, False, 0x5211, failure, f0=value)
        if before != after:
            raise AssertionError(f"F0 {value}: {before=} {after=}")
        cases.append({"command": "0x5211", "f0": value, "copy_failure": failure, "match": True, **after})
    result = {"stock_sha256": STOCK_SHA, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "candidate_missing_queue_guard": missing,
              "scope": "Selected commands only. User access, logging and queueing are simulated. No ioctl registration or hardware test."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
