#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare scoped PM debug helpers with the stock ARM64 code."""
import argparse
from datetime import datetime, timezone
from ipaddress import ip_address
from itertools import product
import json
import re
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, STUB
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm


class PmDebug(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.mock_subsystems = True
        self.mock_wakepercent = True
        self.mock_record = True
        self.capture_record = False
        self.mock_packet = True
        self.mock_uid = False
        self.capture_packet = False
        address = self.symbols["get_uid_from_state"]
        self.uc.hook_add(UC_HOOK_CODE, self.uid_call, begin=address, end=address)
        self.mock_init_subsystems = True
        address = self.symbols["pm_subsystems_init"]
        self.uc.hook_add(UC_HOOK_CODE, self.init_subsystems_call, begin=address, end=address)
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
        if "zsw_pm_resume_calculate_wakepercent" in self.symbols:
            address = self.symbols["zsw_pm_resume_calculate_wakepercent"]
            self.uc.hook_add(UC_HOOK_CODE, self.wakepercent, begin=address, end=address)
        if "arch_timer_read_counter" in self.externals:
            address = STUB + 0x7000
            self.u32(address - 4, 0xc006287d)
            self.put(address, bytes.fromhex("c0035fd6"))
            self.names[address] = "timer_counter"
            self.u64(self.externals["arch_timer_read_counter"], address)

    def record(self, uc, pc, size, ctx):
        if not self.mock_record:
            return
        self.events.append(("record_sleep_awake_time_vendor", self.x(0) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def packet(self, uc, pc, size, ctx):
        if not self.mock_packet:
            return
        name = next(n for n in ("packet_v4_filter", "packet_v6_filter")
                    if self.symbols.get(n) == pc)
        self.events.append((name, self.x(0), self.x(1), self.x(2) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def uid_call(self, uc, pc, size, ctx):
        if not self.mock_uid:
            return
        self.events.append(("get_uid_from_state", self.x(0)))
        uc.reg_write(arm.UC_ARM64_REG_X0, 10042)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def subsystems(self, uc, pc, size, ctx):
        if not self.mock_subsystems:
            return
        self.events.append(("pm_subsystems_resume_suspend", self.x(0) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def wakepercent(self, uc, pc, size, ctx):
        if not self.mock_wakepercent:
            return
        self.events.append("zsw_pm_resume_calculate_wakepercent")
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def init_subsystems_call(self, uc, pc, size, ctx):
        if self.mock_init_subsystems:
            self.events.append("pm_subsystems_init")
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def driver_description(self, address):
        assert address == self.symbols["zte_pm_debug_driver"]
        probe, remove = self.read(address, 8), self.read(address + 8, 8)
        assert (probe, remove) == (self.symbols["zte_pm_debug_probe"], self.symbols["zte_pm_debug_remove"])
        name = self.string(self.read(address + 0x28, 8))
        assert self.read(address + 0x38, 8)
        table = self.read(address + 0x50, 8)
        expected_table = bytearray(0x190)
        expected_table[64:64 + len(b"zte_pm_debug_vendor")] = b"zte_pm_debug_vendor"
        assert bytes(self.uc.mem_read(table, 0x190)) == expected_table
        ops = self.read(address + 0xa0, 8)
        assert (self.read(ops + 0x10, 8), self.read(ops + 0x18, 8)) == (
            self.symbols["zte_pm_debug_suspend"], self.symbols["zte_pm_debug_resume"])
        return name

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("__rcu_read_lock", "__rcu_read_unlock"):
            self.events.append(name)
        elif name == "_printk":
            fmt = self.string(a)
            if self.capture_packet:
                specs = [s for s in re.findall(rb"%%|%pI[46]|%hu|%[0-9]*(?:d|u|s)", fmt) if s != b"%%"]
                args = []
                for i, spec in enumerate(specs, 1):
                    v = (self.x(i) if i < 8 else
                         self.read(uc.reg_read(arm.UC_ARM64_REG_SP) + (i - 8) * 8, 8))
                    if spec in (b"%pI4", b"%pI6"):
                        v = bytes(self.uc.mem_read(v, 4 if spec == b"%pI4" else 16))
                    elif spec.endswith(b"s"):
                        v = self.string(v)
                    else:
                        v &= 0xffffffff
                    args.append(v)
                arg = tuple(args)
            elif self.capture_record:
                specs = [s for s in re.findall(rb"%%|%[0-9]*(?:llu|lu|ld|d|u|s)", fmt) if s != b"%%"]
                arg = tuple(self.string(self.x(i)) if spec.endswith(b"s") else
                            self.x(i) if spec.endswith((b"lu", b"ld", b"llu")) else
                            self.x(i) & 0xffffffff for i, spec in enumerate(specs, 1))
            elif b"calculate_wakepercent" in fmt:
                specs = re.findall(rb"%(llu|d|u|s)", fmt)
                arg = tuple(self.string(self.x(i)) if spec == b"s" else
                            self.x(i) if spec == b"llu" else self.x(i) & 0xffffffff
                            for i, spec in enumerate(specs, 1))
            else:
                arg = self.string(b) if b"%s" in fmt else b & 0xffffffff if b"%d" in fmt else None
            self.events.append((name, fmt, arg))
        elif name == "param_set_int":
            assert (a, b) == (MEM + 0x6000, MEM + 0x6100)
            self.events.append(name)
            if self.param_result == 0:
                self.u32(self.symbols[self.target], self.new_value)
            result = self.param_result
        elif name in ("nf_register_net_hooks", "nf_unregister_net_hooks"):
            assert a == self.externals["init_net"] and c == 2
            hooks = []
            for i in range(c):
                op = b + i * 0x28
                pointer = self.read(op, 8)
                hook = next(n for n in ("packet_v4_in_filter", "packet_v6_in_filter",
                                        "packet_v4_out_filter", "packet_v6_out_filter")
                            if self.symbols[n] == pointer)
                hooks.append((hook, self.read(op + 24, 1), self.read(op + 28, 4),
                              self.read(op + 32, 4)))
            self.events.append((name, tuple(hooks)))
            result = self.nf_result if name == "nf_register_net_hooks" else 0
        elif name == "of_find_compatible_node":
            assert a == b == 0
            self.events.append((name, self.string(c)))
            result = MEM + 0x9000 if self.node else 0
        elif name == "of_iomap":
            assert a == MEM + 0x9000 and b == 0
            self.events.append(name)
            result = MEM + 0x8000 if self.mapped else 0
        elif name == "tracepoint_probe_register":
            assert a == self.externals["__tracepoint_suspend_resume"]
            assert b == self.symbols["clk_debug_suspend_trace_probe"] and c == 0
            self.events.append(name)
            result = -12
        elif name in ("__platform_driver_register", "platform_driver_unregister"):
            self.events.append((name, self.driver_description(a)))
            if name == "__platform_driver_register":
                assert b
                result = self.platform_result
        elif name == "record_sleep_awake_time_vendor":
            self.events.append((name, a & 0xffffffff))
        elif name in ("packet_v4_filter", "packet_v6_filter"):
            self.events.append((name, a, b, c & 0xffffffff))
        elif name == "pm_subsystems_resume_suspend":
            self.events.append((name, a & 0xffffffff))
        elif name == "zsw_pm_resume_calculate_wakepercent":
            self.events.append(name)
        elif name == "strcmp":
            result = int(self.string(a) != self.string(b))
        elif name == "ktime_get_real_seconds":
            result = self.now
        elif name == "ktime_get_coarse_real_ts64":
            self.u64(a, self.coarse_sec)
            self.u64(a + 8, self.coarse_ns)
        elif name == "rtc_time64_to_tm":
            self.events.append((name, a))
            t = datetime.fromtimestamp(a, timezone.utc)
            values = (t.second, t.minute, t.hour, t.day, t.month - 1, t.year - 1900,
                      (t.weekday() + 1) % 7, t.timetuple().tm_yday - 1, 0)
            for i, v in enumerate(values):
                self.u32(b + i * 4, v)
        elif name == "timer_counter":
            self.events.append(name)
            result = self.counter_now
        elif name == "qcom_smem_get":
            self.events.append((name, a, b, c))
            index = b - 100
            assert 0 <= index < 20 and a == 200 + index and c == 0
            result = MASK - 4 if index == self.fail_index else MEM + 0x2000 + index * 0x40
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
            if self.capture_packet:
                self.copy_calls += 1
                self.events.append((name, b & 0xffffffff, d & 0xffffffff))
                result = -1 if self.copy_calls == self.fail_copy else 0
                if not result:
                    self.put(c, bytes(self.uc.mem_read(MEM + 0x2000 + b, d)))
            else:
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

    def stats(self, operation, pattern, failure, active, tick):
        table = self.symbols["subsystems_zte"]
        self.put(table, bytes(20 * 0x30))
        self.put(MEM + 0x7000, b"apss\0other\0")
        for i in range(20):
            sub, stat = table + i * 0x30, MEM + 0x2000 + i * 0x40
            self.u64(sub, MEM + 0x7000 + (0 if i == 0 else 5))
            self.u32(sub + 8, 100 + i)
            self.u32(sub + 12, 200 + i)
            self.u32(sub + 16, int(i in active))
            self.u64(sub + 24, 100 + i)
            self.u64(sub + 32, 200 + i)
            self.put(stat, bytes(0x40))
            self.u64(stat + 8, 1000 + i)
            self.u64(stat + 16, (999 if pattern else 1001) + i)
            self.u64(stat + 24, 500 + i)
        self.u32(self.symbols["zsw_getsmem_error"], 0)
        self.u64(self.symbols["Ap_sleepcounter_time_thistime"], 333)
        self.fail_index, self.counter_now = failure, tick
        self.events = []
        self.mock_subsystems = False
        if operation == "suspend":
            self.invoke("zsw_pm_record_suspend_stats")
        elif operation == "resume":
            self.invoke("zsw_pm_record_resume_stats")
        else:
            self.invoke("pm_subsystems_resume_suspend", int(operation == "dispatch_resume"))
        self.mock_subsystems = True
        snapshots = tuple((self.read(table + i * 0x30 + 24, 8),
                           self.read(table + i * 0x30 + 32, 8)) for i in range(20))
        return (self.events, snapshots, self.read(self.symbols["zsw_getsmem_error"], 1),
                self.read(self.symbols["Ap_sleepcounter_time_thistime"], 8))

    def init_subsystems(self, seeded):
        table = self.symbols["subsystems_zte"]
        self.put(table, bytes(20 * 0x30))
        self.put(MEM + 0x7000, b"sentinel\0")
        if seeded:
            for i in range(20):
                sub = table + i * 0x30
                self.u64(sub, MEM + 0x7000)
                self.put(sub + 8, bytes([i + 1]) * 0x28)
        self.events = []
        self.mock_init_subsystems = False
        self.invoke("pm_subsystems_init")
        self.mock_init_subsystems = True
        rows = []
        for i in range(20):
            sub = table + i * 0x30
            pointer = self.read(sub, 8)
            rows.append((self.string(pointer) if pointer else None, self.read(sub + 8, 0x28)))
        return self.events, rows

    def screen_setter(self, previous, cached, value, result, counter, now):
        ints = ("sleep_zswscnoff_state", "zswsceenoff_state", "sleep_zswresumeparam_mask")
        times = ("zswscreenoffcounter_startpoint", "zswscreenoffcounter_time",
                 "screenofftime_startpoint", "screenofftime_endpoint", "screenofftime_delta")
        for name, v in zip(ints, (previous, cached, 7)):
            self.u32(self.symbols[name], v)
        for name, v in zip(times, (1000, 15, 100, 55, 12)):
            self.u64(self.symbols[name], v)
        self.target = ints[0]
        self.new_value, self.param_result = value, result
        self.counter_now, self.now, self.events = counter, now, []
        ret = self.invoke("param_set_sleep_zswscnoff_state", MEM + 0x6000, MEM + 0x6100)
        return (ret & 0xffffffff, self.events, tuple(self.read(self.symbols[n], 4) for n in ints),
                tuple(self.read(self.symbols[n], 8) for n in times))

    def wake(self, error, timing, force, aod, profile):
        ints = ("sleep_zswresumeparam_mask", "sleep_zswsubsys_flag", "sleep_zswaod_state",
                "forcetrigger_which", "trigger_wakepercent", "time_screen_off",
                "time_screen_off_adsp", "time_screen_off_cdsp", "time_subsyswake",
                "time_subsyswake_adsp", "time_subsyswake_cdsp", "time_nexttrigger")
        times = ("screenofftime_startpoint", "screenofftime_endpoint", "screenofftime_delta",
                 "Ap_sleepcounter_time_thistime", "zswtrigercrashtime_start")
        for name, value in zip(ints, (7, 15, aod, force, (80, 101, -1, 0)[profile],
                                    (1, 0, 2, -1)[profile], 1, 1,
                                    (1, 0, 2, -1)[profile], 1, 1, (1, 0, 2, -1)[profile])):
            self.u32(self.symbols[name], value)
        for name, value in zip(times, ((100, 0, 10, 0, 100)[timing],
                                     (0, 0, 0, 0, 5)[timing], (0, 5, 5000, 9, 20)[timing],
                                     (1000, 0, 100, 1000)[profile], (0, 10, 100, 900)[profile])):
            self.u64(self.symbols[name], value)
        self.put(self.symbols["zsw_getsmem_error"], bytes([error]))
        table = self.symbols["subsystems_zte"]
        self.put(table, bytes(20 * 0x30))
        names = (b"modem", b"adsp", b"slpi", b"cdsp", b"apss")
        for i, name in enumerate(names):
            address = MEM + 0x7000 + i * 16
            self.put(address, name + b"\0")
            sub = table + i * 0x30
            self.u64(sub, address)
            self.u32(sub + 16, 1)
            self.u64(sub + 24, 100)
            self.u64(sub + 32, (101, 110, 105, 120, 300)[(i + profile) % 5])
            self.u64(sub + 40, (0, 10, 100, 800, 1000)[(i + timing) % 5])
        self.now, self.events, self.mock_wakepercent = 800, [], False
        self.invoke("zsw_pm_resume_calculate_wakepercent")
        self.mock_wakepercent = True
        return (self.events, tuple(self.read(self.symbols[n], 4) for n in ints),
                tuple(self.read(self.symbols[n], 8) for n in times),
                tuple(self.read(table + i * 0x30 + 40, 8) for i in range(20)))

    def notify(self, old, value, registered, result, nf_result):
        self.u32(self.symbols["tcp_output_debug"], old)
        self.put(self.symbols["gIsNfNetHookRegistered"], bytes([registered]))
        self.target, self.new_value, self.param_result = "tcp_output_debug", value, result
        self.nf_result, self.events = nf_result, []
        ret = self.invoke("notify_tcp_param_change", MEM + 0x6000, MEM + 0x6100)
        return (ret & 0xffffffff, self.events, self.read(self.symbols["tcp_output_debug"], 4),
                self.read(self.symbols["gIsNfNetHookRegistered"], 1))

    def init_driver(self, already, node, mapped, tcp, hooks, platform_result):
        registered = self.symbols["zte_pm_debug_vendor_init.registered"]
        self.put(registered, bytes([already]))
        self.u64(self.symbols["zte_imem_ptr"], 0)
        self.u32(self.symbols["tcp_output_debug"], tcp)
        self.put(self.symbols["gIsNfNetHookRegistered"], bytes([hooks]))
        self.node, self.mapped, self.nf_result = node, mapped, -12
        self.platform_result, self.events = platform_result, []
        ret = self.invoke("init_module")
        self.invoke("cleanup_module")
        return (ret & 0xffffffff, self.events, self.read(registered, 1),
                bool(self.read(self.symbols["zte_imem_ptr"], 8)),
                self.read(self.symbols["gIsNfNetHookRegistered"], 1))

    def record_stats(self, resume, success, imem, profile, clock, count):
        fields = ("amss_sleep_time_ms", "amss_awake_time_ms", "amss_current_sleep_or_awake_previous",
                  "amss_physlink_current_total_time_s", "amss_physlink_last_total_time_s",
                  "record_firsttime", "record_firsttime_modem", "sleep_success_flag",
                  "time_app_total_awake_s", "time_app_total_sleep_s", "time_lcdon_total_s",
                  "time_modem_firsttime_awake_s", "time_modem_firsttime_sleep_s")
        sizes = (4, 4, 4, 4, 4, 1, 1, 1, 4, 4, 4, 4, 4)
        values = ((1000, 2000, 0, 5, 5, 0, 0, success, 10, 20, 30, 40, 50),
                  (3000, 4000, 4, 8, 8, 1, 1, success, 100, 200, 300, 4, 5),
                  (0xffffffff, 0, 1, 0xffffffff, 1, 1, 2, success, 0xffffffff, 0, 0, 0, 0))[profile]
        for field, size, v in zip(fields, sizes, values):
            self.put(self.symbols["record_sleep_awake_time_vendor." + field],
                     int(v).to_bytes(size, "little"))
        address = MEM + 0x8000
        self.u64(self.symbols["zte_imem_ptr"], address if imem else 0)
        for i, value in enumerate(((0, 1200, 3000, 0, 9), (0, 9000, 4000, 4, 20),
                                   (0, 0, 0, 1, 0))[profile]):
            self.u32(address + i * 4, value)
        self.u32(self.externals["sys_tz"], (0, 180, -60)[profile])
        prev = self.symbols["time_updated_when_sleep_awake"]
        self.u64(prev, (100, 105, 500)[clock])
        self.u64(prev + 8, (123000000, 900000000, 0)[clock])
        self.coarse_sec, self.coarse_ns = 110, 456000000
        self.u32(self.symbols["kernel_sleep_count"], count)
        self.events, self.mock_record, self.capture_record = [], False, True
        self.invoke("record_sleep_awake_time_vendor", resume)
        self.mock_record, self.capture_record = True, False
        return (self.events, tuple(self.read(self.symbols["record_sleep_awake_time_vendor." + f], s)
                                  for f, s in zip(fields, sizes)),
                self.read(prev, 8), self.read(prev + 8, 8), self.read(self.symbols["kernel_sleep_count"], 4))

    def filter_packet(self, version, proto, direction, length_index, linear, profile, debug, fail):
        skb, data, state = MEM + 0x1000, MEM + 0x2000, MEM + 0x3000
        length = ((19, 20, 27, 40, 80) if version == 4 else (39, 40, 47, 60, 80))[length_index]
        packet = bytearray(128)
        if version == 4:
            packet[0] = (0x45, 0x46, 0x4f, 0x44, 0x65, 0x45)[profile]
            packet[2:4] = (60).to_bytes(2, "big")
            packet[9] = proto
            local = ip_address("10.0.0.2").packed
            remote = ip_address(("8.8.8.8", "127.1.2.3", "0.0.0.0", "1.2.3.4", "192.0.2.1", "127.0.0.1")[profile]).packed
            packet[12:16], packet[16:20] = (remote, local) if direction else (local, remote)
            offset = (packet[0] & 15) * 4
        else:
            packet[0] = (0x60, 0x60, 0x60, 0x40, 0x60, 0x60)[profile]
            packet[4:6] = (40).to_bytes(2, "big")
            packet[6] = proto
            local = ip_address("2001:db8::2").packed
            remote = ip_address(("2001:db8::1", "::", "::1", "2001:db8::4",
                                 "::ffff:127.0.0.1", "::ffff:1.2.3.127")[profile]).packed
            packet[8:24], packet[24:40] = (remote, local) if direction else (local, remote)
            offset = 40
        packet[offset:offset + 4] = bytes.fromhex("01bb20fb")
        self.put(data, bytes(packet))
        self.put(skb, bytes(0x100))
        self.u32(skb + 0x70, length)
        self.u32(skb + 0x74, length - min(length, linear))
        self.put(skb + 0xb4, bytes.fromhex("0800" if version == 4 else "86dd"))
        self.u64(skb + 0xe0, data)
        for name, value in (("tcp_output_debug", debug), ("glastUid", 0), ("glastPort", 0),
                            ("glastDataDirect", 0), ("gpacketCount", 0)):
            self.u32(self.symbols[name], value)
        self.u64(self.symbols["glastTime"], 10)
        self.now, self.fail_copy, self.copy_calls = 10, fail, 0
        self.events, self.mock_packet, self.mock_uid, self.capture_packet = [], False, True, True
        self.invoke("packet_v%d_filter" % version, skb, state, direction)
        self.mock_packet, self.mock_uid, self.capture_packet = True, False, False
        return (self.events, tuple(self.read(self.symbols[n], 4) for n in
                                  ("glastUid", "glastPort", "glastDataDirect", "gpacketCount")),
                self.read(self.symbols["glastTime"], 8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = PmDebug(args.stock), PmDebug(args.candidate)
    counts = {"counter": 0, "uid": 0, "header": 0, "setter": 0, "lifecycle": 0,
              "show": 0, "wrapper": 0, "trace": 0, "rate": 0, "stats": 0, "init": 0,
              "screen_setter": 0, "wake": 0, "notify": 0, "driver_init": 0, "record": 0,
              "packet": 0}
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
    for case in product(("suspend", "resume", "dispatch_suspend", "dispatch_resume"),
                        (False, True), (-1, 0, 2, 19), ((), (0,), (0, 2, 19)),
                        (900, 2000)):
        a, b = stock.stats(*case), candidate.stats(*case)
        assert a == b, (case, a, b)
        counts["stats"] += 1
    for seeded in (False, True):
        a, b = stock.init_subsystems(seeded), candidate.init_subsystems(seeded)
        assert a == b, (seeded, a, b)
        counts["init"] += 1
    for case in product((-1, 0, 1), (0, 1, 2), (-1, 0, 1, 2, 3), (0, -22),
                        (900, 1100), (90, 110)):
        a, b = stock.screen_setter(*case), candidate.screen_setter(*case)
        assert a == b, (case, a, b)
        counts["screen_setter"] += 1
    for case in product((0, 1, 2), range(5), (-1, 0, 1, 2, 3, 4, 7, 8, 9),
                        (0, 1), range(4)):
        a, b = stock.wake(*case), candidate.wake(*case)
        assert a == b, (case, a, b)
        counts["wake"] += 1
    for case in product((0, 3), (0, 1, -1), (0, 1, 2, 3), (0, -22), (0, -12)):
        a, b = stock.notify(*case), candidate.notify(*case)
        assert a == b, (case, a, b)
        counts["notify"] += 1
    for case in product((0, 1, 2, 3), (False, True), (False, True), (0, 1),
                        (0, 1, 2), (0, -22)):
        a, b = stock.init_driver(*case), candidate.init_driver(*case)
        assert a == b, (case, a, b)
        counts["driver_init"] += 1
    for case in product((0, 1), (0, 1, 2), (False, True), range(3), range(3),
                        (0, 4, 10000, 10001)):
        a, b = stock.record_stats(*case), candidate.record_stats(*case)
        assert a == b, (case, a, b)
        counts["record"] += 1
    for version in (4, 6):
        for case in product((1 if version == 4 else 58, 17, 6, 99), (0, 1), range(5),
                            (0, 20, 100), range(6), (0, 1, 2, 3), (0, 1)):
            a, b = stock.filter_packet(version, *case), candidate.filter_packet(version, *case)
            assert a == b, (version, case, a, b)
            counts["packet"] += 1
    print(json.dumps({"status": "SCOPED_SIMULATION_MATCH", "cases": counts,
                      "hardware_tested": False, "loadability_verified": False,
                      "candidate_is_linked_module": args.candidate.suffix == ".ko"}, indent=2))


if __name__ == "__main__":
    main()
