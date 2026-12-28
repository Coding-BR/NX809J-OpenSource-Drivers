#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected PM8941 paths in ARM64 emulation. No device access."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STUB, MEM, STACK, STOP = 0x5000000, 0x6000000, 0x6100000, 0x6200000
FUNCS = ("pm8941_pwrkey_hw_init", "pm8941_pwrkey_irq",
         "pm8941_reboot_notify", "zte_set_timer",
         "pm8941_pwrkey_freeze", "pm8941_pwrkey_restore",
         "pm8941_pwrkey_suspend", "pm8941_pwrkey_resume",
         "pwrkey_timer", "pwrkey_poweroff", "pm8941_pwrkey_probe")
DATA = ("jiffies", "reboot_mode", "system_wq", "pm_suspend_target_state")
MASK = (1 << 64) - 1


class Module:
    def __init__(self, path):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.path = path
        self.calls = []
        self.options = {}
        self.externals = {}
        self.names = {}
        for address, size in ((STUB, 0x10000), (MEM, 0x10000),
                              (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(address, size)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64" and elf["e_type"] == "ET_REL"
            symtab = elf.get_section_by_name(".symtab")
            bases = {}
            for i, sec in enumerate(elf.iter_sections()):
                if not sec["sh_flags"] & 2 or not sec["sh_size"]:
                    continue
                base = 0x100000 + i * 0x10000
                assert sec["sh_size"] <= 0x10000
                bases[i] = base
                uc.mem_map(base, (sec["sh_size"] + 4095) & ~4095)
                if sec["sh_type"] != "SHT_NOBITS":
                    uc.mem_write(base, sec.data())

            def address(sym):
                if sym["st_shndx"] == "SHN_UNDEF":
                    name = sym.name
                    if name not in self.externals:
                        index = len(self.externals)
                        addr = STUB + (0x8000 + index * 16 if name in DATA else index * 4)
                        self.externals[name] = addr
                        if name not in DATA:
                            self.names[addr] = name
                            uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
                    return self.externals[name]
                return bases[sym["st_shndx"]] + sym["st_value"]

            self.gpio_initialized = None
            for sym in symtab.iter_symbols():
                if sym.name.endswith(("key_gpio_initialized", "gpio_initialized")):
                    self.gpio_initialized = address(sym)
            assert self.gpio_initialized is not None
            self.fn = {}
            for name in FUNCS:
                sym, = symtab.get_symbol_by_name(name)
                self.fn[name] = address(sym)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in bases:
                    continue
                # Only instruction relocations are needed for these direct calls.
                if elf.get_section(sec["sh_info"]).name != ".text":
                    continue
                for rel in sec.iter_relocations():
                    kind = rel["r_info_type"]
                    if kind == 0:
                        continue
                    pc = bases[sec["sh_info"]] + rel["r_offset"]
                    sym = symtab.get_symbol(rel["r_info_sym"])
                    target = address(sym) + rel["r_addend"]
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
                        raise ValueError(f"Unsupported text relocation {kind}")
                    uc.mem_write(pc, struct.pack("<I", word))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0x7fff)

    def put(self, addr, fmt, value):
        self.uc.mem_write(addr, struct.pack(fmt, value))

    def get(self, addr, fmt):
        return struct.unpack(fmt, self.uc.mem_read(addr, struct.calcsize(fmt)))[0]

    def string(self, addr):
        return bytes(self.uc.mem_read(addr, 64)).split(b"\0", 1)[0]

    def log_arguments(self, fmt_addr, registers):
        fmt = self.string(fmt_addr).decode()
        # All examined diagnostics use these kernel printf conversions.
        conversions = re.findall(r"%(?:0[0-9]+)?[sduxX%]", fmt)
        assert len(conversions) == fmt.count("%"), fmt
        args = iter(registers)
        values = []
        for conversion in conversions:
            if conversion == "%%":
                continue
            value = next(args)
            if conversion.endswith("s"):
                values.append(self.string(value).decode())
            else:
                value &= 0xffffffff
                if conversion.endswith("d") and value & 0x80000000:
                    value -= 1 << 32
                values.append(value)
        return (fmt, tuple(values))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(7)]
        result = 0
        if name == "regmap_update_bits_base":
            self.calls.append((name, x[0], x[1] & 0xffffffff, x[2] & 0xffffffff, x[3] & 0xffffffff))
            result = self.options.get("update_error", 0)
        elif name == "regmap_read":
            self.calls.append((name, x[0], x[1] & 0xffffffff))
            result = self.options.get("read_error", 0)
            if not result:
                value = self.options.get("status", 0)
                if self.options.get("probe"):
                    value = {0x101: self.options.get("revision", 0),
                             0x105: self.options.get("subtype", 0),
                             0x171: self.options.get("hw_debounce", 7)}.get(x[1] & 0xffffffff, 0)
                    if self.options.get("read_fail_addr") == (x[1] & 0xffffffff):
                        result = -5
                if not result:
                    self.put(x[2], "<I", value)
        elif name == "devm_kmalloc":
            self.calls.append((name, x[1]))
            result = 0 if self.options.get("alloc_fail") else MEM + 0x1000
            if result:
                uc.mem_write(result, bytes(x[1]))
        elif name == "of_device_get_match_data":
            result = 0 if self.options.get("no_match") else MEM + 0x2000
        elif name == "dev_get_regmap":
            self.calls.append((name, x[0]))
            result = 0 if self.options.get("no_regmap") or (
                self.options.get("fallback") and x[0] == MEM + 0x7600) else MEM + 0x6000
        elif name == "__of_get_address":
            self.calls.append((name, x[1]))
            result = (MEM + 0x7700 + 4 * x[1]) if (
                not self.options.get("no_address") and
                (not x[1] or self.options.get("pbs"))) else 0
        elif name == "platform_get_irq":
            result = self.options.get("irq", 42)
        elif name == "of_find_property":
            result = MEM + 0x7800 if self.options.get("pull") else 0
        elif name == "of_property_read_variable_u32_array":
            prop = self.string(x[1])
            if prop == b"debounce":
                value = self.options.get("delay")
            elif prop == b"linux,code":
                value = self.options.get("code")
            else:
                raise AssertionError(prop)
            if value is None:
                result = -22
            else:
                self.put(x[2], "<I", value)
        elif name == "devm_input_allocate_device":
            result = 0 if self.options.get("input_fail") else MEM + 0x3000
        elif name == "input_set_capability":
            self.calls.append((name, x[0], x[1], x[2]))
        elif name == "input_register_device":
            self.calls.append((name, x[0]))
            result = self.options.get("input_error", 0)
        elif name == "register_reboot_notifier":
            self.calls.append((name, x[0]))
            result = self.options.get("notifier_error", 0)
        elif name in ("device_set_wakeup_capable", "device_wakeup_enable"):
            self.calls.append((name, x[0]))
        elif name == "init_timer_key":
            self.calls.append((name, x[0], bool(x[1]), x[2]))
        elif name == "__devm_add_action":
            self.actions = getattr(self, "actions", 0) + 1
            result = self.options.get("action_error", 0)
        elif name in ("timer_shutdown_sync", "cancel_work_sync"):
            self.calls.append((name, x[0]))
        elif name == "regmap_write":
            self.calls.append((name, x[0], x[1] & 0xffffffff, x[2] & 0xffffffff))
        elif name in ("disable_irq", "devm_free_irq", "irq_set_irq_wake"):
            self.calls.append((name, x[0], x[1], x[2]) if name == "devm_free_irq"
                              else (name, x[0], x[1]) if name == "irq_set_irq_wake"
                              else (name, x[0]))
        elif name == "devm_request_threaded_irq":
            self.calls.append((name, x[0], x[1] & 0xffffffff, bool(x[2]),
                               bool(x[3]), x[4], self.string(x[5]), x[6]))
            result = self.options.get("request_error", 0)
        elif name == "queue_work_on":
            self.calls.append((name, x[0], x[1], x[2]))
        elif name == "of_find_compatible_node":
            self.calls.append((name, self.string(x[2])))
            result = MEM + 0x7300 if self.options.get("node") else 0
        elif name == "of_get_next_available_child":
            result = MEM + 0x7400 if not x[1] else 0
        elif name == "of_get_named_gpio":
            self.calls.append((name, self.string(x[1]), x[2]))
            result = self.options.get("found_gpio", 42)
        elif name == "gpio_to_desc":
            self.calls.append((name, x[0] & 0xffffffff))
            result = MEM + 0x7000
        elif name == "gpiod_get_raw_value":
            self.calls.append((name,))
            result = self.options.get("gpio_value", 0)
        elif name == "is_s2_warm_reset":
            result = self.options.get("warm", 0)
        elif name in ("panic", "kernel_restart"):
            self.calls.append((name, self.string(x[0])))
            self.terminal = True
            uc.emu_stop()
        elif name == "input_event":
            self.calls.append((name, x[0], x[1] & 0xffffffff, x[2] & 0xffffffff, x[3] & 0xffffffff))
        elif name == "ktime_get":
            result = self.options.get("now", 1000000)
        elif name == "socinfo_get_ftm_flag":
            result = self.options.get("ftm", 0)
        elif name == "mod_timer":
            self.calls.append((name, x[0], x[1]))
            # timer_list.expires is at offset 0x10 on the examined ARM64 ABI.
            # Observe the value on entry, before the mocked kernel can change it.
            self.timer_entry_expires = self.get(x[0] + 0x10, "<Q")
        elif name == "timer_delete":
            self.calls.append((name, x[0]))
        elif name == "strcmp":
            a, b = self.string(x[0]), self.string(x[1])
            result = (a > b) - (a < b)
        elif name in ("_dev_err", "_dev_info", "_dev_dbg"):
            self.logs.append((name, self.log_arguments(x[1], x[2:])))
        elif name == "usleep_range_state":
            self.calls.append((name, x[0], x[1], x[2]))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected external call {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def reset(self, **options):
        self.uc.mem_write(MEM, bytes(0x10000))
        self.calls = []
        self.logs = []
        self.options = options
        self.terminal = False
        self.timer_entry_expires = None
        self.put(self.gpio_initialized, "<B", 0)
        self.put(MEM + 0x7400, "<Q", MEM + 0x7500)
        self.uc.mem_write(MEM + 0x7500, self.options.get("child_name", "vol_up").encode() + b"\0")
        if "pm_suspend_target_state" in self.externals:
            self.put(self.externals["pm_suspend_target_state"], "<I", options.get("suspend", 0))
        if "system_wq" in self.externals:
            self.put(self.externals["system_wq"], "<Q", MEM + 0x7100)
        if "jiffies" in self.externals:
            self.put(self.externals["jiffies"], "<Q", 12345)
        if "reboot_mode" in self.externals:
            self.put(self.externals["reboot_mode"], "<I", options.get("reboot_mode", 0))

    def probe_fixture(self, **opts):
        self.reset(probe=True, **opts)
        self.actions = 0
        pdev = MEM + 0x5000
        self.put(pdev + 0x70, "<Q", MEM + 0x7600)
        self.put(pdev + 0x2f8, "<Q", MEM + 0x7900)
        self.put(MEM + 0x7600 + 0x2e8, "<Q", MEM + 0x7900)
        self.put(MEM + 0x7600 + 0x60, "<Q", MEM + 0x7a00)
        self.uc.mem_write(MEM + 0x7700, bytes.fromhex("0000010000000300"))
        data = MEM + 0x2000
        kind = opts.get("kind", 0)
        names = ("pm8941_pwrkey", "pm8941_resin", "pmic_pwrkey", "pmic_resin")
        self.put(data, "<I", (2, 1, 0, 0)[kind])
        self.put(data + 4, "<I", (1, 2, 128, 64)[kind])
        self.put(data + 8, "<B", int(kind < 2))
        self.put(data + 9, "<B", int(kind < 2))
        self.put(data + 10, "<B", int(kind >= 2))
        self.put(data + 16, "<Q", MEM + 0x4000)
        self.put(data + 24, "<Q", MEM + 0x4100)
        self.uc.mem_write(MEM + 0x4000, names[kind].encode() + b"\0")
        self.uc.mem_write(MEM + 0x4100, b"input0\0")
        return pdev

    def invoke(self, name, *args):
        uc = self.uc
        for i, arg in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, arg & MASK)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name], STOP, count=3000)
        assert self.terminal or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, name
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff

    def fixture(self, **opts):
        self.reset(**opts)
        p, data, inp, name = (MEM + n for n in (0x1000, 0x2000, 0x3000, 0x4000))
        for off, val in ((0, MEM + 0x5000), (24, MEM + 0x6000), (32, inp), (96, data)):
            self.put(p + off, "<Q", val)
        for off, val in ((12, 0x100), (40, opts.get("revision", 0)),
                         (44, opts.get("subtype", 0)), (72, 116),
                         (76, opts.get("debounce", 0))):
            self.put(p + off, "<I", val)
        self.put(p + 92, "<B", opts.get("last", 0))
        self.put(p + 93, "<B", opts.get("pull", 0))
        self.put(data, "<I", opts.get("pull_bit", 2))
        self.put(data + 4, "<I", 128)
        self.put(data + 16, "<Q", name)
        self.put(data + 9, "<B", opts.get("supports", 1))
        self.put(p + 0xb0, "<I", opts.get("gpio", 0))
        self.put(MEM + 0x5000 + 0x98, "<Q", p)
        self.put(MEM + 0x5000 + 0x10c, "<H", opts.get("wake", 0))
        self.put(MEM + 0x5000 + 0x148, "<Q", MEM + 0x7200 if opts.get("wake") else 0)
        self.put(inp, "<Q", name)
        self.uc.mem_write(name, opts.get("name", "pmic_pwrkey").encode() + b"\0")
        return p


