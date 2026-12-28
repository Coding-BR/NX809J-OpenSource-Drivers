#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW86320 paths with mocked kernel services. No device access."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

from test_soc_fan_emulation import Module, MEM, MASK, arm, UC_HOOK_CODE

CTX, CLIENT, ADAPTER = MEM + 0x2000, MEM + 0x4000, MEM + 0x5000
DATA, ALLOCATION = MEM + 0x6000, MEM + 0x7000
FIRMWARE, FIRMWARE_DATA, CONTAINER = MEM + 0xc000, MEM + 0xd000, MEM + 0xf000


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


class AWModule(Module):
    def __init__(self, path):
        super().__init__(path)
        self.put(MEM + 0x92fc, bytes.fromhex("16ebc27cc0035fd6"))
        self.uc.hook_add(UC_HOOK_CODE, self.functionality_stub, begin=MEM + 0x9300, end=MEM + 0x9300)
        if "_inline_copy_from_user" in self.symbols:
            address = self.symbols["_inline_copy_from_user"]
            self.uc.hook_add(UC_HOOK_CODE, self.copy_user_stub, begin=address, end=address)

    def functionality_stub(self, uc, pc, size, ctx):
        assert self.x(0) == ADAPTER
        self.events.append(("functionality",))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.probe_options["functionality"])

    def copy_user_stub(self, uc, pc, size, ctx):
        result = self.copy_user(self.x(0), self.x(1), self.x(2))
        uc.reg_write(arm.UC_ARM64_REG_X0, result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def copy_user(self, dest, source, count):
        if self.copy_failure:
            return count
        assert count <= 14 and (count == 0 or source == DATA), (hex(dest), hex(source), count)
        self.put(dest, bytes(self.uc.mem_read(source, count)) if count else b"")
        return 0

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name == "_dev_err":
            pass
        elif name == "devm_kmalloc":
            assert a == CLIENT + 0x20 and b == 0x378
            self.events.append(("devm_alloc", b))
            result = 0 if self.probe_options["allocation_failure"] else CTX
        elif name == "of_get_named_gpio":
            assert a == MEM + 0x9600 and c == 0
            prop = self.string(b).decode()
            self.events.append(("gpio_lookup", prop))
            result = self.probe_options["power_gpio" if prop == "power-en" else "irq_gpio"]
        elif name == "gpio_request":
            assert self.string(b) == b"awp86320_power_en"
            self.events.append(("gpio_request", signed32(a)))
            result = self.probe_options["gpio_request"]
        elif name == "gpio_free":
            self.events.append(("gpio_free", signed32(a)))
        elif name == "of_find_property":
            assert a == MEM + 0x9600 and c == 0
            prop = self.string(b).decode()
            self.events.append(("property", prop))
            result = int(self.probe_options["fifo" if "fifo" in prop else "reg"])
        elif name == "of_property_read_variable_u32_array":
            assert a == MEM + 0x9600 and d == 1 and self.x(4) == 0
            prop = self.string(b).decode()
            self.events.append(("property_u32", prop))
            if self.probe_options["missing_u32"]:
                result = -22
            else:
                self.u32(c, 1)
                result = 1
        elif name == "devm_request_threaded_irq":
            assert a == CLIENT + 0x20 and b == 42 and c == 0
            assert d == self.symbols["irq_handle"] and self.x(4) == 0x2002
            assert self.string(self.x(5)) == b"aw86320" and self.x(6) == CTX
            self.events.append(("irq_request", b))
            result = self.probe_options["irq_request"]
        elif name == "__mutex_init":
            assert a == CTX + 0x1f0
            self.events.append(("mutex_init",))
        elif name == "i2c_register_driver":
            assert b == self.symbols["aw_i2c_driver"]
            for offset, callback in ((8, "aw_i2c_probe"), (0x10, "aw_remove"),
                                     (0x18, "aw_shutdown"), (0xa8, "aw_pm_ops"),
                                     (0xe0, "__mod_i2c__aw_i2c_id_device_table")):
                assert self.read(b + offset, 8) == self.symbols[callback], (offset, callback)
            pm = self.symbols["aw_pm_ops"]
            for offset, callback in ((0x10, "aw_i2c_suspend"), (0x18, "aw_i2c_resume"),
                                     (0x20, "aw_i2c_suspend"), (0x28, "aw_i2c_resume"),
                                     (0x30, "aw_i2c_suspend"), (0x38, "aw_i2c_resume")):
                assert self.read(pm + offset, 8) == self.symbols[callback]
            assert self.string(self.read(b + 0x30, 8)) == b"aw86320"
            assert self.string(self.symbols["__mod_i2c__aw_i2c_id_device_table"]) == b"aw86320"
            self.events.append(("register",))
            result = self.probe_options["register"]
        elif name == "i2c_del_driver":
            assert a == self.symbols["aw_i2c_driver"]
            self.events.append(("unregister",))
        elif name == "__check_object_size":
            pass
        elif name == "__arch_copy_from_user":
            result = self.copy_user(a, b, c)
        elif name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "strcmp":
            left, right = self.string(a), self.string(b)
            result = (left > right) - (left < right)
        elif name == "snprintf":
            fmt = self.string(c)
            if fmt == b"%u\n":
                value = f"{self.x(3) & 0xffffffff}\n".encode()
            elif fmt == b"reg:0x%02x=0x%04x\n":
                value = f"reg:0x{self.x(3) & 0xffffffff:02x}=0x{self.x(4) & 0xffffffff:04x}\n".encode()
            else:
                raise AssertionError(fmt)
            if b:
                self.put(a, value[:b - 1] + b"\0")
            result = len(value)
        elif name == "sscanf":
            assert self.string(b) == b"%x %x"
            parts = self.string(a).split()
            for i, part in enumerate(parts[:2]):
                try:
                    number = int(part, 16)
                except ValueError:
                    break
                self.u32(c if i == 0 else d, number)
                result += 1
        elif name == "simple_read_from_buffer":
            position = self.read(c, 8)
            if position < self.x(4):
                length = min(b, self.x(4) - position)
                self.put(a, bytes(uc.mem_read(d + position, length)) if length else b"")
                self.u64(c, position + length)
                result = length
        elif name == "kstrtouint":
            assert b == 0
            raw = self.string(a)
            if raw.endswith(b"\n"):
                raw = raw[:-1]
            try:
                string = raw.decode("ascii")
                if not re.fullmatch(r"\+?(?:0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)", string):
                    raise ValueError
                unsigned = string.lstrip("+")
                base = 16 if unsigned.lower().startswith("0x") else 8 if unsigned.startswith("0") else 10
                value = int(unsigned, base)
                if value > 0xffffffff:
                    raise ValueError
                self.u32(c, value)
            except (ValueError, UnicodeError):
                result = -22
        elif name == "__const_udelay":
            self.events.append(("udelay", a))
        elif name == "usleep_range_state":
            self.events.append(("usleep", a, b, c))
        elif name == "cancel_delayed_work_sync":
            assert a in (CTX + 0x260, CTX + 0x2c8)
            self.events.append(("cancel", a - CTX))
        elif name == "proc_mkdir":
            assert self.string(a) == b"driver/micropump" and b == 0
            self.events.append(("mkdir",))
            result = MEM + 0x9400 if not self.proc_failure else 0
        elif name == "proc_create":
            assert c == MEM + 0x9400
            ops = next(k for k, v in self.symbols.items() if k.startswith("proc_ops_") and v == d)
            callbacks = {
                "proc_ops_icid": ("get_ic_id", None),
                "proc_ops_enable": ("enable_show", "enable_store"),
                "proc_ops_speed": ("speed_show", "speed_store"),
                "proc_ops_freq": ("freq_show", "freq_store"),
                "proc_ops_reg": ("reg_show", "reg_store"),
                "proc_ops_update": (None, "ram_update_store"),
                "proc_ops_duration": ("duration_show", "duration_store"),
            }
            for offset, callback in zip((0x10, 0x20), callbacks[ops]):
                assert self.read(d + offset, 8) == (self.symbols[callback] if callback else 0)
            self.events.append(("proc", self.string(a).decode(), b, ops))
            result = MEM + 0x9500
        elif name == "remove_proc_entry":
            self.events.append(("remove", self.string(a).decode(), bool(b)))
        elif name == "strnlen":
            result = min(len(self.string(a)), b)
        elif name == "init_timer_key":
            assert a in (CTX + 0x280, CTX + 0x2e8) and b == self.externals["delayed_work_timer_fn"]
            assert c == 0x200000 and d == 0 and self.x(4) == 0
            self.events.append(("timer", a - CTX, c))
        elif name == "__msecs_to_jiffies":
            self.events.append(("jiffies", a & 0xffffffff))
            result = ((a & 0xffffffff) + 3) // 4
        elif name == "queue_delayed_work_on":
            assert a == 32 and b == MEM + 0x9000 and c in (CTX + 0x260, CTX + 0x2c8)
            self.events.append(("queue", a, c - CTX, d))
            result = 1
        elif name == "request_firmware_nowait":
            assert b == 1 and self.string(c) == b"micop_ram.bin"
            assert d == MEM + 0x9100 and self.x(5) == CTX
            assert self.x(6) == self.symbols["ram_load"]
            self.events.append(("firmware_request", self.x(4)))
        elif name == "gpio_to_desc":
            self.events.append(("gpio", signed32(a)))
            result = MEM + 0x9200
        elif name == "gpiod_direction_output_raw":
            assert a == MEM + 0x9200
            self.events.append(("gpio_value", b & 0xffffffff))
        elif name == "__kmalloc_noprof":
            if self.alloc_failures:
                self.alloc_failures -= 1
            else:
                if self.firmware_active and not self.container_allocated:
                    self.container_allocated = True
                    result = CONTAINER
                else:
                    result = ALLOCATION
        elif name == "kfree":
            assert a in (ALLOCATION, CONTAINER)
        elif name == "release_firmware":
            assert a in (0, FIRMWARE)
            self.events.append(("release", bool(a)))
        elif name in ("mutex_lock", "mutex_unlock"):
            assert a == CTX + 0x1f0
            self.events.append((name,))
        elif name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)) if c else b"")
            result = a
        elif name == "i2c_transfer_buffer_flags":
            assert a == CLIENT and d == 0 and 0 < c <= 701
            payload = bytes(uc.mem_read(b, c))
            result = self.next_result(c)
            self.events.append(("write", payload.hex(), result))
            if result == c and len(payload) == 3:
                if not (self.probing and payload[0] == 0):
                    self.regs[payload[0]] = int.from_bytes(payload[1:], "big")
            if result == c and payload[0] == 0x20:
                self.ram_data = payload[1:]
        elif name == "i2c_transfer":
            assert a == ADAPTER and c == 2
            assert self.read(b, 2) == 0x58 and self.read(b + 4, 2) == 1
            assert self.read(b + 16, 2) == 0x58
            length = self.read(b + 20, 2)
            assert self.read(b + 18, 2) & 1
            reg = self.read(self.read(b + 8, 8), 1)
            result = self.next_result(2)
            self.events.append(("read", reg, result))
            if result == 2:
                if reg == 0x20:
                    data = self.ram_data[:length].ljust(length, b"\0")
                    if self.corrupt_readback and data:
                        data = bytes([data[0] ^ 1]) + data[1:]
                else:
                    assert length == 2
                    data = self.regs.get(reg, 0).to_bytes(2, "big")
                self.put(self.read(b + 24, 8), data)
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def next_result(self, success):
        return self.failures.pop(0) if self.failures else success

    def run_case(self, case):
        name, args, failures, alloc_failures, initial = case
        self.events, self.failures = [], list(failures)
        self.alloc_failures = alloc_failures
        self.copy_failure = False
        self.proc_failure = False
        self.firmware_active = name == "ram_load"
        self.probing = name == "aw_i2c_probe"
        self.probe_options = dict(functionality=1, allocation_failure=False, power_gpio=10,
                                  irq_gpio=11, gpio_request=0, irq_request=0,
                                  fifo=False, reg=True, missing_u32=False, register=0, chip=0x6027)
        self.container_allocated = False
        self.ram_data = b""
        self.corrupt_readback = False
        self.regs = {5: initial, 4: initial ^ 0xffff, 0x14: initial}
        for addr, size in ((CTX, 0x400), (CLIENT, 0x100), (DATA, 0x100), (ALLOCATION, 0x100)):
            self.put(addr, bytes(size))
        self.u64(CTX + 0x1e8, CLIENT)
        self.u64(CTX + 0x1e0, MEM + 0x9100)
        self.u64(self.symbols["g_aw86320"], CTX)
        if "system_wq" in self.externals:
            self.u64(self.externals["system_wq"], MEM + 0x9000)
        self.u32(CTX + 0x10, 0x12345678)
        self.put(CLIENT + 2, b"\x58\0")
        self.u64(CLIENT + 0x18, ADAPTER)
        # The suspend callback receives &client->dev. Its drvdata is at +0x98.
        self.u64(CLIENT + 0xb8, CTX)
        self.put(DATA, bytes(range(32)))
        if name == "haptic_i2c_read":
            ret = signed32(self.invoke(name, CTX, args[0], DATA + 0x40))
            value = self.read(DATA + 0x40, 2)
        elif name == "haptic_i2c_writes":
            ret = signed32(self.invoke(name, CTX, args[0], DATA, args[1]))
            value = None
        elif name == "haptic_i2c_write":
            ret = signed32(self.invoke(name, CTX, *args))
            value = None
        elif name == "haptic_i2c_write_bits":
            self.invoke(name, CTX, *args)
            ret, value = None, None
        elif name == "irq_handle":
            ret = signed32(self.invoke(name, 7, CTX))
            value = None
        elif name in ("aw_i2c_suspend", "aw_i2c_resume", "aw_shutdown"):
            ret = signed32(self.invoke(name, CLIENT + 0x20 if name == "aw_i2c_suspend" else CLIENT))
            if name == "aw_shutdown":
                ret = None
            value = None
        elif name == "ram_load_null":
            self.invoke("ram_load", 0, CTX)
            ret, value = None, self.read(CTX, 1)
        elif name == "ram_load":
            length, extra, bad_checksum, corrupt = args
            self.corrupt_readback = corrupt
            offset = 21 + extra
            data = bytearray(offset + length)
            for i in range(4):
                data[4 + 2*i:6 + 2*i] = (length if i == 3 else 0x123 + i).to_bytes(2, "little")
            data[12] = extra
            for i in range(extra):
                data[13 + i] = i + 1
            for i in range(length):
                data[offset + i] = (i * 17 + 3) & 255
            checksum = sum(data[offset:]) + int(bad_checksum)
            data[:4] = checksum.to_bytes(4, "little")
            self.put(FIRMWARE_DATA, bytes(data))
            self.u64(FIRMWARE, len(data))
            self.u64(FIRMWARE + 8, FIRMWARE_DATA)
            self.invoke(name, FIRMWARE, CTX)
            ret = None
            value = (self.read(CTX, 1), bytes(self.uc.mem_read(CTX + 0x334, 0x2f)).hex())
        elif name == "aw_i2c_probe":
            self.probe_options.update(args[0])
            self.put(CTX, bytes(0x400))
            self.u64(self.symbols["g_aw86320"], 0)
            self.put(self.symbols["g_chip_id"], b"-1\0" + bytes(29))
            self.u64(CLIENT + 0xb8, 0)
            self.u64(CLIENT + 0x308, MEM + 0x9600)
            self.u32(CLIENT + 0x3b4, 42)
            self.u64(ADAPTER + 0x10, MEM + 0x9700)
            self.u64(MEM + 0x9720, MEM + 0x9300)
            self.regs[0] = self.probe_options["chip"]
            ret = signed32(self.invoke(name, CLIENT))
            value = (self.read(CLIENT + 0xb8, 8) == CTX,
                     self.read(self.symbols["g_aw86320"], 8) == CTX,
                     bytes(self.uc.mem_read(CTX, 0x1c)).hex(),
                     bytes(self.uc.mem_read(self.symbols["g_chip_id"], 32)).hex())
        elif name in ("aw_driver_init", "aw_driver_exit"):
            self.probe_options["register"] = args[0]
            real = "init_module" if name == "aw_driver_init" else "cleanup_module"
            ret = signed32(self.invoke(real))
            if name == "aw_driver_exit":
                ret = None
            value = None
        elif name == "ram_work_routine":
            self.invoke(name, CTX + 0x260)
            ret, value = None, self.read(CTX, 1)
        elif name == "ram_work_init":
            self.invoke(name, CTX)
            ret, value = None, (self.read(CTX + 0x260, 8),
                                self.read(CTX + 0x278, 8) == self.symbols["ram_work_routine"])
        elif name == "create_pump_proc_entry":
            self.proc_failure = bool(args[0])
            self.invoke(name)
            ret, value = None, None
        elif name == "aw_remove":
            self.u64(self.symbols["micro_pump_proc_entry"], MEM + 0x9400)
            self.invoke(name, CLIENT)
            ret, value = None, None
        elif name == "get_ic_id":
            count, position = args
            output, pos = MEM + 0xa000, MEM + 0xb000
            self.put(output, bytes(64))
            self.u64(pos, position)
            ret = self.invoke(name, 0, output, count, pos)
            value = (self.read(pos, 8), bytes(self.uc.mem_read(output, 64)).hex())
        elif name == "enableMicroPump":
            enable, gpio = args
            self.u32(CTX + 8, 70)
            self.u32(CTX + 0x0c, 123)
            self.put(CTX + 0x14, (10).to_bytes(2, "little"))
            self.u32(CTX + 0x18, gpio)
            self.byte(CTX + 0x346, 1)
            self.invoke(name, CTX, enable)
            ret, value = None, (self.read(CTX, 1), self.read(CTX + 0x10, 4))
        elif name == "aw86320_play_mode":
            mode, mode2, mode1 = args
            self.byte(CTX + 1, 7)
            self.byte(CTX + 0x345, mode2)
            self.byte(CTX + 0x346, mode1)
            self.invoke(name, CTX, mode)
            ret, value = None, self.read(CTX + 1, 1)
        elif name == "aw86320_timecheck_work_handle":
            self.invoke(name)
            ret, value = None, self.read(CTX + 0x10, 4)
        elif name == "aw86320_timecheck_work_init":
            self.u32(CTX + 0x0c, args[0])
            self.invoke(name, CTX)
            ret = None
            if self.read(CTX + 0x2c8, 8):
                value = (self.read(CTX + 0x2c8, 8),
                         self.read(CTX + 0x2d0, 8) == CTX + 0x2d0,
                         self.read(CTX + 0x2d8, 8) == CTX + 0x2d0,
                         self.read(CTX + 0x2e0, 8) == self.symbols[name.replace("_init", "_handle")])
            else:
                value = None
        elif name == "aw86320_play_atsin0":
            duration, frequency, level, mode2, mode1, wave_a, wave_b = args
            self.u32(CTX + 0x0c, duration)
            self.byte(CTX + 0x345, mode2)
            self.byte(CTX + 0x346, mode1)
            self.u32(CTX + 0x348, wave_a)
            self.u32(CTX + 0x34c, wave_b)
            self.invoke(name, duration, frequency, level)
            ret = None
            value = (self.read(CTX + 1, 1), self.read(CTX + 0x10, 4),
                     self.read(CTX + 0x2c8, 8))
        elif name.endswith("_show"):
            count, position, field = args
            self.u32(CTX + 8, 70)
            self.u32(CTX + 0x0c, 123)
            self.u32(CTX + 0x10, 1)
            self.put(CTX + 0x14, (456).to_bytes(2, "little"))
            output, pos = MEM + 0xa000, MEM + 0xb000
            self.put(output, bytes(1024))
            self.u64(pos, position)
            ret = self.invoke(name, 0, output, count, pos)
            value = (self.read(pos, 8), bytes(self.uc.mem_read(output, 1024)).hex())
        elif name.endswith("_store"):
            payload, count, active, self.copy_failure = args
            self.u32(CTX + 8, 70)
            self.u32(CTX + 0x0c, 123)
            self.u32(CTX + 0x10, active)
            self.put(CTX + 0x14, (456).to_bytes(2, "little"))
            self.byte(CTX + 0x346, 1)
            self.put(DATA, payload + b"\0" * 16)
            ret = self.invoke(name, 0, DATA, count, 0)
            value = (self.read(CTX + 8, 4), self.read(CTX + 0x0c, 4),
                     self.read(CTX + 0x10, 4), self.read(CTX + 0x14, 2))
        else:
            self.invoke(name, CTX)
            ret, value = None, None
        return (ret, value, self.events, sorted(self.regs.items()))


