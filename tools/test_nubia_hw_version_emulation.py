#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Nubia hardware-version helpers in ARM64 emulation. No device access."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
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

            for name in ("nubia_get_hw_id", "nubia_get_hw_pcb_version", "charger_100W",
                         "charger_80W", "nubia_get_rf_band_by_gpio",
                         "nubia_get_pcb_table_item_by_gpio", "nubia_hw_pcb_version_show",
                         "nubia_hw_rf_band_show", "nubia_charge_version_show",
                         "hml_config_version_show", "debug_value_show", "debug_value_store",
                         "nubia_pcb_gpio1_v", "nubia_pcb_gpio2_v", "nubia_pcb_gpio3_v",
                         "nubia_rf_gpio1_v", "nubia_rf_gpio2_v", "debug_value",
                         "hw_pcb_gpio_map", "hw_rf_band_gpio_map", "nubia_hw_ver_probe",
                         "nubia_hw_ver_remove", "pcb_gpio3", "init_module", "cleanup_module"):
                sym, = tab.get_symbol_by_name(name)
                self.symbols[name] = address(sym)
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

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        result = 0
        if name == "strnlen":
            result = min(len(self.string(a)), b)
        elif name == "memcpy":
            if c:
                self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name == "snprintf":
            fmt = self.string(c)
            if fmt == b"%s":
                value = self.string(self.x(3))
            elif fmt == b"%d":
                v = self.x(3) & 0xffffffff
                value = str(v if v < 0x80000000 else v - 0x100000000).encode()
            else:
                raise AssertionError(f"Unexpected format {fmt!r}")
            if b:
                self.put(a, value[:b-1] + b"\0")
            result = len(value)
        elif name == "sscanf":
            try:
                value = int(self.string(a).split()[0])
                self.u32(c, value)
                result = 1
            except (ValueError, IndexError):
                result = 0
        elif name == "of_get_named_gpio":
            key = self.string(b).decode()
            self.events.append((name, key))
            keys = ("qcom,pcb-gpio1", "qcom,pcb-gpio2", "qcom,pcb-gpio3",
                    "qcom,rf-gpio1", "qcom,rf-gpio2")
            result = -517 if self.scenario.get("missing") == key else 10 + keys.index(key)
        elif name == "gpio_request":
            self.events.append((name, a & 0xffffffff, self.string(b)))
            result = -16 if self.scenario.get("request_fail") else 0
        elif name == "devm_kmalloc":
            self.events.append((name, b, c))
            result = 0 if self.scenario.get("fail") == "alloc" else MEM + 0x6000
        elif name == "devm_kfree":
            self.events.append((name,))
        elif name == "devm_pinctrl_get":
            self.events.append((name,))
            result = -517 if self.scenario.get("fail") == "pinctrl" else MEM + 0x6100
        elif name == "pinctrl_lookup_state":
            key = self.string(b).decode()
            self.events.append((name, key))
            state = "up" if key == "pull_up_default" else "down"
            result = -22 if self.scenario.get("fail") == state else MEM + (0x6200 if state == "up" else 0x6300)
        elif name == "pinctrl_select_state":
            state = "up" if b == MEM + 0x6200 else "down"
            self.events.append((name, state))
            result = -22 if self.scenario.get("fail") == "select_" + state else 0
            if not result:
                self.pull = state
        elif name == "devm_pinctrl_put":
            self.events.append((name,))
        elif name == "gpio_to_desc":
            gpio = a & 0xffffffff
            self.events.append((name, gpio))
            result = MEM + 0x8000 + gpio * 8
        elif name == "gpiod_direction_input":
            self.events.append((name, (a - MEM - 0x8000) // 8))
        elif name == "gpiod_get_raw_value":
            gpio = (a - MEM - 0x8000) // 8
            self.events.append((name, gpio, self.pull))
            if "bits" in self.scenario:
                result = (self.scenario["bits"] >> (2 * (gpio - 10) + (self.pull == "down"))) & 1
            else:
                result = (self.scenario.get("seed", 0) + gpio + (self.pull == "down")) % 2
        elif name == "msleep":
            self.events.append((name, a & 0xffffffff))
        elif name == "__platform_driver_register":
            driver_name = self.string(self.read(a + 0x28, 8))
            match = self.read(a + 0x50, 8)
            compatible = self.string(match + 64) if match else b""
            callbacks = tuple(next((n for n in ("nubia_hw_ver_probe", "nubia_hw_ver_remove")
                                    if self.symbols[n] == self.read(a + off, 8)), "unknown")
                              for off in (0, 8))
            self.events.append((name, driver_name, compatible, callbacks))
            result = -16 if self.scenario.get("fail") == "register" else 0
        elif name == "kobject_create_and_add":
            self.events.append((name, self.string(a), bool(b)))
            result = 0 if self.scenario.get("fail") == "kobject" else MEM + 0x6100
        elif name in ("sysfs_create_group", "sysfs_remove_group"):
            attrs = self.read(b + 24, 8)
            entries = []
            for i in range(16):
                attr = self.read(attrs + i * 8, 8)
                if not attr:
                    break
                entries.append((self.string(self.read(attr, 8)), self.read(attr + 8, 2),
                                bool(self.read(attr + 16, 8)), bool(self.read(attr + 24, 8))))
            else:
                raise AssertionError("Unterminated attribute group")
            self.events.append((name, tuple(entries)))
            if name == "sysfs_create_group":
                result = -12 if self.scenario.get("fail") == "sysfs" else 0
        elif name == "kobject_put":
            self.events.append((name,))
        elif name == "_printk" or name == "_dev_err":
            pass
        elif name == "__fortify_panic":
            raise AssertionError("Unexpected fortify panic")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def invoke(self, name, *args):
        for i, value in enumerate(args):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols[name], STOP, count=30000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0)

    def setup(self, pcb, rf, debug):
        for name, value in zip(("nubia_pcb_gpio1_v", "nubia_pcb_gpio2_v", "nubia_pcb_gpio3_v",
                                "nubia_rf_gpio1_v", "nubia_rf_gpio2_v"), (*pcb, *rf)):
            self.put(self.symbols[name], bytes([value]))
        self.u32(self.symbols["debug_value"], debug)
        self.put(MEM + 0x1000, b"seed\0" + bytes(59))

    def lifecycle(self, fail):
        self.scenario, self.events = {"fail": fail}, []
        self.u32(self.symbols["debug_value"], 0)
        result = self.invoke("init_module") & 0xffffffff
        if not result:
            self.invoke("cleanup_module")
        return result, self.events

    def probe(self, scenario):
        self.setup((0, 0, 0), (0, 0), 0)
        self.scenario, self.events, self.pull = scenario, [], "default"
        pdev = MEM + 0x3000
        self.put(pdev, bytes(0x1000))
        self.put(pdev + 0x2f8, struct.pack("<Q", MEM + 0x4000))
        self.u32(self.symbols["pcb_gpio3"], 0)
        result = self.invoke("nubia_hw_ver_probe", pdev) & 0xffffffff
        if result == 0:
            self.invoke("nubia_hw_ver_remove", pdev)
        vals = tuple(self.read(self.symbols[key], 1) for key in
                     ("nubia_pcb_gpio1_v", "nubia_pcb_gpio2_v", "nubia_pcb_gpio3_v",
                      "nubia_rf_gpio1_v", "nubia_rf_gpio2_v"))
        return result, self.events, vals, self.read(self.symbols["pcb_gpio3"], 4)

    def result(self, name, pcb, rf, debug, extra=None):
        self.setup(pcb, rf, debug)
        buf = MEM + 0x1000
        if name == "nubia_get_hw_pcb_version":
            self.invoke(name, buf if extra else 0)
            return bytes(self.uc.mem_read(buf, 32)).hex()
        if name.endswith("_show"):
            rv = self.invoke(name, 0, 0, buf) & 0xffffffff
            return rv, bytes(self.uc.mem_read(buf, 32)).hex()
        if name == "debug_value_store":
            self.put(MEM + 0x2000, extra + b"\0")
            rv = self.invoke(name, 0, 0, MEM + 0x2000, len(extra)) & MASK
            return rv, self.read(self.symbols["debug_value"], 4)
        if name == "nubia_get_rf_band_by_gpio":
            table = self.symbols["hw_rf_band_gpio_map"] if extra is not None else 0
            ptr = self.invoke(name, table, extra or 0)
            return self.string(ptr)
        if name == "nubia_get_pcb_table_item_by_gpio":
            table = self.symbols["hw_pcb_gpio_map"] if extra is not None else 0
            ptr = self.invoke(name, table, extra or 0)
            return ptr - table if ptr else -1
        return self.invoke(name) & 0xffffffff


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Module(a.stock), Module(a.candidate)
    counts, differences = {}, []

    def check(name, pcb=(0, 0, 0), rf=(0, 0), debug=0, extra=None):
        left = stock.result(name, pcb, rf, debug, extra)
        right = candidate.result(name, pcb, rf, debug, extra)
        counts[name] = counts.get(name, 0) + 1
        if left != right:
            differences.append({"function": name, "pcb": pcb, "rf": rf, "debug": debug,
                                "extra": extra, "stock": left, "candidate": right})

    values = (0, 1, 2, 3, 4, 255)
    for p1, p2, p3, debug in itertools.product(values, values, values, (0, 1, 2)):
        for name in ("nubia_get_hw_id", "charger_100W", "charger_80W",
                     "nubia_hw_pcb_version_show", "nubia_charge_version_show",
                     "hml_config_version_show", "debug_value_show"):
            check(name, (p1, p2, p3), debug=debug)
        for extra in (False, True):
            check("nubia_get_hw_pcb_version", (p1, p2, p3), debug=debug, extra=extra)
    for r1, r2, debug in itertools.product(values, values, (0, 1, 2)):
        for name in ("nubia_hw_rf_band_show",):
            check(name, rf=(r1, r2), debug=debug)
        for count in (None, *range(8)):
            check("nubia_get_rf_band_by_gpio", rf=(r1, r2), debug=debug, extra=count)
    for p1, p2, count in itertools.product(values, values, (None, *range(11))):
        check("nubia_get_pcb_table_item_by_gpio", (p1, p2, 0), extra=count)
    for value in (b"0", b"1", b"-1", b"42", b"bad"):
        check("debug_value_store", extra=value)
    for missing, fail, request_fail, seed in itertools.product(
            (None, "qcom,pcb-gpio1", "qcom,pcb-gpio2", "qcom,pcb-gpio3",
             "qcom,rf-gpio1", "qcom,rf-gpio2"),
            (None, "alloc", "pinctrl", "up", "down", "select_up", "select_down"),
            (False, True), (0, 1)):
        scenario = dict(missing=missing, fail=fail, request_fail=request_fail, seed=seed)
        left, right = stock.probe(scenario), candidate.probe(scenario)
        counts["probe_remove"] = counts.get("probe_remove", 0) + 1
        if left != right:
            differences.append({"function": "probe_remove", "scenario": scenario,
                                "stock": left, "candidate": right})
    for bits in range(1 << 10):
        left, right = stock.probe({"bits": bits}), candidate.probe({"bits": bits})
        counts["gpio_input_patterns"] = counts.get("gpio_input_patterns", 0) + 1
        if left != right:
            differences.append({"function": "gpio_input_patterns", "bits": bits,
                                "stock": left, "candidate": right})
    for fail in (None, "register", "kobject", "sysfs"):
        left, right = stock.lifecycle(fail), candidate.lifecycle(fail)
        counts["init_exit"] = counts.get("init_exit", 0) + 1
        if left != right:
            differences.append({"function": "init_exit", "fail": fail, "stock": left, "candidate": right})
    # Convert bytes in failed cases without masking the failing observation.
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": counts, "differing_cases": len(differences),
                      "differences": differences[:30],
                      "limitations": ["GPIO, pinctrl, platform and sysfs services are mocked",
                                      "Kernel formatting and memory services are mocked",
                                      "No hardware or kernel execution"]},
                     indent=2, default=lambda x: x.hex() if isinstance(x, bytes) else str(x)))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
