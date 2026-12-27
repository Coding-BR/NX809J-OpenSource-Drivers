#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify workqueue initialization, failure cleanup and cancellation in the ARM64 candidate."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, DEVICE, STOP

CONTROL, REPORT = 0xd00000, 0xe00000
CALLBACKS = {0x4c0 + 104 * i: f'tpd_id{i}_report_work' for i in range(10)}
CALLBACKS.update({0x8d0: 'ztp_probe_work', 0x938: 'tp_ghost_check_work', 0x9a0: 'tpd_suspend_work',
                  0x9c0: 'tpd_resume_work', 0x9e0: 'ufp_report_lcd_state_work', 0xa50: 'zlog_register_work'})
NORMAL = {0x9a0, 0x9c0}
DELAYED = CALLBACKS.keys() - NORMAL


def check(ok, message):
    if not ok:
        raise ValueError(message)


class Queues(Touch):
    functions = ('tpd_workqueue_init', 'tpd_report_work_init', 'tpd_resume_work_init', 'zlog_register_work_init',
                 'tpd_workqueue_deinit', 'tpd_report_work_deinit', 'tpd_resume_work_deinit', 'zlog_register_work_deinit')
    services = {'alloc_workqueue', 'destroy_workqueue', 'init_timer_key', 'delayed_work_timer_fn',
                'cancel_delayed_work_sync', 'cancel_work_sync', 'vfree'}
    extra_data = tuple(CALLBACKS.values())

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = uc.reg_read(arm.UC_ARM64_REG_X0)
        result = 0
        if name == 'alloc_workqueue':
            self.allocations += 1
            result = 0 if self.allocations == self.fail else (CONTROL if self.allocations == 1 else REPORT)
            self.calls.append((name, result))
        elif name == 'destroy_workqueue':
            check(x in (CONTROL, REPORT), 'Null or unknown queue')
            self.calls.append((name, x))
        elif name == 'init_timer_key':
            self.timers.append(x - DEVICE - 32)
        elif name in ('cancel_delayed_work_sync', 'cancel_work_sync'):
            self.calls.append((name, x - DEVICE))
        elif name == 'vfree':
            check(x == 0, 'Expected unallocated zlog buffer')
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run_queue(self, name):
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.fn[name][0], STOP, count=1500)
        check(self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, name)
        return self.uc.reg_read(arm.UC_ARM64_REG_W0)

    def scenario(self, fail):
        self.fail, self.allocations, self.timers = fail, 0, []
        self.uc.mem_write(DEVICE, bytes(4104))
        self.calls.clear()
        result = self.run_queue('tpd_workqueue_init')
        if fail:
            expected = [('alloc_workqueue', 0)] if fail == 1 else [
                ('alloc_workqueue', CONTROL), ('alloc_workqueue', 0), ('destroy_workqueue', CONTROL)]
            check(result == 0xfffffff4 and self.calls == expected and not self.timers, self.calls)
        else:
            check(result == 0 and sorted(self.timers) == sorted(DELAYED), self.timers)
            for off, name in CALLBACKS.items():
                actual, = struct.unpack('<Q', self.uc.mem_read(DEVICE + off + 24, 8))
                check(actual == self.symbols[name], name)
        self.calls.clear()
        self.run_queue('tpd_workqueue_deinit')
        if fail:
            check(not self.calls, 'Teardown after failed setup')
        else:
            expected = [('cancel_work_sync', off) for off in NORMAL]
            expected += [('cancel_delayed_work_sync', off) for off in DELAYED]
            check(sorted(self.calls[:-2]) == sorted(expected), self.calls)
            check(self.calls[-2:] == [('destroy_workqueue', REPORT), ('destroy_workqueue', CONTROL)], self.calls)
        check(self.uc.mem_read(DEVICE + 0x4b0, 16) == bytes(16), 'Stale queue pointers')
        self.calls.clear()
        self.run_queue('tpd_workqueue_deinit')
        check(not self.calls, 'Duplicate teardown')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ('stock', 'candidate'):
        ap.add_argument('--' + key, type=Path, required=True)
    args = ap.parse_args()
    model = Queues(args.candidate)
    for fail in (1, 2, 0):
        model.scenario(fail)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          scope='ARM64 candidate only. Simulated failure of each allocation and successful setup with repeated teardown.',
                          case_count=3, passed=3, registered_callbacks=len(CALLBACKS),
                          delayed_work=len(DELAYED), match=True, device_access=False), indent=2))


if __name__ == '__main__':
    main()