def cases():
    failures = [(), (-5,), (-5, -5, -5, -5, -5), (0,), (1,), (-5, 0, 1)]
    for failure, initial in itertools.product(failures, (0, 0x1234, 0xffff)):
        for reg in (0, 4, 5, 0xff):
            yield ("haptic_i2c_read", (reg,), failure, 0, initial)
            for value in (0, 0x1234, 0xffff, 0x12345678):
                yield ("haptic_i2c_write", (reg, value), failure, 0, initial)
            for mask, value in ((0, 0xffff), (0xffff, 0), (0xfdff, 0), (0xff00, 0x1234)):
                yield ("haptic_i2c_write_bits", (reg, mask, value), failure, 0, initial)
            for length in (0, 1, 2, 8, 16):
                yield ("haptic_i2c_writes", (reg, length), failure, 0, initial)
        for name in ("aw86320_misc_para_init", "aw86320_interrupt_setup", "irq_handle"):
            yield (name, (), failure, 0, initial)
    for count in (1, 2, 5, 6):
        for name, args in (("haptic_i2c_writes", (5, 2)),
                           ("haptic_i2c_write", (5, 0x1234)),
                           ("aw86320_misc_para_init", ())):
            yield (name, args, (), count, 0x1234)
    for failure, mode, mode2, mode1 in itertools.product(
            failures, (0, 1, 255), (0, 1, 2), (0, 1, 2)):
        yield ("aw86320_play_mode", (mode, mode2, mode1), failure, 0, 0)
    for failure, initial in itertools.product(failures, (0, 0x100, 0xf00)):
        yield ("aw86320_play_stop", (), failure, 0, initial)
        yield ("aw86320_timecheck_work_handle", (), failure, 0, initial)
        for name in ("aw_i2c_suspend", "aw_i2c_resume"):
            yield (name, (), failure, 0, initial)
    for duration in (0, 1, 1023, 1024, 1025, 2000, 0x7fffffff, 0x80000000, 0xffffffff):
        yield ("aw86320_timecheck_work_init", (duration,), (), 0, 0)
    yield ("aw_shutdown", (), (), 0, 0)
    for duration, frequency, level, mode2, mode1 in itertools.product(
            (0, 1, 1022, 1023, 1024, 0x10001), (0, 90, 91, 0x10001),
            (0, 500, 501), (0, 1), (0, 1)):
        yield ("aw86320_play_atsin0", (duration, frequency, level, mode2, mode1, 1, 1),
               (), 0, 0)
    for name, count, position in itertools.product(
            ("duration_show", "enable_show", "freq_show", "speed_show", "reg_show"),
            (0, 1, 4, 32), (0, 1, 8)):
        yield (name, (count, position, 0), (), 0, 0)
    inputs = (b"", b"0", b"1\n", b"90", b"91", b"500", b"1023", b"1024",
              b"0x10", b"077", b"08", b"-1", b"+5", b"high\n", b"mid\n",
              b"low\n", b"high", b"999999999999", b"12x\n")
    for name, payload, active, copy_failure in itertools.product(
            ("duration_store", "freq_store", "speed_store"), inputs, (0, 1), (False, True)):
        yield (name, (payload, len(payload), active, copy_failure), (), 0, 0)
    for payload, copy_failure in itertools.product(
            (b"0x01 0xabcd\n", b"ff 1234", b"100 10000", b"1", b"junk", b""),
            (False, True)):
        yield ("reg_store", (payload, len(payload), 0, copy_failure), (), 0, 0)
    for length, extra, bad, corrupt in itertools.product(
            (0, 1, 2, 7, 32, 699, 700), (0, 1, 5, 9), (False, True), (False, True)):
        yield ("ram_load", (length, extra, bad, corrupt), (), 0, 0)
    for failures, allocation in itertools.product(
            ((-5,), (0,), (-5, -5, -5, -5, -5), (1, 2, 0)), (0, 1)):
        yield ("ram_load", (16, 3, False, False), failures, allocation, 0)
    for enable, gpio, failure in itertools.product((0, 1, 2), (-1, 0, 24), ((), (-5,))):
        yield ("enableMicroPump", (enable, gpio), failure, 0, 0)
    for name in ("ram_work_init", "ram_work_routine"):
        yield (name, (), (), 0, 0)
    for failure in (0, 1):
        yield ("create_pump_proc_entry", (failure,), (), 0, 0)
    yield ("aw_remove", (), (), 0, 0)
    for count, pos in itertools.product((0, 1, 32), (0, 1)):
        yield ("get_ic_id", (count, pos), (), 0, 0)
    for name, payload in itertools.product(
            ("enable_store", "ram_update_store"), (b"", b"0", b"1\n", b"2", b"bad")):
        yield (name, (payload, len(payload), 0, False), (), 0, 0)
    for options in ({}, {"functionality": 0}, {"allocation_failure": True},
                    {"power_gpio": -1}, {"gpio_request": -16}, {"irq_gpio": -1},
                    {"irq_request": -1}, {"chip": 0x1234},
                    {"fifo": True, "reg": False}, {"fifo": True, "reg": True},
                    {"missing_u32": True}):
        yield ("aw_i2c_probe", (options,), (), 0, 0)
    for failure in ((), (-5,), (-5, -5, -5, -5, -5)):
        yield ("aw_i2c_probe", ({},), failure, 0, 0)
    for name, result in itertools.product(("aw_driver_init", "aw_driver_exit"), (0, -5)):
        yield (name, (result,), (), 0, 0)
    yield ("ram_load_null", (), (), 0, 0)


