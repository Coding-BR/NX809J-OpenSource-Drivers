#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected soc_fan controls with mocked PWM, GPIO and power services."""
from unicorn import UC_HOOK_CODE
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
    def __init__(self, path, large_sections=False, extra_sections=()):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.externals, self.names, self.symbols = {}, {}, {}
        for addr, size in ((STUB, 0x10000), (MEM, 0x10000),
                           (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, size)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64"
            tab = elf.get_section_by_name(".symtab")
            bases = {}
            extra = 0
            for i, sec in enumerate(elf.iter_sections()):
                if sec["sh_flags"] & 2 and sec["sh_size"]:
                    if not large_sections:
                        assert sec["sh_size"] <= 0x10000
                    addr = 0x100000 + i * 0x10000 + extra
                    extra += max(0, ((sec["sh_size"] + 0xffff) & ~0xffff) - 0x10000)
                    assert addr + sec["sh_size"] < STUB
                    bases[i] = addr
                    uc.mem_map(addr, (sec["sh_size"] + 4095) & ~4095)
                    if sec["sh_type"] != "SHT_NOBITS":
                        uc.mem_write(addr, sec.data())

            def address(sym):
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    external_data = getattr(self, "external_data", {})
                    if sym.name in external_data:
                        return external_data[sym.name]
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
                if elf.get_section(sec["sh_info"]).name not in (".text", ".init.text", ".exit.text", ".rodata", ".data", ".init.data", ".exit.data", *extra_sections):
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
                    elif kind in (278, 284, 285, 286):
                        shift = {278: 0, 284: 1, 285: 2, 286: 3}[kind]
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
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "sscanf":
            assert self.string(b) == b"%d"
            match = re.match(rb"\s*([+-]?\d+)", self.string(a))
            if match:
                self.u32(c, int(match.group(1)))
                result = 1
        elif name == "sprintf":
            assert self.string(b) == b"%d\n"
            value = c & 0xffffffff
            if value >= 0x80000000:
                value -= 0x100000000
            data = f"{value}\n".encode()
            self.put(a, data + b"\0")
            result = len(data)
        elif name == "regulator_is_enabled":
            self.events.append((name,))
            result = int(self.power)
        elif name == "regulator_enable":
            self.events.append((name,))
            self.power = True
        elif name == "regulator_disable":
            self.events.append((name,))
            self.power = False
        elif name == "msleep":
            self.events.append((name, a & 0xffffffff))
            if a == 1000:
                self.u32(MEM + 0x3008, self.case["rpm"])
                self.byte(MEM + 0x3002, 3)
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x8000 + (a & 0xff) * 8
        elif name == "gpiod_get_raw_value":
            self.events.append((name, self.gpio))
            result = self.gpio
        elif name == "gpiod_direction_output_raw":
            self.events.append((name, b & 0xffffffff))
            self.gpio = b & 0xffffffff
        elif name == "pwm_apply":
            assert a == MEM + 0x5000 and b == MEM + 0x4000
            state = tuple(self.read(c + off, size) for off, size in
                          ((0, 8), (8, 8), (16, 4), (20, 1), (21, 1)))
            self.events.append((name, state))
            result = self.case["apply"]
        elif name == "hrtimer_start_range_ns":
            self.events.append((name, a == MEM + 0x3028, b, c, d & 0xffffffff))
        elif name in ("enable_irq", "disable_irq_nosync"):
            self.events.append((name, a & 0xffffffff))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup(self, case):
        self.case, self.events = case, []
        self.power, self.gpio = bool(case["power"]), case["gpio"]
        self.put(MEM + 0x2000, bytes(0x100))
        self.put(MEM + 0x3000, bytes(0x100))
        self.put(MEM + 0x4000, bytes(0x100))
        self.put(MEM + 0x5000, bytes(0x400))
        self.put(MEM + 0x5800, bytes(0x100))
        self.u64(self.symbols["chip"], MEM + 0x2000)
        self.u64(MEM + 0x2008, MEM + 0x3000)
        self.u64(MEM + 0x2048, MEM + 0x7000 if case["supply"] else 0)
        self.byte(MEM + 0x3000, case["level"])
        self.byte(MEM + 0x3001, 2)
        self.byte(MEM + 0x300c, case["enabled"])
        self.u32(MEM + 0x3010, 17)
        self.u32(MEM + 0x301c, 42)
        self.u64(MEM + 0x3068, MEM + 0x4000)
        self.u64(MEM + 0x4018, MEM + 0x5000)
        self.u64(MEM + 0x4020, 40000)
        self.u32(MEM + 0x4028, 1)
        self.u32(MEM + 0x4040, 0)
        self.byte(MEM + 0x4045, 0)
        self.u64(MEM + 0x5390, MEM + 0x5800)
        self.u64(MEM + 0x5818, STUB + 0x8000)
        counter = self.symbols.get("rpm_reset_count", self.symbols.get("nb_fan_rpm_check.rst_cnt"))
        assert counter is not None
        self.counter = counter
        self.u32(counter, 0)

    def snapshot(self):
        return (bytes(self.uc.mem_read(MEM + 0x3000, 0x20)).hex(), self.power,
                self.gpio, self.read(self.counter, 4))

    def scenario(self, case):
        self.setup(case)
        results = []
        for cmd in case["commands"]:
            if cmd in ("fan_enable_store", "fan_level_store", "fan_pwm_store"):
                raise AssertionError("Store requires a value")
            elif isinstance(cmd, tuple):
                name, value = cmd
                self.put(MEM + 0x1000, value.encode() + b"\0")
                ret = self.invoke(name, 0, 0, MEM + 0x1000, len(value)) & MASK
                results.append((name, ret, self.snapshot()))
            elif cmd.endswith("_show"):
                self.put(MEM + 0x1000, bytes(32))
                ret = self.invoke(cmd, 0, 0, MEM + 0x1000) & MASK
                results.append((cmd, ret, self.string(MEM + 0x1000).decode(), self.snapshot()))
            elif cmd == "timer":
                for phase in (1, 2, 3, 0):
                    self.byte(MEM + 0x3002, phase)
                    self.u32(MEM + 0x3004, case["rpm"])
                    ret = self.invoke("fan_hrtimer_hander", MEM + 0x3028) & MASK
                    results.append((cmd, phase, ret, self.snapshot()))
            elif cmd == "irq":
                ret = self.invoke("fan_speed_irq_proc", 42, MEM + 0x2000) & MASK
                results.append((cmd, ret, self.snapshot()))
            else:
                raise AssertionError(cmd)
        return results, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Module(args.stock), Module(args.candidate)
    for module in (stock, candidate):
        module.names[STUB + 0x8000] = "pwm_apply"
        module.uc.hook_add(UC_HOOK_CODE, module.service, begin=STUB + 0x8000, end=STUB + 0x8000)
        module.u32(STUB + 0x7ffc, 0xddd097d0)
        module.u32(STUB + 0x8000, 0xd65f03c0)
    from itertools import product
    sequences = [
        ["fan_enable_show", "fan_level_show", ("fan_enable_store", "1"),
         ("fan_level_store", "3"), "fan_level_show", ("fan_enable_store", "0"),
         ("fan_level_store", "4"), ("fan_enable_store", "1"), "fan_level_show"],
        [("fan_level_store", "0"), ("fan_level_store", "5"), ("fan_level_store", "6"),
         ("fan_level_store", "-1"), ("fan_level_store", "bad"),
         ("fan_pwm_store", "0"), ("fan_pwm_store", "100"), ("fan_pwm_store", "101"),
         ("fan_pwm_store", "-1"), ("fan_pwm_store", "bad")],
        ["timer", "irq", "fan_speed_show", "fan_speed_show"],
        ["fan_speed_show"] * 14,
    ]
    cases, differences, ownership_cases = 0, [], 0
    for level, enabled, supply, power, gpio, apply, rpm, commands in product(
            range(6), range(2), range(2), range(2), range(2), (0,),
            (0, 100, 101, 500), sequences):
        case = dict(level=level, enabled=enabled, supply=supply, power=power,
                    gpio=gpio, apply=apply, rpm=rpm, commands=commands)
        # Shared-rail ownership is intentionally different and tested separately.
        if supply:
            ownership_cases += 1
            continue
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right and len(differences) < 5:
            differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "shared_supply_cases_excluded": ownership_cases,
                      "scope": "No supply, successful PWM, usage_power=0. Failure and shared-supply behavior are tested separately.",
                      "differences": differences,
                      "limitations": ["PWM, GPIO, regulator, timer and sleep services are mocked",
                                      "Probe, device tree, actual timing and hardware are not tested"]},
                     indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