def run(args):
    modules = [Module(args.stock), Module(args.candidate)]
    counts = {}
    def compare(label, outputs):
        assert outputs[0] == outputs[1], (label, outputs)
        assert modules[0].logs == modules[1].logs, (label, modules[0].logs, modules[1].logs)
        counts[label] = counts.get(label, 0) + 1

    for subtype, supports, pull, bit, error in itertools.product((0, 3, 4, 9), (0, 1), (0, 1), (0, 2), (0, -5)):
        out = []
        for m in modules:
            p = m.fixture(subtype=subtype, supports=supports, pull=pull, pull_bit=bit, update_error=error)
            ret = m.invoke("pm8941_pwrkey_hw_init", p)
            out.append((ret, m.calls.copy()))
        compare("hardware_init", out)
    for status, debounce, last, ftm, error, name in itertools.product(
            (0, 128), (0, 100), (0, 1), (0, 1), (0, -5), ("pmic_pwrkey", "pmic_resin")):
        out = []
        for m in modules:
            p = m.fixture(status=status, debounce=debounce, last=last, ftm=ftm,
                          read_error=error, name=name)
            ret = m.invoke("pm8941_pwrkey_irq", 1, p)
            out.append((ret, m.calls.copy(), m.get(p + 80, "<Q"), m.get(p + 92, "<B")))
        compare("irq", out)
    for code, revision, mode, error in itertools.product((1, 2, 3, 4), (0, 1), (0, 1), (0, -5)):
        out = []
        for m in modules:
            p = m.fixture(revision=revision, reboot_mode=mode, update_error=error)
            ret = m.invoke("pm8941_reboot_notify", p + 48, code, 0)
            out.append((ret, m.calls.copy()))
        compare("reboot_notifier", out)
    for ftm in (0, 1):
        out = []
        for m in modules:
            p = m.fixture(ftm=ftm)
            m.invoke("zte_set_timer", p)
            out.append(m.calls.copy())
        compare("longpress_timer", out)
    # Stock writes timer->expires before mod_timer. The candidate leaves the
    # field to the kernel API, which is important when a timer is pending.
    # This is an intentional difference, not a claim of timer-wheel emulation.
    for ftm, initial in itertools.product((0, 1), (0, 12345)):
        for m in modules:
            p = m.fixture(ftm=ftm)
            m.put(p + 0x78, "<Q", initial)
            m.invoke("zte_set_timer", p)
        expected = 12345 + (750 if ftm else 2500)
        assert modules[0].timer_entry_expires == expected
        assert modules[1].timer_entry_expires == initial
        counts["timer_entry_difference_review"] = counts.get("timer_entry_difference_review", 0) + 1
    for callback, suspend, wake, error in itertools.product(
            ("freeze", "restore", "suspend", "resume"), (0, 3), (0, 1), (0, -5)):
        out = []
        for m in modules:
            m.fixture(suspend=suspend, wake=wake, update_error=error, request_error=error)
            ret = m.invoke("pm8941_pwrkey_" + callback, MEM + 0x5000)
            out.append((ret, m.calls.copy()))
        compare("power_management", out)
    for ftm in (0, 1):
        out = []
        for m in modules:
            p = m.fixture(ftm=ftm)
            m.invoke("pwrkey_timer", p + 0x68)
            out.append(m.calls.copy())
        compare("timer_work_dispatch", out)
    for gpio, value, warm, pbs, node, child in itertools.product(
            (0, 42, 0xffffffea), (0, 1, -5), (0, 1), (0, 0x300),
            (0, 1), ("vol_up", "other")):
        out = []
        for m in modules:
            p = m.fixture(gpio=gpio, gpio_value=value, warm=warm, node=node, child_name=child)
            m.put(p + 16, "<I", pbs)
            m.invoke("pwrkey_poweroff", p + 0x90)
            out.append(m.calls.copy())
        compare("longpress_work", out)
    for kind, fallback, pbs, warm, pull in itertools.product(
            range(4), (0, 1), (0, 1), (0, 1), (0, 1)):
        out = []
        for m in modules:
            pdev = m.probe_fixture(kind=kind, fallback=fallback, pbs=pbs, warm=warm, pull=pull)
            ret = m.invoke("pm8941_pwrkey_probe", pdev)
            out.append((ret, m.calls.copy()))
        compare("probe_success_and_optional_pbs", out)
    for fault in ({"delay": 0}, {"delay": 2000001}, {"alloc_fail": 1},
                  {"no_match": 1}, {"no_regmap": 1}, {"no_address": 1},
                  {"irq": -22}, {"read_fail_addr": 0x101},
                  {"read_fail_addr": 0x105}, {"read_fail_addr": 0x171},
                  {"input_fail": 1}, {"update_error": -5},
                  {"request_error": -5}, {"input_error": -5}, {"notifier_error": -5}):
        out = []
        for m in modules:
            pdev = m.probe_fixture(**fault)
            ret = m.invoke("pm8941_pwrkey_probe", pdev)
            out.append((ret, m.calls.copy()))
        compare("probe_failures", out)
    for subtype, delay, code, pbs in itertools.product(
            (3, 4, 9), (1, 15625, 2000000), (None, 115), (0, 1)):
        out = []
        for m in modules:
            pdev = m.probe_fixture(kind=2, subtype=subtype, delay=delay, code=code, pbs=pbs)
            ret = m.invoke("pm8941_pwrkey_probe", pdev)
            out.append((ret, m.calls.copy()))
        compare("probe_debounce_and_codes", out)
    # The candidate adds managed cleanup, including when registering it fails.
    candidate = modules[1]
    pdev = candidate.probe_fixture(action_error=-12)
    ret = candidate.invoke("pm8941_pwrkey_probe", pdev)
    assert ret == 0xfffffff4 and candidate.actions == 1
    assert [c[0] for c in candidate.calls][-2:] == ["timer_shutdown_sync", "cancel_work_sync"]
    counts["candidate_cleanup_failure"] = 1
    print(json.dumps({"scope": "ARM64 emulation with mocked kernel services",
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "passed": counts, "total": sum(counts.values()),
                      "limitations": ["No real workqueue, suspend or hardware execution", "No kernel loading",
                                      "Diagnostics compare format and scalar/string arguments on exercised paths",
                                      "Timer entry review assumes the examined HZ=250 ABI; no timer wheel is emulated"]}, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    run(p.parse_args())
