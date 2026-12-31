#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AWP1921 I2C and pump control paths with mocked ARM64 services."""
import argparse
import hashlib
import json
import re
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, STUB, arm, UC_HOOK_CODE


class PumpModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name == "strnlen":
            result = min(len(self.string(a)), b)
        elif name == "sprintf":
            assert self.string(b) == b"%02X "
            data = f"{c & 0xffffffff:02X} ".encode()
            self.put(a, data + b"\0")
            result = len(data)
        elif name == "i2c_transfer":
            msgs = []
            for i in range(c & 0xffffffff):
                p = b + i * 16
                addr, flags, length = (self.read(p + off, 2) for off in (0, 2, 4))
                buf = self.read(p + 8, 8)
                payload = None if flags & 1 else bytes(uc.mem_read(buf, length)).hex()
                msgs.append((addr, flags, length, payload))
                if flags & 1 and self.transfer_result(c) >= c:
                    value = self.regs.get(self.last_reg, 0)
                    self.put(buf, value.to_bytes(2, "big"))
                elif not flags & 1:
                    self.last_reg = self.read(buf, 1)
            result = self.transfer_result(c)
            if c == 1 and result == 1:
                raw = bytes.fromhex(msgs[0][3])
                self.regs[raw[0]] = int.from_bytes(raw[1:3], "big")
            self.events.append((name, msgs, result))
            self.transfer_index += 1
        elif name == "usleep_range_state":
            self.events.append((name, a, b, c & 0xffffffff))
        elif name == "msleep":
            self.events.append((name, a & 0xffffffff))
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x8000 + (a & 0xff) * 8
        elif name == "gpiod_direction_output_raw":
            self.events.append((name, (a - MEM - 0x8000) // 8, b & 0xffffffff))
        elif name == "cancel_delayed_work_sync":
            self.events.append((name, a == MEM + 0x2830))
        elif name == "queue_delayed_work_on":
            self.events.append((name, a & 0xffffffff, c == MEM + 0x2830, d))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def transfer_result(self, count):
        if self.transfer_index < len(self.failures):
            return self.failures[self.transfer_index]
        return count

    def setup(self, case):
        self.events, self.regs = [], {2: case["status"], 0x14: 0x1234, 0x15: 0xabcd}
        self.failures, self.transfer_index, self.last_reg = case["failures"], 0, 0
        self.put(MEM + 0x2000, bytes(0xdc0))
        self.put(MEM + 0x4000, bytes(0x400))
        self.u64(self.symbols["mAWP1921"], MEM + 0x2000)
        self.u64(MEM + 0x2000, MEM + 0x4000)
        self.put(MEM + 0x4002, (0x58).to_bytes(2, "little"))
        self.u64(MEM + 0x4018, MEM + 0x5000)
        self.u32(MEM + 0x2014, case["gpio"])
        self.u32(MEM + 0x2824, case["enabled"])
        self.u32(MEM + 0x2828, case["speed"])
        self.put(MEM + 0x282c, case["freq"].to_bytes(2, "little"))

    def scenario(self, case):
        self.setup(case)
        op = case["op"]
        if op == "read":
            self.put(MEM + 0x6000, b"\x55\xaa")
            ret = self.invoke("awp1921_i2c_read", MEM + 0x2000, case["reg"], MEM + 0x6000)
            observed = (ret & 0xffffffff, self.read(MEM + 0x6000, 2))
        elif op == "write":
            self.invoke("awp1921_i2c_write", MEM + 0x2000, case["reg"], case["value"])
            observed = ()
        elif op == "enable":
            self.invoke("enableMicroPump", MEM + 0x2000, case["on"])
            observed = ()
        elif op == "reset":
            self.invoke("soft_reset", MEM + 0x2000)
            observed = ()
        elif op == "check":
            self.invoke("awp1921_check_handle", MEM + 0x2830)
            observed = ()
        else:
            ret = self.invoke("awp1921_irq_handle", 7, MEM + 0x2000)
            observed = (ret & 0xffffffff,)
        return (observed, self.events, self.read(MEM + 0x2824, 4),
                sorted(self.regs.items()))


class ProbeModule(PumpModule):
    def functionality(self, uc, pc, size, ctx):
        self.events.append(("functionality",))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.func)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "devm_kmalloc":
            self.events.append((name, a == MEM + 0x4020, b, c))
            result = 0 if self.fail == "alloc" else MEM + 0x2000
        elif name == "of_get_named_gpio":
            key = self.string(b).decode()
            self.events.append((name, key, c))
            result = -517 if self.fail == key else {"irq-gpio": 12, "power-en": 13}[key]
        elif name == "gpio_request":
            key = self.string(b).decode()
            self.events.append((name, a & 0xffffffff, key))
            result = -16 if self.fail == key else 0
        elif name == "gpio_free":
            self.events.append((name, a & 0xffffffff))
        elif name == "gpiod_to_irq":
            self.events.append((name, (a - MEM - 0x8000) // 8))
            result = 33
        elif name == "devm_request_threaded_irq":
            self.events.append((name, a == MEM + 0x4020, b & 0xffffffff, bool(c),
                                d == self.symbols["awp1921_irq_handle"],
                                self.x(4) & 0xffffffff, self.string(self.x(5)).decode(),
                                self.x(6) == MEM + 0x2000))
            result = -16 if self.fail == "irq" else 0
        elif name == "proc_mkdir":
            self.events.append((name, self.string(a).decode(), bool(b)))
            result = 0 if self.fail == "mkdir" else MEM + 0x6000
        elif name == "proc_create":
            key = self.string(a).decode()
            callbacks = tuple(sorted(n for n in ("get_ic_id", "enable_show", "enable_store",
                                                  "speed_show", "speed_store", "freq_show",
                                                  "freq_store", "reg_show", "reg_store")
                                     if any(self.read(d + off, 8) == self.symbols.get(n, -1)
                                            for off in range(8, 0x60, 8))))
            self.events.append((name, key, b & 0xffffffff, c == MEM + 0x6000, callbacks))
            result = 0 if self.fail == key else MEM + 0x6100
        elif name == "remove_proc_entry":
            self.events.append((name, self.string(a).decode(), b == MEM + 0x6000))
        elif name in ("i2c_register_driver", "i2c_del_driver"):
            self.events.append((name, b == self.symbols["awp1921_i2c_driver"]))
            result = -16 if name == "i2c_register_driver" and self.fail == "register" else 0
        elif name == "init_timer_key":
            self.events.append((name, a - (MEM + 0x2000), b == self.externals.get("delayed_work_timer_fn"),
                                c & 0xffffffff))
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def probe(self, case):
        self.events, self.regs = [], {0x1e: case["chip"]}
        self.fail, self.func = case["fail"], case["func"]
        self.failures = (-5,) * 6 if self.fail == "read" else ()
        self.transfer_index, self.last_reg = 0, 0
        self.put(MEM + 0x2000, bytes(0xdc0))
        self.put(MEM + 0x4000, bytes(0x400))
        self.put(MEM + 0x5000, bytes(0x400))
        self.put(MEM + 0x5400, bytes(0x100))
        self.u64(MEM + 0x4018, MEM + 0x5000)
        self.u64(MEM + 0x5010, MEM + 0x5400)
        self.u64(MEM + 0x5420, STUB + 0x8000)
        self.u64(MEM + 0x4308, MEM + 0x7000)
        self.u32(STUB + 0x7ffc, 0x7cc2eb16)
        self.u32(STUB + 0x8000, 0xd65f03c0)
        if not hasattr(self, "func_hook"):
            self.func_hook = self.uc.hook_add(UC_HOOK_CODE, self.functionality,
                                              begin=STUB + 0x8000, end=STUB + 0x8000)
        ret = self.invoke("awp1921_i2c_probe", MEM + 0x4000) & 0xffffffff
        data = tuple(self.read(MEM + 0x2000 + off, size) for off, size in
                     ((0x10, 2), (0x14, 4), (0x18, 4), (0x824, 4), (0x828, 4), (0x82c, 2)))
        if ret == 0 and case["remove"]:
            self.invoke("awp1921_i2c_remove", MEM + 0x4000)
        return ret, self.events, data if ret == 0 else None


class ProcModule(PumpModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "__check_object_size":
            pass
        elif name == "__arch_copy_from_user":
            result = c if self.copy_fail else 0
            if not self.copy_fail:
                self.put(a, bytes(uc.mem_read(b, c)))
        elif name == "kstrtouint":
            text = self.string(a)
            try:
                if not re.fullmatch(rb"\+?(?:0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)\n?", text):
                    raise ValueError()
                raw = text.rstrip(b"\n").lstrip(b"+")
                value = int(raw, 16 if raw.lower().startswith(b"0x") else 8 if raw.startswith(b"0") else 10)
                if value > 0xffffffff:
                    raise ValueError()
                self.u32(c, value)
            except ValueError:
                result = -22
        elif name == "sscanf":
            assert self.string(b) == b"%x %x"
            words = self.string(a).split()
            try:
                values = [int(w, 16) for w in words[:2]]
                for dest, value in zip((c, d), values):
                    self.u32(dest, value)
                result = len(values)
            except ValueError:
                result = 0
        elif name == "snprintf":
            fmt = self.string(c)
            if fmt == b"%u\n":
                text = f"{d & 0xffffffff}\n".encode()
            elif fmt == b"reg:0x%02x=0x%04x\n":
                text = f"reg:0x{d & 0xffffffff:02x}=0x{self.x(4) & 0xffffffff:04x}\n".encode()
            else:
                raise AssertionError(f"Unexpected format {fmt!r}")
            if b:
                self.put(a, text[:b-1] + b"\0")
            result = len(text)
        elif name == "simple_read_from_buffer":
            offset = self.read(c, 8)
            available = self.x(4)
            result = min(b, max(0, available - offset))
            if result:
                self.put(a, bytes(uc.mem_read(d + offset, result)))
                self.u64(c, offset + result)
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def proc(self, case):
        self.setup(dict(status=0x20, failures=(), gpio=12, enabled=case["enabled"], speed=24, freq=4))
        self.copy_fail = case["copy_fail"]
        self.put(self.symbols["g_chip_id"], b"awp1921\0" + bytes(24))
        buf, pos = MEM + 0x9000, MEM + 0xa000
        self.put(buf, bytes(0x1000))
        self.u64(pos, case["offset"])
        op = case["op"]
        if op.endswith("_store"):
            value = case["value"]
            self.put(buf, value + b"\0")
            ret = self.invoke(op, 0, buf, len(value), pos) & MASK
            output = b""
        else:
            ret = self.invoke(op, 0, buf, case["count"], pos) & MASK
            output = bytes(self.uc.mem_read(buf, min(ret, 0x1000))).hex() if ret <= 0x1000 else ""
        return (ret, output, self.read(pos, 8), self.read(MEM + 0x2824, 4),
                self.read(MEM + 0x2828, 4), self.read(MEM + 0x282c, 2), self.events,
                sorted(self.regs.items()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--worker-no-self-cancel", action="store_true",
                   help="Compare the worker after removing only stock synchronous self-cancellation")
    args = p.parse_args()
    stock, candidate = PumpModule(args.stock), PumpModule(args.candidate)
    base = dict(op="", status=0, failures=(), gpio=12, enabled=0, speed=24, freq=4,
                reg=2, value=0x5283, on=0)
    failures = ((), (-5,), (-5, -5, 2), (-5,) * 6, (0,), (1,), (2,))
    scenarios = []
    for op, reg, fail in product(("read", "write"), (0, 1, 2, 0x14, 0x1e, 255), failures):
        for val in ((0, 0x401f, 0xffff, 0x12345678) if op == "write" else (0,)):
            scenarios.append(dict(base, op=op, reg=reg, failures=fail, value=val))
    for on, enabled, gpio, speed, freq, fail in product(
            (0, 1, 7), (0, 1), (-1, 0, 12), (0, 24, 31, 255), (0, 4, 65535),
            ((), (-5, -5, 1))):
        scenarios.append(dict(base, op="enable", on=on, enabled=enabled, gpio=gpio,
                              speed=speed, freq=freq, failures=fail))
    for op, status, fail in product(("reset", "check", "irq"), (0, 0x20, 0xffff),
                                    ((), (-5, -5, 2))):
        scenarios.append(dict(base, op=op, status=status, failures=fail))
    mismatches, examples, worker_differences = 0, [], 0
    for case in scenarios:
        left, right = stock.scenario(case), candidate.scenario(case)
        if (args.worker_no_self_cancel and left != right and case["op"] == "check"
                and case["status"] & 0x20 and case["gpio"] >= 0):
            removed = [event for event in left[1] if event[0] == "cancel_delayed_work_sync"]
            remaining = [event for event in left[1] if event[0] != "cancel_delayed_work_sync"]
            normalized = (left[0], remaining, *left[2:])
            if removed and all(event[1] for event in removed) and normalized == right:
                worker_differences += 1
                continue
        if left != right:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=left, candidate=right))
    probe_stock, probe_candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    probe_cases, intentional = 0, []
    for fail, func, chip, remove in product(
            (None, "irq-gpio", "awp1921_irq_gpio", "power-en", "awp1921_power_en",
             "irq", "mkdir", "icid", "enable", "speed", "freq", "reg", "read"),
            (0, 1), (0x5081, 0xffff), (False, True)):
        case = dict(fail=fail, func=func, chip=chip, remove=remove)
        left, right = probe_stock.probe(case), probe_candidate.probe(case)
        probe_cases += 1
        if left != right:
            # Stock frees GPIO 0 before acquiring it on early IRQ GPIO failures.
            # It also removes entries with a NULL parent if proc_mkdir fails.
            early_gpio = (func and fail in ("irq-gpio", "awp1921_irq_gpio")
                          and left[0] == right[0]
                          and left[1] == right[1] + [("gpio_free", 0)])
            missing_proc = (func and fail == "mkdir" and remove
                            and left[0] == right[0] and left[2] == right[2]
                            and left[1][:-6] == right[1]
                            and all(event[0] == "remove_proc_entry" and not event[2]
                                    for event in left[1][-6:]))
            if early_gpio or missing_proc:
                intentional.append(case)
            else:
                mismatches += 1
                if len(examples) < 5:
                    examples.append(dict(case=case, stock=left, candidate=right))
    proc_stock, proc_candidate = ProcModule(args.stock), ProcModule(args.candidate)
    proc_cases = 0
    for op, enabled, offset, count in product(
            ("get_ic_id", "enable_show", "speed_show", "freq_show", "reg_show"),
            (0, 1), (0, 1, 100), (0, 3, 1024)):
        case = dict(op=op, enabled=enabled, offset=offset, count=count, copy_fail=False)
        left, right = proc_stock.proc(case), proc_candidate.proc(case)
        proc_cases += 1
        if left != right:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=left, candidate=right))
    for op, enabled, value, fail in product(
            ("enable_store", "speed_store", "freq_store", "reg_store"), (0, 1),
            (b"", b"0", b"1\n", b"high\n", b"mid\n", b"low\n", b"high",
             b"90", b"9999999999", b"0xffff", b"14 1234", b"bad", b"-1"), (False, True)):
        case = dict(op=op, enabled=enabled, offset=0, value=value, copy_fail=fail)
        left, right = proc_stock.proc(case), proc_candidate.proc(case)
        proc_cases += 1
        if left != right:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case={**case, "value": value.hex()}, stock=left, candidate=right))
    lifecycle_cases = 0
    for fail in (None, "register"):
        results = []
        for module in (probe_stock, probe_candidate):
            module.fail, module.events = fail, []
            ret = module.invoke("init_module") & 0xffffffff
            if not ret:
                module.invoke("cleanup_module")
            results.append((ret, module.events))
        lifecycle_cases += 1
        if results[0] != results[1]:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case={"lifecycle": fail}, stock=results[0], candidate=results[1]))
    try:
        probe_stock.probe(dict(fail="alloc", func=1, chip=0x5081, remove=False))
    except Exception as exc:
        from unicorn import UcError, UC_ERR_READ_UNMAPPED
        if not isinstance(exc, UcError) or exc.errno != UC_ERR_READ_UNMAPPED or probe_stock.x(19):
            raise
    else:
        raise AssertionError("Expected stock null dereference on allocation failure")
    alloc_result = probe_candidate.probe(dict(fail="alloc", func=1, chip=0x5081, remove=False))
    assert alloc_result[0] == 0xffffffff
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "control_cases": len(scenarios), "probe_cases": probe_cases, "proc_cases": proc_cases, "lifecycle_cases": lifecycle_cases,
                      "cases": len(scenarios) + probe_cases + proc_cases + lifecycle_cases,
                      "allocation_failure": "stock null dereference; candidate returns -1", "worker_self_cancel_differences": worker_differences, "mismatch_count": mismatches, "intentional_safety_differences": intentional,
                      "examples": examples,
                      "limitations": ["I2C, GPIO, scheduling and delays are mocked",
                                      "Logs, concurrency and hardware are untested"]},
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
