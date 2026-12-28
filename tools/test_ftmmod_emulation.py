#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected ftmmod ARM64 behavior with mocked firmware and memory."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STUB, MEM, STACK, STOP = 0x5000000, 0x6000000, 0x6100000, 0x6200000
MASK = (1 << 64) - 1


class Module:
    def __init__(self, path):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.externals, self.names, self.symbols = {}, {}, {}
        self.bss = []
        for addr, size in ((STUB, 0x10000), (MEM, 0x10000),
                           (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, size)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64"
            tab = elf.get_section_by_name(".symtab")
            bases = {}
            for i, sec in enumerate(elf.iter_sections()):
                if sec["sh_flags"] & 2 and sec["sh_size"]:
                    assert sec["sh_size"] <= 0x10000
                    addr = 0x100000 + i * 0x10000
                    bases[i] = addr
                    if sec.name == ".bss":
                        self.bss.append((addr, sec["sh_size"]))
                    uc.mem_map(addr, (sec["sh_size"] + 4095) & ~4095)
                    if sec["sh_type"] != "SHT_NOBITS":
                        uc.mem_write(addr, sec.data())

            def address(sym):
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if sym.name not in self.externals:
                        addr = STUB + 16 * len(self.externals)
                        self.externals[sym.name] = addr
                        self.names[addr] = sym.name
                        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
                    return self.externals[sym.name]
                return bases[idx] + sym["st_value"]

            for sym in tab.iter_symbols():
                idx = sym["st_shndx"]
                if sym.name and isinstance(idx, int) and idx in bases:
                    self.symbols[sym.name] = address(sym)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in bases:
                    continue
                if elf.get_section(sec["sh_info"]).name not in (".text", ".init.text", ".exit.text", ".rodata", ".data", ".init.data", ".exit.data"):
                    continue
                for rel in sec.iter_relocations():
                    kind = rel["r_info_type"]
                    if not kind:
                        continue
                    pc = bases[sec["sh_info"]] + rel["r_offset"]
                    target = address(tab.get_symbol(rel["r_info_sym"])) + rel["r_addend"]
                    if kind == 257:
                        uc.mem_write(pc, struct.pack("<Q", target))
                        continue
                    word, = struct.unpack("<I", uc.mem_read(pc, 4))
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind == 277:
                        word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                    elif kind in (278, 285, 286):
                        shift = {278: 0, 285: 2, 286: 3}[kind]
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f"Unsupported relocation {kind}")
                    uc.mem_write(pc, struct.pack("<I", word))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0x7fff)

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def put(self, addr, data):
        if data:
            self.uc.mem_write(addr, data)

    def string(self, addr):
        if not addr:
            return b""
        result = bytearray()
        for i in range(1024):
            c = self.uc.mem_read(addr + i, 1)[0]
            if not c:
                return bytes(result)
            result.append(c)
        raise AssertionError("Unterminated test string")

    def u64(self, addr, value):
        self.put(addr, struct.pack("<Q", value & MASK))

    def u32(self, addr, value):
        self.put(addr, struct.pack("<I", value & 0xffffffff))

    def byte(self, addr, value):
        self.put(addr, bytes([value]))

    def read(self, addr, size):
        return int.from_bytes(self.uc.mem_read(addr, size), "little")

    def invoke(self, name, *args):
        for i, value in enumerate(args):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols[name], STOP, count=30000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "platform_device_register":
            self.events.append((name, self.string(self.read(a, 8)).decode(), self.read(a + 8, 4)))
            result = -16 if self.case["device_fail"] else 0
        elif name == "__platform_driver_probe":
            driver = self.string(self.read(a + 0x28, 8)).decode()
            self.events.append((name, driver, b == self.symbols["ftm_probe"]))
            result = -19 if self.case["driver_fail"] else 0
        elif name == "platform_driver_unregister":
            self.events.append((name, self.string(self.read(a + 0x28, 8)).decode()))
        elif name == "platform_device_unregister":
            self.events.append((name, self.string(self.read(a, 8)).decode()))
        elif name == "of_find_compatible_node":
            self.events.append((name, bool(a), bool(b), self.string(c).decode()))
            result = 0 if self.case["node"] == 0 else MEM + 0x5000
        elif name == "of_iomap":
            self.events.append((name, a == MEM + 0x5000, b & 0xffffffff))
            result = 0 if self.case["node"] == 1 else MEM + 0x6000
        elif name == "ioremap_prot":
            self.events.append((name, a, b, c))
            result = 0 if self.case["map_fail"] else MEM + 0x7000
        elif name == "sysfs_create_group":
            attrs = self.read(b + 24, 8)
            items = []
            for i in range(10):
                attr = self.read(attrs + 8 * i, 8)
                if not attr:
                    break
                items.append((self.string(self.read(attr, 8)).decode(), self.read(attr + 8, 2),
                              bool(self.read(attr + 16, 8)), bool(self.read(attr + 24, 8))))
            else:
                raise AssertionError("Unterminated attributes")
            self.events.append((name, self.string(self.read(b, 8)).decode(), items))
            result = -12 if self.case["group_fail"] else 0
        elif name == "is_secboot_device":
            result = self.case["secboot"]
        elif name == "qcom_scm_qseecom_call":
            request = bytes(uc.mem_read(b, 0x70))
            self.events.append((name, a, c, request.hex()))
            self.u64(b + 0x58, self.case["status"] | 0xa5a5a5a500000000)
            self.u64(b + 0x60, self.case["high"])
            self.u64(b + 0x68, 0x123456789abcdef0)
            result = -5 if self.case["qsee_fail"] else 0
        elif name == "snprintf":
            assert self.string(c) == b"%d\n"
            val = self.x(3) & 0xffffffff
            if val >= 0x80000000:
                val -= 0x100000000
            data = f"{val}\n".encode()
            self.put(a, data[:b-1] + b"\0")
            result = len(data)
        elif name == "sscanf":
            assert self.string(b) == b"%d"
            match = re.match(rb"\s*([+-]?\d+)", self.string(a))
            if match:
                self.u32(c, int(match.group(1)))
                result = 1
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary changed during simulated provider access")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        self.case, self.events = case, []
        for addr, size in self.bss:
            self.put(addr, bytes(size))
        self.put(self.externals["arm64_use_ng_mappings"], bytes([case["ng"]]))
        self.u32(MEM + 0x6004, 17)
        results = [self.invoke("init_module") & 0xffffffff]
        if not case["device_fail"] and not case["driver_fail"]:
            results.append(self.invoke("ftm_probe", MEM + 0x2000) & 0xffffffff)
        for name in ("show_secboot_status", "show_simlock_status", "show_permission_status",
                     "show_efs_recovery"):
            buf = MEM + 0x1000
            self.put(buf, bytes(32))
            ret = self.invoke(name, 0, 0, buf) & MASK
            results.append((name, ret, self.string(buf).decode()))
        for value in ("1", "0", "-1", "invalid"):
            buf = MEM + 0x1000
            self.put(buf, value.encode() + b"\0")
            ret = self.invoke("store_efs_recovery", 0, 0, buf, len(value)) & MASK
            results.append(("store", value, ret, self.read(MEM + 0x6004, 4)))
        self.invoke("cleanup_module")
        return results, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Module(args.stock), Module(args.candidate)
    from itertools import product
    cases, differences = 0, []
    for node, ng, map_fail, group_fail, device_fail, driver_fail, qsee_fail, status in product(
            range(3), range(2), range(2), range(2), range(2), range(2), range(2),
            (0, 0x40000000, 0xc0000000, 0xffffffff)):
        case = dict(node=node, ng=ng, map_fail=map_fail, group_fail=group_fail,
                    device_fail=device_fail, driver_fail=driver_fail, qsee_fail=qsee_fail,
                    status=status, high=0x12345678, secboot=ng)
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right and len(differences) < 5:
            differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": differences,
                      "limitations": ["Firmware calls and mapped memory are emulated",
                                      "Printk, real hardware, concurrency and kernel acceptance are unverified"]},
                     indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
