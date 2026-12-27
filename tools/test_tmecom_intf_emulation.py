#!/usr/bin/env python3
"""Compare TMECom requests with simulated mailbox and wait services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = ("no_device", "no_request", "empty_request", "large_request", "no_response",
         "no_size", "large_response", "send_error", "timeout", "bad_packet",
         "success", "log_no_buffer", "log_no_size", "log_success",
         "log_send_error", "log_bad_length", "log_alloc_error")


def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        syms = elf.get_section_by_name(".symtab")
        ti = elf.get_section_index(".text")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        addresses = {}
        for i, section in enumerate(elf.iter_sections()):
            if section.name not in (".text", ".data", ".bss", ".rodata", ".rodata.str1.1", ".codetag.alloc_tags", ".data..percpu"):
                continue
            base = 0x10000000 + i * 0x10000
            addresses[i] = base
            uc.mem_map(base, max(4096, (section["sh_size"] + 4095) & ~4095))
            if section["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base, section.data())
        uc.mem_map(0x14000000, 0x10000)
        uc.mem_map(0x15000000, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        calls = {}
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for rel in rs.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                loc = addresses[ti] + rel["r_offset"]
                kind = rel["r_info_type"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    target = 0x14000000 + len(calls) * 4
                    calls[target] = sym.name
                else:
                    target = addresses[idx] + sym["st_value"] + rel["r_addend"]
                if kind in (282, 283):
                    word = (word & ~0x3ffffff) | (((target - loc) >> 2) & 0x3ffffff)
                elif kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                elif kind in (278, 284, 285, 286):
                    shift = {278: 0, 284: 1, 285: 2, 286: 3}[kind]
                    word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                else:
                    raise ValueError(f"Unsupported relocation {kind}")
                uc.mem_write(loc, struct.pack("<I", word))

        dev, request, response, sizeptr = 0x220000, 0x230000, 0x231000, 0x232000
        txbuf, rxbuf, task = 0x234000, 0x235000, 0x236000
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v & 0xffffffffffffffff))
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v & 0xffffffff))
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        def string(p):
            out = bytearray()
            for i in range(256):
                c = uc.mem_read(p+i, 1)[0]
                if not c: break
                out.append(c)
            return out.decode(errors="replace")
        def symbol(name):
            sym = syms.get_symbol_by_name(name)[0]
            return addresses[sym["st_shndx"]] + sym["st_value"]
        w64(symbol("tmedev"), 0 if case == "no_device" else dev)
        w64(dev, 0x240000)
        w64(dev+0x18, 0x241000)
        w64(dev+0xa0, txbuf)
        w64(task+0x710, 0x12345678)
        w64(sizeptr, 1025 if case == "large_response" else 16)
        uc.mem_write(request, b"request!")
        uc.mem_write(rxbuf+12, b"reply123")
        if case == "log_success":
            uc.mem_write(rxbuf+12, struct.pack("<III", 0, 123, 1))
        events = []
        allocations = []
        regs = [getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(4)]
        def hook(machine, addr, _size, _user):
            word = struct.unpack("<I", machine.mem_read(addr, 4))[0]
            if word & 0xffffffe0 == 0xd5384100:
                machine.reg_write(getattr(arm, "UC_ARM64_REG_X" + str(word & 31)), task)
                machine.reg_write(arm.UC_ARM64_REG_PC, addr+4)
                return
            if addr not in calls: return
            name = calls[addr]
            x = [machine.reg_read(reg) for reg in regs]
            ret = 0
            if name in ("_printk", "_dev_err", "_dev_info"):
                events.append([name, string(x[0] if name == "_printk" else x[1])])
            elif name in ("mutex_lock", "mutex_unlock"):
                events.append([name, x[0] == dev+0x48])
            elif name == "memcpy":
                machine.mem_write(x[0], bytes(machine.mem_read(x[1], x[2])))
                ret = x[0]
            elif name == "mbox_send_message":
                events.append([name, x[0] == 0x241000, r32(x[1])])
                ret = -5 if case in ("send_error", "log_send_error") else 0
                if case not in ("send_error", "log_send_error", "timeout"):
                    w32(dev+0x78, 12 if case == "bad_packet" else 24 if case == "log_success" else 20)
                    w64(dev+0x80, rxbuf)
                    machine.mem_write(dev+0xa8, b"\x01")
            elif name == "__kmalloc_cache_noprof":
                ptr = 0x237000 + len(allocations) * 0x100
                ret = 0 if case == "log_alloc_error" and not allocations else ptr
                allocations.append(ret)
                events.append([name, bool(ret)])
            elif name == "kfree":
                events.append([name, x[0] == 0 or x[0] in allocations])
            elif name in ("init_wait_entry", "finish_wait"):
                events.append([name])
            elif name == "prepare_to_wait_event":
                events.append([name])
                ret = 0
            elif name == "schedule_timeout":
                events.append([name])
                ret = 0
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, ret & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("log_"):
            fn, args = "tmelog_process_request", (0 if case == "log_no_buffer" else 1, 16, 0 if case == "log_no_size" else sizeptr)
        else:
            fn = "tmecom_process_request"
            args = (0 if case == "no_request" else request,
                    0 if case == "empty_request" else 1025 if case == "large_request" else 8,
                    0 if case == "no_response" else response, 0 if case == "no_size" else sizeptr)
        for reg, val in zip(regs, args): uc.reg_write(reg, val)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=50000)
        ret = uc.reg_read(arm.UC_ARM64_REG_W0)
        if ret & 0x80000000: ret -= 1 << 32
        return {"return": ret, "response_size": r64(sizeptr),
                "response": bytes(uc.mem_read(response, 8)).hex(),
                "log_size": r32(sizeptr), "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (a.stock, a.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    result = {row["case"]: row["stock"] for row in cases}
    passed = all(row["match"] for row in cases)
    passed &= result["no_device"]["return"] == -19
    passed &= result["send_error"]["return"] == -11
    passed &= result["timeout"]["return"] == -110
    passed &= result["bad_packet"]["return"] == -71
    passed &= result["success"]["return"] == 0 and result["success"]["response"] == b"reply123".hex()
    passed &= result["log_no_buffer"]["return"] == -22
    passed &= result["log_success"]["return"] == 0 and result["log_success"]["log_size"] == 123
    passed &= result["log_send_error"]["return"] == -11
    passed &= result["log_bad_length"]["return"] == -74
    passed &= result["log_alloc_error"]["return"] == -12
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": bool(passed), "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)


if __name__ == "__main__":
    main()
