#!/usr/bin/env python3
"""Compare selected zlog_common ARM64 lifecycle paths with modeled kernel helpers."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import (Uc, UcError, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE,
                     UC_ERR_READ_UNMAPPED, UC_ERR_WRITE_UNMAPPED)
import unicorn.arm64_const as R

BASE, STRIDE = 0x100000, 0x10000
STUB, CLIENT, BUFFER, FORMAT, STACK, TASK, STOP = (
    0x2000000, 0x3000000, 0x3100000, 0x3200000, 0x4000000, 0x5000000, 0x200f000)


def reg(n):
    return getattr(R, "UC_ARM64_REG_X" + str(n))


def u64(x):
    return struct.pack("<Q", x & ((1 << 64) - 1))


def u32(x):
    return struct.pack("<I", x & 0xffffffff)


def load(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64 ELF")
        sections = list(elf.iter_sections())
        syms = elf.get_section_by_name(".symtab")
        symbols = list(syms.iter_symbols())
        image = [(i, s.name, s["sh_size"], s.data() if s["sh_type"] != "SHT_NOBITS" else b"")
                 for i, s in enumerate(sections) if s["sh_flags"] & 2 and s["sh_size"]]
        relocs = [(s["sh_info"], r["r_offset"], r["r_info_type"], r["r_info_sym"], r["r_addend"])
                  for s in sections if s["sh_type"] == "SHT_RELA"
                  and sections[s["sh_info"]]["sh_flags"] & 4
                  for r in s.iter_relocations()]
        return image, relocs, [(s.name, s["st_shndx"], s["st_value"]) for s in symbols]


def execute(image, function, case):
    sections, relocs, symbols = image
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    addresses = {}
    for i, name, size, data in sections:
        if size > STRIDE or i >= 256:
            raise ValueError("Section too large")
        addr = BASE + i * STRIDE
        addresses[i] = addr
        uc.mem_map(addr, STRIDE)
        if data:
            uc.mem_write(addr, data)
    for addr, size in ((STUB, 0x10000), (CLIENT, 0x10000), (BUFFER, 0x10000),
                       (FORMAT, 0x10000), (STACK, 0x100000), (TASK, 0x10000)):
        uc.mem_map(addr, size)
    externals = {}

    def resolve(index, addend):
        name, sh, value = symbols[index]
        if sh in addresses:
            return addresses[sh] + value + addend
        if sh == "SHN_UNDEF" and name:
            if name not in externals:
                externals[name] = STUB + len(externals) * 0x100
            return externals[name] + addend
        raise ValueError(f"Unmapped symbol {name} {sh}")

    for sh, offset, kind, sym, addend in relocs:
        pc = addresses[sh] + offset
        target = resolve(sym, addend)
        ins = int.from_bytes(uc.mem_read(pc, 4), "little")
        if kind in (282, 283):
            delta = (target - pc) >> 2
            if not -(1 << 25) <= delta < 1 << 25:
                raise ValueError("Branch out of range")
            ins = (ins & 0xfc000000) | (delta & 0x3ffffff)
        elif kind == 275:
            delta = ((target & ~4095) - (pc & ~4095)) >> 12
            ins = (ins & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
        elif kind in (277, 278, 284, 285, 286):
            shift = {277: 0, 278: 0, 284: 1, 285: 2, 286: 3}[kind]
            ins = (ins & ~0x3ffc00) | (((target & 4095) >> shift) << 10)
        else:
            raise ValueError("Unsupported code relocation " + str(kind))
        uc.mem_write(pc, u32(ins))

    def symbol_address(name):
        found = [(sh, value) for n, sh, value in symbols if n == name and sh in addresses]
        if len(found) != 1:
            raise ValueError("Missing or ambiguous symbol " + name)
        sh, value = found[0]
        return addresses[sh] + value

    server = symbol_address("g_zlog_server")
    uc.mem_write(server + 0x24c4, bytes([case["initialized"]]))
    uc.mem_write(server + 0x2400, u64(0x12340000))
    state = bytearray(0x120)
    state[0:4] = u32(3)
    state[4:11] = b"client\0"
    state[0x24:0x28] = b"dev\0"
    state[0x44:0x47] = b"ic\0"
    state[0x84:0x88] = b"mod\0"
    if case.get("optional"):
        state[0x24:0x28] = bytes(4)
        state[0x44:0x47] = bytes(3)
        state[0x84:0x88] = bytes(4)
    state[0xe0:0xe4] = u32(7)
    state[0xe4:0xe8] = u32(19)
    state[0xe8:0xf0] = u64(6)
    initial = case.get("record", b"prefix")
    state[0xf8:0x100] = u64(len(initial))
    state[0x100:0x108] = u64(2048)
    state[0x108:0x110] = u64(BUFFER if case.get("buffer", True) else 0)
    state[0x118] = int(case["registered"])
    uc.mem_write(CLIENT, bytes(state))
    uc.mem_write(BUFFER, initial + b"\0")
    fmt = case.get("format", b"hello")
    uc.mem_write(FORMAT, fmt + b"\0")
    if function == "zlog_register_client":
        descriptor = bytearray(0x30)
        descriptor[:4] = u32(7)
        for offset, loc, value in ((8, 0x200, b"client"), (16, 0x240, b"dev"),
                                   (24, 0x280, b"ic"), (32, 0x2c0, b"mod")):
            if case.get("optional") and offset != 8:
                continue
            descriptor[offset:offset+8] = u64(FORMAT + loc)
            uc.mem_write(FORMAT + loc, value + b"\0")
        uc.mem_write(FORMAT, bytes(descriptor))
        if case.get("duplicate"):
            uc.mem_write(server, bytes(state))
        if case.get("full"):
            for i in range(32):
                uc.mem_write(server + i * 0x120, u32(100 + i))
                uc.mem_write(server + i * 0x120 + 0x118, b"\1")
    calls, locks = [], []
    reverse = {v: k for k, v in externals.items()}

    def hook(machine, address, size, _):
        if address in reverse:
            name = reverse[address]
            x0, x1, x2 = (machine.reg_read(reg(i)) for i in range(3))
            ret = 0
            if name == "mutex_lock":
                locks.append(x0)
            elif name == "mutex_unlock":
                if not locks or locks.pop() != x0:
                    raise ValueError("Unbalanced mutex")
            elif name == "cancel_delayed_work":
                calls.append([name, x0 - server])
            elif name == "queue_delayed_work_on":
                calls.append([name, x0, x1, machine.reg_read(reg(2)) - server,
                              machine.reg_read(reg(3))])
                ret = 1
            elif name == "kfree":
                calls.append([name, x0])
            elif name in ("memset", "__memset"):
                machine.mem_write(x0, bytes([x1 & 255]) * x2)
                ret = x0
            elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof"):
                size = x2 if name == "__kmalloc_cache_noprof" else x0
                if size != 2048:
                    raise ValueError("Unexpected allocation size")
                calls.append(["allocate", size])
                ret = 0 if case.get("fail_alloc") else BUFFER
                if ret:
                    machine.mem_write(ret, bytes(2048))
            elif name == "strncpy":
                raw = bytes(machine.mem_read(x1, x2)).split(b"\0", 1)[0]
                machine.mem_write(x0, raw.ljust(x2, b"\0"))
                ret = x0
            elif name == "strncmp":
                left = bytes(machine.mem_read(x0, x2)).split(b"\0", 1)[0]
                right = bytes(machine.mem_read(x1, x2)).split(b"\0", 1)[0]
                ret = (left > right) - (left < right)
            elif name == "vsnprintf":
                if x2 != FORMAT:
                    raise ValueError("Unexpected format pointer")
                if case.get("format_error"):
                    ret = -22
                else:
                    if x1:
                        machine.mem_write(x0, fmt[:max(0, x1-1)] + b"\0")
                    ret = len(fmt)
            elif name == "_printk":
                pass
            else:
                raise ValueError("Unmodeled kernel call " + name)
            machine.reg_write(reg(0), ret & ((1 << 64)-1))
            machine.reg_write(R.UC_ARM64_REG_PC, machine.reg_read(R.UC_ARM64_REG_LR))
            return
        ins = int.from_bytes(machine.mem_read(address, 4), "little")
        if (ins & 0xffffffe0) == 0xd5384100:
            machine.reg_write(reg(ins & 31), TASK)
            machine.reg_write(R.UC_ARM64_REG_PC, address + 4)
        elif ins in (0xd503233f, 0xd50323bf):
            machine.reg_write(R.UC_ARM64_REG_PC, address + 4)

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.reg_write(R.UC_ARM64_REG_SP, STACK + 0xff000)
    uc.reg_write(R.UC_ARM64_REG_LR, STOP)
    arg = FORMAT if function == "zlog_register_client" else CLIENT
    uc.reg_write(reg(0), arg if case.get("client", True) else 0)
    uc.reg_write(reg(1), FORMAT if function == "zlog_client_record" else 123)
    try:
        uc.emu_start(symbol_address(function), STOP, count=10000)
    except UcError as exc:
        if (function == "zlog_unregister_client" and not case.get("client", True)
                and exc.errno == UC_ERR_READ_UNMAPPED):
            return {"fault": "unmapped_read"}
        if case.get("bad_buffer") and exc.errno == UC_ERR_WRITE_UNMAPPED:
            return {"fault": "unmapped_write"}
        if (function == "zlog_register_client" and case.get("optional")
                and case.get("duplicate") and exc.errno == UC_ERR_READ_UNMAPPED):
            return {"fault": "unmapped_read"}
        pc = uc.reg_read(R.UC_ARM64_REG_PC)
        raise RuntimeError(f"{function} {case} failed at {pc:#x}") from exc
    if uc.reg_read(R.UC_ARM64_REG_PC) != STOP or locks:
        raise ValueError("Function did not return cleanly")
    result = {"client": bytes(uc.mem_read(CLIENT, 0x120)).hex(),
              "buffer": bytes(uc.mem_read(BUFFER, 2048)).hex(), "calls": calls}
    if function == "zlog_register_client":
        ret = uc.reg_read(reg(0))
        result = {"return": ["slot_offset", ret - server] if server <= ret < server + 0x2400 else ret,
                  "slots": bytes(uc.mem_read(server, 0x2400)).hex(),
                  "buffer": result["buffer"], "calls": calls}
    if function == "zlog_client_record":
        result["return"] = uc.reg_read(reg(0)) & 0xffffffff
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    args = p.parse_args()
    stock, candidate = load(args.stock), load(args.candidate)
    functions = ("zlog_client_notify", "zlog_reset_client",
                 "zlog_unregister_client", "zlog_client_record", "zlog_register_client")
    results = []
    for fn in functions:
        cases = [
            ("active", {"initialized": 1, "registered": True}),
            ("not_initialized", {"initialized": 0, "registered": True}),
            ("null_client", {"initialized": 1, "registered": True, "client": False}),
            ("released_client", {"initialized": 1, "registered": False}),
        ]
        if fn == "zlog_register_client":
            cases = [("new", {"initialized": 1, "registered": True}),
                     ("duplicate", {"initialized": 1, "registered": True, "duplicate": True}),
                     ("full", {"initialized": 1, "registered": True, "full": True}),
                     ("allocation_failure", {"initialized": 1, "registered": True, "fail_alloc": True}),
                     ("optional_names", {"initialized": 1, "registered": True, "optional": True}),
                     ("optional_duplicate", {"initialized": 1, "registered": True,
                                             "optional": True, "duplicate": True}),
                     ("not_initialized", {"initialized": 0, "registered": True}),
                     ("null_descriptor", {"initialized": 1, "registered": True, "client": False})]
        if fn == "zlog_client_record":
            for label, initial, fmt, error in (
                    ("empty", b"", b"", False),
                    ("near_capacity", b"x" * 2046, b"abc", False),
                    ("at_capacity", b"x" * 2048, b"abc", False),
                    ("long_format", b"p", b"z" * 3000, False),
                    ("format_error", b"p", b"abc", True)):
                cases.append((label, {"initialized": 1, "registered": True,
                                      "record": initial, "format": fmt,
                                      "format_error": error}))
        if fn in ("zlog_reset_client", "zlog_client_record"):
            cases.append(("missing_buffer", {"initialized": 1, "registered": True,
                                              "buffer": False, "bad_buffer": True}))
        for label, case in cases:
            a, b = execute(stock, fn, case), execute(candidate, fn, case)
            if label in ("missing_buffer", "optional_duplicate"):
                expected = "unmapped_write" if label == "missing_buffer" else "unmapped_read"
                if a != {"fault": expected} or "fault" in b:
                    raise ValueError("Unexpected invalid input behavior in " + fn)
                results.append({"function": fn, "case": label,
                                "intentional_difference": "stock invalid pointer; candidate handles safely"})
                continue
            if fn == "zlog_unregister_client" and label == "null_client":
                if a != {"fault": "unmapped_read"} or "fault" in b or b["calls"]:
                    raise ValueError("Unexpected null unregister behavior")
                results.append({"function": fn, "case": label,
                                "intentional_difference": "stock null dereference; candidate returns"})
                continue
            if label == "released_client":
                baseline = execute(candidate, fn, {**case, "initialized": 0})
                if b != baseline or a == b:
                    raise ValueError("Unexpected released-client handling in " + fn)
                results.append({"function": fn, "case": label,
                                "intentional_difference": "candidate ignores released client"})
                continue
            # Freeing a record clears the dangling pointer only in the candidate.
            if fn == "zlog_unregister_client" and label == "active":
                old = bytearray.fromhex(a["client"])
                new = bytearray.fromhex(b["client"])
                if old[0x108:0x110] != u64(BUFFER) or new[0x108:0x110] != u64(0):
                    raise ValueError("Unexpected unregister pointer behavior")
                old[0x108:0x110] = new[0x108:0x110]
                a["client"] = old.hex()
            equal = a == b
            results.append({"function": fn, "case": label, "equal_after_documented_normalization": equal})
            if not equal:
                raise SystemExit(f"Unexpected difference in {fn}, case {label}")
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases_checked": len(results), "results": results,
                      "limitations": ["Kernel helpers and memory are modeled",
                        "Only selected lifecycle paths; no real scheduling or hardware",
                        "Formatting models literal strings only; PAC is skipped and SP_EL0 is modeled",
                        "Unregister intentionally clears the freed pointer"]}, indent=2))


if __name__ == "__main__":
    main()
