#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen disconnect callbacks and resource release offline."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP

TASK = 0xb00000
CTX, HW, MANAGED, INPUT, WQ = (TASK + n for n in (0x2000, 0x5000, 0x6000, 0x7000, 0x8000))
IRQ, POWER = STUB + 0x800, STUB + 0x900


def put(uc, addr, fmt, *values):
    uc.mem_write(addr, struct.pack(fmt, *values))


class Disconnect(Touch):
    functions = ('syna_dev_disconnect',)
    services = dict.fromkeys(('_printk', 'cancel_delayed_work_sync', '__flush_workqueue',
                             'destroy_workqueue', 'syna_charger_stop',
                             'syna_request_managed_device', 'devm_free_irq',
                             'input_unregister_device', '__stack_chk_fail'), 0)

    def __init__(self, path):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(TASK, 0x10000)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(uc, TASK + 0x710, '<Q', 0x12345678)
        for address, prefix in ((IRQ, 0x342e61b1), (POWER, 0x5f30282b)):
            put(uc, address - 4, '<II', prefix, 0xd65f03c0)
            uc.hook_add(UC_HOOK_CODE, self.callback, begin=address, end=address)

    def callback(self, uc, pc, size, ctx):
        a, b = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
        self.calls.append(('irq' if pc == IRQ else 'power', a, b & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.callback_result & 0xffffffffffffffff)

    def service(self, uc, pc, size, ctx):
        if pc not in self.stubs:
            return
        name = self.stubs[pc]
        a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == 'syna_request_managed_device':
            result = MANAGED if self.managed else 0
        elif name == 'cancel_delayed_work_sync':
            self.calls.append(('cancel', a))
            result = 1
        elif name == 'destroy_workqueue':
            self.calls.append(('destroy', a))
        elif name == 'devm_free_irq':
            self.calls.append(('free_irq', a, b & 0xffffffff, c))
        elif name == 'input_unregister_device':
            self.calls.append(('input_unregister', a))
        elif name == 'syna_charger_stop':
            self.charger_stops += 1
        elif name not in ('_printk', '__flush_workqueue'):
            raise ValueError('Unexpected service: ' + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, connected, mode, queue, irq_id, irq_cb, power_cb, managed, input_dev, callback_result):
        uc = self.uc
        self.calls, self.charger_stops = [], 0
        self.managed, self.callback_result = managed, callback_result
        uc.mem_write(CTX, bytes(0x4000))
        put(uc, CTX + 0x270, '<Q', HW)
        put(uc, CTX + 0x3b0, '<Q', INPUT if input_dev else 0)
        put(uc, CTX + 0x430, '<Q', WQ if queue else 0)
        put(uc, CTX + 0x57c, '<I', mode)
        uc.mem_write(CTX + 0x582, bytes((int(connected),)))
        put(uc, HW + 0x40, '<Q', IRQ if irq_cb else 0)
        put(uc, HW + 0xb8, '<I', irq_id)
        uc.mem_write(HW + 0xbc, b'\x01')
        put(uc, HW + 0x180, '<Q', POWER if power_cb else 0)
        for reg, value in ((arm.UC_ARM64_REG_X0, CTX), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_dev_disconnect'][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Disconnect did not return')
        # The candidate additionally stops its charger observer and clears the queue pointer.
        state = tuple(bytes(uc.mem_read(CTX + n, size)).hex()
                      for n, size in ((0x3b0, 0x14), (0x57c, 8)))
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls, state,
                bytes(uc.mem_read(HW + 0xb8, 5)).hex())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    stock, candidate = Disconnect(args.stock), Disconnect(args.candidate)
    cases = itertools.product((False, True), (0, 1, 2, 3, 4), (False, True), (0, 17, 0xffffffff),
                              (False, True), (False, True), (False, True),
                              (False, True), (0, -5))
    failures, count = [], 0
    for case in cases:
        count += 1
        old, new = stock.run(*case), candidate.run(*case)
        connected, mode, queue = case[:3]
        cleanup = [('cancel', CTX + 0x3c8), ('destroy', WQ)] if queue else []
        stock_cleanup = cleanup if connected and mode != 3 else []
        stock_events = [c for c in old[1] if c[0] not in ('cancel', 'destroy')]
        queue_cleared = not any(candidate.uc.mem_read(CTX + 0x430, 8)) if queue else True
        # The reconstructed driver also cleans an existing queue after a partial disconnect.
        if (old[0] != new[0] or old[2:] != new[2:] or
                old[1] != stock_cleanup + stock_events or new[1] != cleanup + stock_events or
                candidate.charger_stops != 1 or not queue_cleared):
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:3], device_access=False,
                          scope='Disconnect callbacks and resource release; charger stop and workqueue flush are simulated'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