def malformed_firmware_checks(candidate):
    """Candidate-only bounds checks. Stock may trap on these inputs."""
    cases = ((0, 0, 0), (12, 0, 0), (20, 0, 0), (50, 10, 0),
             (30, 0, 20), (722, 0, 701))
    candidate.run_case(("ram_load_null", (), (), 0, 0))
    for size, extra, length in cases:
        data = bytearray(max(size, 21))
        data[10:12] = length.to_bytes(2, "little")
        data[12] = extra
        candidate.put(FIRMWARE_DATA, bytes(data))
        candidate.u64(FIRMWARE, size)
        candidate.u64(FIRMWARE + 8, FIRMWARE_DATA)
        candidate.events = []
        candidate.invoke("ram_load", FIRMWARE, CTX)
        assert candidate.events == [("release", True)], (size, extra, length, candidate.events)
    return len(cases)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = AWModule(args.stock), AWModule(args.candidate)
    count = 0
    for case in cases():
        expected, actual = stock.run_case(case), candidate.run_case(case)
        if expected != actual:
            raise AssertionError(f"Case {case!r}\\nstock {expected!r}\\ncandidate {actual!r}")
        count += 1
    safety_count = malformed_firmware_checks(candidate)
    print(json.dumps({
        "schema": 1, "status": "PASS", "cases": count, "candidate_only_bounds_cases": safety_count,
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "scope": "I2C, playback, firmware parsing and RAM verification, probe, proc controls, power and registration with mocked services",
        "limits": ["No hardware or module loading", "Logging and allocation internals omitted",
                   "Concurrency, real firmware delivery, GPIO and kernel integration remain untested",
                   "Malformed firmware bounds are checked on the candidate only"],
    }, indent=2))


if __name__ == "__main__":
    main()
