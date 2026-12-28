#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare scoped PM debug helpers with the stock ARM64 code."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm


class PmDebug(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        if "record_sleep_awake_time_vendor" in self.symbols:
            address = self.symbols["record_sleep_awake_time_vendor"]
            self.uc.hook_add(UC_HOOK_CODE, self.record, begin=address, end=address)
        for name in ("packet_v4_filter", "packet_v6_filter"):
            if name in self.symbols:
                address = self.symbols[name]
                self.uc.hook_add(UC_HOOK_CODE, self.packet, begin=address, end=address)
        if "pm_subsystems_resume_suspend" in self.symbols:
            address = self.symbols["pm_subsystems_resume_suspend"]
            self.uc.hook_add(UC_HOOK_CODE, self.subsystems, begin=address, end=address)

    def record(self, uc, pc, size, ctx):
        self.events.append(("record_sleep_awake_time_vendor", self.x(0) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def packet(self, uc, pc, size, ctx):
        name = next(n for n in ("packet_v4_filter", "packet_v6_filter")
                    if self.symbols.get(n) == pc)
        self.events.append((name, self.x(0), self.x(1), self.x(2) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def subsystems(self, uc, pc, size, ctx):
        self.events.append(("pm_subsystems_resume_suspend", self.x(0) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("__rcu_read_lock", "__rcu_read_unlock"):
            self.events.append(name)
        elif name == "_printk":
            fmt = self.string(a)
            arg = self.string(b) if b"%s" in fmt else b & 0xffffffff if b"%d" in fmt else None
            self.events.append((name, fmt, arg))
        elif name == "param_set_int":
            assert (a, b) == (MEM + 0x6000, MEM + 0x6100)
            self.events.append(name)
            if self.param_result == 0:
                self.u32(self.symbols[self.target], self.new_value)
            result = self.param_result
        elif name == "record_sleep_awake_time_vendor":
            self.events.append((name, a & 0xffffffff))
        elif name in ("packet_v4_filter", "packet_v6_filter"):
            self.events.append((name, a, b, c & 0xffffffff))
        elif name == "pm_subsystems_resume_suspend":
            self.events.append((name, a & 0xffffffff))
        elif name == "strcmp":
            result = int(self.string(a) != self.string(b))
        elif name == "ktime_get_real_seconds":
            result = self.now
        elif name == "snprintf":
            assert b == 8 and self.string(c) == b"%d"
            number = d & 0xffffffff
            if number >= 0x80000000:
                number -= 0x100000000
            data = str(number).encode()
            self.put(a, data[:b - 1] + b"\0")
            self.events.append((name, b, number))
            result = len(data)
        elif name == "sock_i_uid":
            self.events.append((name, a))
            result = 10042
        elif name == "skb_copy_bits":
            self.events.append((name, a, b & 0xffffffff, c, d & 0xffffffff))
            result = self.copy_result
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def counter(self, name, value):
        symbol = "glink_count" if name == "can_glink_output" else "qrtr_count"
        self.u32(self.symbols[symbol], value)
        ret = self.invoke(name) & 0xffffffff
        return ret, self.read(self.symbols[symbol], 4)

    def uid(self, state_present, sock_present, state):
        state_ptr, sock = MEM + 0x1000, MEM + 0x2000
        self.put(state_ptr, bytes(0x80))
        self.put(sock, bytes(0x80))
        self.u64(state_ptr + 0x18, sock if sock_present else 0)
        self.byte(sock + 0x12, state)
        self.events = []
        value = self.invoke("get_uid_from_state", state_ptr if state_present else 0) & 0xffffffff
        return value, self.events

    def header(self, length, fragments, offset, wanted, copy_result):
        skb, data, buf = MEM + 0x1000, MEM + 0x3000, MEM + 0x4000
        self.put(skb, bytes(0x200))
        self.u32(skb + 0x70, length)
        self.u32(skb + 0x74, fragments)
        self.u64(skb + 0xe0, data)
        self.copy_result, self.events = copy_result, []
        value = self.invoke("skb_header_pointer", skb, offset, wanted, buf)
        return value, self.events

    def setter(self, name, target, value, result):
        variables = ("sleep_zswaod_state", "forcetrigger_which", "time_nexttrigger",
                     "trigger_wakepercent", "time_screen_off", "time_screen_off_adsp",
                     "time_screen_off_cdsp", "time_subsyswake", "time_subsyswake_adsp",
                     "time_subsyswake_cdsp")
        for i, variable in enumerate(variables):
            self.u32(self.symbols[variable], 20 + i)
        self.target, self.new_value, self.param_result = target, value, result
        self.events = []
        ret = self.invoke("param_set_" + name, MEM + 0x6000, MEM + 0x6100) & 0xffffffff
        snapshot = tuple(self.read(self.symbols[v], 4) for v in variables)
        return ret, self.events, snapshot

    def lifecycle(self, name, enabled, imem):
        address = MEM + 0x8000
        self.u32(address, 0xdeadbeef)
        self.u64(self.symbols["zte_imem_ptr"], address if imem else 0)
        self.u32(self.symbols["mEnableRrecordFlag_ZTE"], enabled)
        self.u32(self.symbols["glink_count"], 7)
        self.u32(self.symbols["qrtr_count"], 8)
        self.events = []
        ret = self.invoke("zte_pm_debug_" + name) & 0xffffffff
        return (ret if name != "remove" else None, self.events,
                self.read(address, 4), self.read(self.symbols["glink_count"], 4),
                self.read(self.symbols["qrtr_count"], 4))

    def show(self, name, present, value):
        self.u64(self.symbols["zte_imem_ptr"], MEM + 0x8000 if present else 0)
        for i in range(1, 5):
            self.u32(MEM + 0x8000 + i * 4, value + (i - 1) * 123)
        self.put(MEM + 0x6000, b"!" * 16)
        self.events = []
        ret = self.invoke("pm_modem_" + name + "_show", MEM + 0x6000, 0) & 0xffffffff
        return ret, self.events, bytes(self.uc.mem_read(MEM + 0x6000, 16))

    def wrapper(self, name):
        self.events = []
        ret = self.invoke(name, 0, MEM + 0x1000, MEM + 0x2000) & 0xffffffff
        return ret, self.events

    def trace(self, action, value, start, imem):
        address = MEM + 0x8000
        self.put(MEM + 0x6000, action.encode() + b"\0")
        self.u32(address, 0xdeadbeef)
        self.u64(self.symbols["zte_imem_ptr"], address if imem else 0)
        self.u32(self.symbols["glink_count"], 7)
        self.u32(self.symbols["qrtr_count"], 8)
        self.events = []
        self.invoke("clk_debug_suspend_trace_probe", 0, MEM + 0x6000, value, start)
        return (self.events, self.read(address, 4), self.read(self.symbols["glink_count"], 4),
                self.read(self.symbols["qrtr_count"], 4))

    def rate(self, debug, uid, port, direction, now, old_uid, old_time, old_port, old_dir, count):
        fields = {"tcp_output_debug": debug, "glastUid": old_uid, "glastPort": old_port,
                  "glastDataDirect": old_dir, "gpacketCount": count}
        for name, value in fields.items():
            self.u32(self.symbols[name], value)
        self.u64(self.symbols["glastTime"], old_time)
        self.now = now
        self.events = []
        result = self.invoke("can_print_packet", uid, port, direction) & 0xffffffff
        return (result, tuple(self.read(self.symbols[n], 4) for n in fields),
                self.read(self.symbols["glastTime"], 8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = PmDebug(args.stock), PmDebug(args.candidate)
    counts = {"counter": 0, "uid": 0, "header": 0, "setter": 0, "lifecycle": 0,
              "show": 0, "wrapper": 0, "trace": 0, "rate": 0}
    for name, value in product(("can_glink_output", "can_qrtr_output"),
                               (-2147483648, -1, 0, 1, 2, 2147483647)):
        a, b = stock.counter(name, value), candidate.counter(name, value)
        assert a == b, (name, value, a, b)
        counts["counter"] += 1
    for case in product((False, True), (False, True), range(256)):
        a, b = stock.uid(*case), candidate.uid(*case)
        assert a == b, (case, a, b)
        counts["uid"] += 1
    for case in product((0, 16, 100), (0, 8, 16), (0, 4, 16, 101),
                        (0, 1, 8, 100), (-1, 0)):
        if case[1] > case[0]:
            continue
        a, b = stock.header(*case), candidate.header(*case)
        assert a == b, (case, a, b)
        counts["header"] += 1
    setters = (("aod_state", "sleep_zswaod_state"),
               ("forcetrigger_which", "forcetrigger_which"),
               ("time_nexttrigger", "time_nexttrigger"),
               ("trigger_wakepercent", "trigger_wakepercent"),
               ("time_screen_off", "time_screen_off"),
               ("time_subsyswake", "time_subsyswake"))
    for (name, target), value, result in product(setters, (-1, 0, 42), (0, -22)):
        case = (name, target, value, result)
        a, b = stock.setter(*case), candidate.setter(*case)
        assert a == b, (case, a, b)
        counts["setter"] += 1
    for case in product(("probe", "remove", "suspend", "resume"), (0, 1), (False, True)):
        a, b = stock.lifecycle(*case), candidate.lifecycle(*case)
        assert a == b, (case, a, b)
        counts["lifecycle"] += 1
    for case in product(("sleep_time", "awake_time", "sleep_or_awake", "phys_link_time"),
                        (False, True), (0, 1, 999, 1000, 1234567, 0xffffffff)):
        a, b = stock.show(*case), candidate.show(*case)
        assert a == b, (case, a, b)
        counts["show"] += 1
    for name in ("packet_v4_in_filter", "packet_v4_out_filter",
                 "packet_v6_in_filter", "packet_v6_out_filter"):
        a, b = stock.wrapper(name), candidate.wrapper(name)
        assert a == b, (name, a, b)
        counts["wrapper"] += 1
    for case in product(("machine_suspend", "dpm_resume", "other"), (-1, 0, 1),
                        (0, 1, 2, 3), (False, True)):
        a, b = stock.trace(*case), candidate.trace(*case)
        assert a == b, (case, a, b)
        counts["trace"] += 1
    for case in product((0, 3), (0, 1000, 10042), (0, 443), (0, 1), (8, 10, 11, 12),
                        (0, 10042), (10,), (0, 443), (0, 1), (0, 2, 3, 4)):
        a, b = stock.rate(*case), candidate.rate(*case)
        assert a == b, (case, a, b)
        counts["rate"] += 1
    print(json.dumps({"status": "SCOPED_SIMULATION_MATCH", "cases": counts,
                      "hardware_tested": False, "loadable_driver": False}, indent=2))


if __name__ == "__main__":
    main()
