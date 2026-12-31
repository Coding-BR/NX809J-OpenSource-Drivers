#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen suspend and resume paths with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import arm64_const as arm
from unicorn import UcError
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP
from test_zte_tpd_dev_probe import put, redirect_local_calls, signed32

TASK, DEV, CTX, HW, TCM = (0xb00000 + n * 0x10000 for n in range(5))
IRQ, RESET = STUB + 0x800, STUB + 0x900
SERVICES = dict.fromkeys((
    '_printk', '__stack_chk_fail', 'complete', 'msleep',
    'report_ufp_uevent', 'syna_dev_enable_lowpwr_gesture',
    'syna_dev_enter_normal_sensing', 'syna_dev_free_input_events',
    'syna_dev_set_charger_mode', 'syna_dev_set_display_rotation',
    'syna_dev_set_follow_hand_level', 'syna_dev_set_play_game',
    'syna_dev_set_sensibility_level', 'syna_dev_set_stability_level',
    'syna_dev_set_tp_report_rate', 'syna_dev_set_up_app_fw',
    'syna_tcm_clear_command_processing', 'syna_tcm_get_event_data',
    'syna_tcm_reset', 'syna_tcm_set_dynamic_config', 'syna_tcm_sleep',
    'wait_for_completion_timeout',
), 0)


class Power(Touch):
    functions = ('syna_dev_suspend', 'syna_dev_resume', 'syna_pm_suspend', 'syna_pm_resume')
    services = SERVICES
    extra_sections = (('.rodata', 0x1000000), ('.codetag.alloc_tags', 0x2000000))

    def __init__(self, path):
        super().__init__(path)
        redirect_local_calls(self, path)
        self.uc.mem_map(TASK, 0x50000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK + 0x710, '<Q', 0x12345678)
        for addr, prefix in ((IRQ, 0x342e61b1), (RESET, 0x2b3cba1b)):
            put(self.uc, addr - 4, '<II', prefix, 0xd65f03c0)

    def service(self, uc, pc, size, context):
        a, b, c, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        result = 0
        if pc in (IRQ, RESET):
            self.calls.append(('irq', a, b & 0xffffffff) if pc == IRQ else ('reset_hw', a))
        elif pc not in self.stubs:
            return
        else:
            name = self.stubs[pc]
            if name == '__stack_chk_fail':
                raise ValueError('Stack check failed')
            if name == '_printk':
                pass
            elif name == 'syna_tcm_get_event_data':
                self.calls.append((name, a, c & 0xffffffff))
                self.events += 1
                if self.event_error == self.events:
                    result = -5
                else:
                    put(uc, b, '<B', 16 if self.events > self.event_after else 0)
            elif name == 'wait_for_completion_timeout':
                self.calls.append((name, a, b))
                result = 1
            elif name == 'complete':
                self.calls.append((name, a))
            elif name == 'msleep':
                self.calls.append((name, a & 0xffffffff))
            elif name == 'syna_tcm_set_dynamic_config':
                self.calls.append((name, a, b & 0xffffffff, c & 0xffffffff, d & 0xffffffff))
            elif name in ('syna_tcm_sleep', 'syna_dev_enable_lowpwr_gesture',
                          'syna_dev_set_charger_mode', 'syna_dev_set_display_rotation',
                          'syna_dev_set_follow_hand_level', 'syna_dev_set_play_game',
                          'syna_dev_set_sensibility_level', 'syna_dev_set_stability_level',
                          'syna_dev_set_tp_report_rate'):
                self.calls.append((name, a, b & 0xffffffff, c & 0xffffffff))
                if name in ('syna_tcm_sleep', 'syna_dev_enable_lowpwr_gesture') and self.fail:
                    result = -5
            elif name == 'syna_tcm_reset':
                self.calls.append((name, a, b & 0xffffffff))
            elif name in ('syna_dev_free_input_events', 'syna_tcm_clear_command_processing',
                          'syna_dev_set_up_app_fw', 'syna_dev_enter_normal_sensing'):
                self.calls.append((name, a))
                if name == 'syna_dev_set_up_app_fw':
                    result = -5 if self.fw_fail else 0
            elif name == 'report_ufp_uevent':
                self.calls.append((name, a & 0xffffffff))
            else:
                raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, function, state=1, low=0, asleep=0, irq=0, callback=1, fail=0,
            event_after=0, event_error=0, fw_fail=0):
        uc = self.uc
        self.calls, self.fail = [], fail
        self.events, self.event_after = 0, event_after
        self.event_error, self.fw_fail = event_error, fw_fail
        uc.mem_write(DEV, bytes(0x40000))
        put(uc, DEV + 0x98, '<Q', CTX)
        put(uc, CTX, '<Q', TCM)
        put(uc, CTX + 0x270, '<Q', HW)
        put(uc, TCM + 0x20c, '<I', 37)
        put(uc, HW + 0xb8, '<I', 17 if irq else 0)
        put(uc, HW + 0xbc, '<B', int(bool(irq)))
        put(uc, HW + 0x40, '<Q', IRQ if callback else 0)
        put(uc, HW + 0x188, '<Q', RESET if callback else 0)
        put(uc, CTX + 1404, '<I', state)
        put(uc, CTX + 1408, '<BB', asleep, 0)
        put(uc, CTX + 1456, '<I', low)
        put(uc, CTX + 1368, '<I', 7)
        for reg, val in ((arm.UC_ARM64_REG_X0, DEV), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[function][0], STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Function did not return: ' + function)
        return (signed32(uc.reg_read(arm.UC_ARM64_REG_X0)), self.calls.copy(),
                bytes(uc.mem_read(CTX + 1368, 4)).hex(),
                bytes(uc.mem_read(CTX + 1400, 10)).hex(),
                bytes(uc.mem_read(CTX + 1504, 4)).hex())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    stock, candidate = Power(args.stock), Power(args.candidate)
    cases = [('syna_pm_suspend', {}), ('syna_pm_resume', {})]
    for state, low, asleep, irq, callback, fail in itertools.product(
            (0, 1, 2), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)):
        cases.append(('syna_dev_suspend', dict(state=state, low=low, asleep=asleep,
                                              irq=irq, callback=callback, fail=fail)))
    for state, low, irq, callback in itertools.product((1, 2), (0, 1), (0, 1), (0, 1)):
        cases.append(('syna_dev_resume', dict(state=state, low=low, irq=irq, callback=callback)))
    for after, error, fw_fail in itertools.product((0, 1, 9, 10), (0, 1, 3), (0, 1)):
        cases.append(('syna_dev_resume', dict(state=2, event_after=after,
                                            event_error=error, fw_fail=fw_fail)))
    failures = []
    for name, params in cases:
        def observe(model):
            try:
                return model.run(name, **params)
            except UcError as error:
                pc = model.uc.reg_read(arm.UC_ARM64_REG_PC)
                return ('emulation_error', str(error), bytes(model.uc.mem_read(pc, 4)).hex())
        old, new = observe(stock), observe(candidate)
        if old != new or old[0] == 'emulation_error' or new[0] == 'emulation_error':
            failures.append(dict(function=name, params=params, stock=old, candidate=new))
    report = dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                  candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                  case_count=len(cases), passed=len(cases) - len(failures),
                  match=not failures, device_access=False, failures=failures)
    print(json.dumps(report, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
