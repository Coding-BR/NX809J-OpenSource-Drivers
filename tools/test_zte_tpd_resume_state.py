#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare resume state transitions using ARM64 emulation and mocked services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import arm64_const as arm
from test_zte_tpd_power import Power, DEV, CTX, HW, TCM, IRQ, RESET
from test_zte_tpd_gestures import BSS, DATA, TEXT, STACK, STOP
from test_zte_tpd_dev_probe import put, signed32

BASES = {'.bss': BSS, '.data': DATA, '.text': TEXT}


class Resume(Power):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            syms = elf.get_section_by_name('.symtab')
            self.globals = {}
            for name in ('ufp_tp_ops', 'large_area_uevent_count', 'syna_usb_detect_flag'):
                sym, = syms.get_symbol_by_name(name)
                section = elf.get_section(sym['st_shndx']).name
                self.globals[name] = BASES[section] + sym['st_value']

    def service(self, uc, pc, size, context):
        if pc == IRQ:
            super().service(uc, pc, size, context)
            enabled = uc.reg_read(arm.UC_ARM64_REG_X1) & 1
            put(uc, HW + 0xbc, '<B', enabled)
            return
        name = self.stubs.get(pc)
        if name == 'wait_for_completion_timeout':
            ptr = uc.reg_read(arm.UC_ARM64_REG_X0)
            delay = uc.reg_read(arm.UC_ARM64_REG_X1)
            self.calls.append((name, ptr == self.globals['ufp_tp_ops'] + 0x80, delay))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.wait_result)
            return
        super().service(uc, pc, size, context)
        if name == self.fail_service:
            uc.reg_write(arm.UC_ARM64_REG_X0, 0xfffffffb)

    def run_case(self, case):
        uc = self.uc
        self.calls = []
        self.events = 0
        self.event_after = case['event_after']
        self.event_error = case['event_error']
        self.fw_fail = False
        self.fail = False
        self.fail_service = case['fail_service']
        self.wait_result = case['wait']
        uc.mem_write(DEV, bytes(0x40000))
        put(uc, DEV + 0x98, '<Q', CTX if case['present'] else 0)
        put(uc, CTX, '<Q', TCM)
        put(uc, CTX + 0x270, '<Q', HW)
        put(uc, TCM + 0x20c, '<I', 37)
        put(uc, HW + 0xb8, '<I', 17 if case['irq_id'] else 0)
        put(uc, HW + 0xbc, '<B', case['irq_enabled'])
        put(uc, HW + 0x40, '<Q', IRQ if case['irq_cb'] else 0)
        put(uc, HW + 0x188, '<Q', RESET if case['reset_cb'] else 0)
        put(uc, CTX + 0x57c, '<I', case['state'])
        put(uc, CTX + 0x580, '<BB', 1, case['low'])
        put(uc, CTX + 0x5d4, '<I', case['gesture'])
        put(uc, CTX + 0x5dc, '<I', case['game'])
        for off, value in ((0x5e8, 91), (0x5ec, 92), (0x5f0, 93), (0x5f4, 94),
                           (0x5f8, 31), (0x5fc, 32), (0x600, 33), (0x604, 34),
                           (0x608, 35), (0x60c, 36)):
            put(uc, CTX + off, '<I', value)
        ufp = self.globals['ufp_tp_ops']
        put(uc, ufp + 0xa0, '<BBB', case['pending'], case['pending2'], 7)
        put(uc, self.globals['large_area_uevent_count'], '<I', 29)
        put(uc, self.globals['syna_usb_detect_flag'], '<B', case['usb'])
        for reg, val in ((arm.UC_ARM64_REG_X0, DEV), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn['syna_dev_resume'][0], STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Resume did not return')
        return (signed32(uc.reg_read(arm.UC_ARM64_REG_X0)), self.calls.copy(),
                bytes(uc.mem_read(CTX + 0x57c, 6)).hex(),
                bytes(uc.mem_read(CTX + 0x5e8, 0x28)).hex(),
                bytes(uc.mem_read(ufp + 0xa0, 3)).hex(),
                bytes(uc.mem_read(self.globals['large_area_uevent_count'], 4)).hex())


def cases():
    base = dict(present=1, state=2, low=0, gesture=0, game=0, pending=0, pending2=0,
                usb=0, irq_id=1, irq_enabled=0, irq_cb=1, reset_cb=1,
                event_after=0, event_error=0, fail_service='', wait=1)
    yield dict(base, present=0)
    for state, low, gesture, pending, pending2, game, usb in itertools.product(
            (1, 2), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1), (0, 1)):
        yield dict(base, state=state, low=low, gesture=gesture, pending=pending,
                   pending2=pending2, game=game, usb=usb)
    for irq_id, enabled, irq_cb, reset_cb, after, error in itertools.product(
            (0, 1), (0, 1), (0, 1), (0, 1), (0, 1, 9, 10), (0, 1, 3)):
        yield dict(base, irq_id=irq_id, irq_enabled=enabled, irq_cb=irq_cb,
                   reset_cb=reset_cb, event_after=after, event_error=error, low=1)
    for failure, game, gesture, wait in itertools.product(
            ('syna_dev_enter_normal_sensing', 'syna_tcm_reset', 'syna_dev_set_up_app_fw',
             'syna_tcm_set_dynamic_config', 'syna_dev_set_charger_mode',
             'syna_dev_set_display_rotation', 'syna_dev_set_play_game',
             'syna_dev_set_tp_report_rate', 'syna_dev_set_sensibility_level',
             'syna_dev_set_follow_hand_level', 'syna_dev_set_stability_level'),
            (0, 1), (0, 1), (0, 1)):
        yield dict(base, fail_service=failure, game=game, gesture=gesture,
                   pending=1, pending2=1, usb=1, reset_cb=0, wait=wait)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--output', type=Path)
    a = p.parse_args()
    stock, candidate = Resume(a.stock), Resume(a.candidate)
    count, failures = 0, []
    for case in cases():
        old, new = stock.run_case(case), candidate.run_case(case)
        count += 1
        if old != new and len(failures) < 10:
            failures.append(dict(case=case, stock=old, candidate=new))
    report = dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                  candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                  case_count=count, passed=count if not failures else None, device_access=False,
                  match=not failures, first_differences=failures,
                  scope='Resume calls, selected state and return values with mocked services. '
                        'Logs and physical hardware are excluded.')
    result = json.dumps(report, indent=2) + '\n'
    if a.output:
        a.output.write_text(result)
    else:
        print(result, end='')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
