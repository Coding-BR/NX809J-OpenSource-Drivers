#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the ARM64 battery observer against a model of the NX809J state transitions."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, DEVICE, STUB, STOP

HW, CORE, PSY, DESC, NAME, QUEUE, TASK = (0xb00000 + i * 4096 for i in range(7))
WORK, NOTIFY = DEVICE + 0x620, DEVICE + 0x690
FLAG, LAST = 'syna_usb_detect_flag', 'syna_work_charger_detect_work_status'


def require(condition, context):
    if not condition:
        raise ValueError(context)


class Charger(Touch):
    functions = ('syna_charger_start', 'syna_charger_stop', 'syna_charger_notify_call',
                 'syna_work_charger_detect_work')
    services = {'__stack_chk_fail', 'power_supply_get_by_name', 'power_supply_get_property', 'power_supply_put',
                'syna_dev_set_charger_mode', 'alloc_workqueue', 'power_supply_reg_notifier',
                'power_supply_unreg_notifier', 'cancel_delayed_work_sync', 'destroy_workqueue',
                'init_timer_key', 'delayed_work_timer_fn', 'queue_delayed_work_on', 'strcmp'}
    extra_data = (FLAG, LAST)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(HW, 7 * 4096)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x13579bdf))
        for addr, value in ((DEVICE, CORE), (DEVICE + 0x270, HW), (PSY, DESC), (DESC, NAME)):
            self.uc.mem_write(addr, struct.pack('<Q', value))
        self.uc.mem_write(CORE + 0x20c, struct.pack('<I', 83))
        self.status = 0
        self.failure = None

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        self.calls.append(name)
        value = 0
        if name == 'power_supply_get_by_name':
            require(uc.mem_read(x, 8) == b'battery\0', name)
            value = 0 if self.status == 'missing' else PSY
        elif name == 'power_supply_get_property':
            require(x == PSY and y == 0 and STACK <= z < STACK + 0x4000, name)
            if self.status == 'error':
                value = -5
            else:
                uc.mem_write(z, struct.pack('<I', self.status))
        elif name == 'power_supply_put':
            require(x == PSY, name)
        elif name == 'syna_dev_set_charger_mode':
            self.calls[-1] = (name, x, y, z)
        elif name == 'alloc_workqueue':
            value = 0 if self.failure == 'allocate' else QUEUE
        elif name in ('power_supply_reg_notifier', 'power_supply_unreg_notifier'):
            require(x == NOTIFY, name)
            value = -12 if self.failure == 'register' else 0
        elif name == 'destroy_workqueue':
            require(x == QUEUE, name)
        elif name == 'cancel_delayed_work_sync':
            require(x == WORK, name)
        elif name == 'strcmp':
            value = int(uc.mem_read(x, 32).split(b'\0')[0] != uc.mem_read(y, 32).split(b'\0')[0])
        elif name == 'queue_delayed_work_on':
            require(y == QUEUE and z == WORK and d == 125, (name, x, y, z, d))
        elif name != 'init_timer_key':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, value & 0xffffffffffffffff)

    def call(self, function, *args):
        self.calls.clear()
        for i, arg in enumerate(args):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, arg)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.fn[function][0], STOP, count=500)
        require(self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, function)
        return self.calls.copy()

    def state_cases(self):
        count = 0
        statuses = [0, 1, 2, 3, 4, 'missing', 'error']
        for status, last, mode, irq, enabled in itertools.product(statuses, range(2), range(3), range(2), range(2)):
            self.status = status
            self.uc.mem_write(self.symbols[LAST], bytes([last]))
            self.uc.mem_write(self.symbols[FLAG], bytes([status not in (1, 4)]))
            self.uc.mem_write(HW + 0xb8, struct.pack('<IB', irq, enabled))
            self.uc.mem_write(DEVICE + 0x57c, struct.pack('<I', mode))
            expected = ['power_supply_get_by_name']
            if status != 'missing':
                expected.extend(['power_supply_get_property', 'power_supply_put'])
            plugged = int(status in (1, 4))
            if mode == 1 and plugged != last:
                expected.append(('syna_dev_set_charger_mode', DEVICE, plugged, 0 if irq and enabled else 83))
            actual = self.call('syna_work_charger_detect_work', WORK)
            require(expected == actual, (status, last, mode, irq, enabled, expected, actual))
            require(all(self.uc.mem_read(self.symbols[n], 1)[0] == plugged for n in (FLAG, LAST)), 'state flags')
            count += 1
        return count

    def lifetime_cases(self):
        self.status = 4
        start, stop = 'syna_charger_start', 'syna_charger_stop'
        self.failure = 'allocate'
        require(self.call(start, DEVICE) == ['alloc_workqueue'], 'allocation failure')
        self.failure = 'register'
        init = ['alloc_workqueue', 'power_supply_get_by_name', 'power_supply_get_property',
                'power_supply_put', 'init_timer_key', 'power_supply_reg_notifier']
        require(self.call(start, DEVICE) == init + ['destroy_workqueue'], 'registration failure')
        self.failure = None
        require(self.call(start, DEVICE) == init and self.uc.mem_read(self.symbols[FLAG], 1)[0] == 1, 'start')
        require(not self.call(start, DEVICE), 'duplicate start')
        for event, source in itertools.product((0, 1), ('usb', 'ac', 'battery', 'acme')):
            self.uc.mem_write(NAME, source.encode() + b'\0')
            calls = self.call('syna_charger_notify_call', NOTIFY, event, PSY)
            require(('queue_delayed_work_on' in calls) == (event == 0 and source in ('usb', 'ac')), source)
        require(self.call(stop, DEVICE) == ['power_supply_unreg_notifier', 'cancel_delayed_work_sync',
                                            'destroy_workqueue'], 'stop')
        require(not self.call(stop, DEVICE), 'duplicate stop')
        return 14


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('stock', 'candidate'):
        parser.add_argument('--' + key, required=True, type=Path)
    args = parser.parse_args()
    model = Charger(args.candidate)
    states = model.state_cases()
    lifecycle = model.lifetime_cases()
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          scope='Candidate ARM64 only. State oracle derived from the stock worker. Lifecycle checks are local requirements.',
                          case_count=states+lifecycle, passed=states+lifecycle, match=True, state_transitions=states,
                          lifecycle_and_notifications=lifecycle, device_access=False), indent=2))


if __name__ == '__main__':
    main()
