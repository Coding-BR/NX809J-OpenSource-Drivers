#!/usr/bin/env python3
"""Compare STM heartbeat paths in local ARM64 emulation with mocked kernel APIs."""
import argparse
import json
import struct

from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                                 UC_ARM64_REG_X3, UC_ARM64_REG_PC, UC_ARM64_REG_LR)
from test_zte_misc_arm64 import Machine, MASK, SCRATCH


class HeartbeatMachine(Machine):
    def __init__(self, path, count, failure):
        self.events = []
        self.sources = []
        self.failure = failure
        self.allocations = self.registrations = 0
        super().__init__(path)
        self.uc.mem_write(self.symbols['nr_devs'], struct.pack('<I', count & 0xffffffff))
        self.get_time = self.stub('fake_get_time')
        self.uc.mem_write(self.get_time - 4, struct.pack('<I', 0xe6401cbd))

    def number(self, addr, size):
        return int.from_bytes(self.uc.mem_read(addr, size), 'little')

    def source_name(self, source):
        return self.string(self.number(source, 8)).decode()

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c, d = (uc.reg_read(r) for r in
                      (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3))
        if name == 'kasprintf':
            assert self.string(b) == b'heartbeat.%d'
            self.allocations += 1
            value = b'heartbeat.%d' % c
            self.events.append(('allocate', value.decode()))
            if self.failure == ('allocate', self.allocations):
                result = 0
            else:
                result = SCRATCH + 0x1000 + self.allocations * 0x40
                uc.mem_write(result, value + b'\0')
        elif name == 'kfree':
            self.events.append(('free', self.string(a).decode()))
            result = 0
        elif name == 'hrtimer_init':
            self.events.append(('timer_init', b, c))
            result = 0
        elif name == 'stm_source_register_device':
            assert a == 0
            self.registrations += 1
            self.events.append(('register', self.source_name(b), self.number(b + 0x14, 4),
                                self.number(b + 0x18, 4),
                                self.number(b + 0x20, 8) == self.symbols['stm_heartbeat_link'],
                                self.number(b + 0x28, 8) == self.symbols['stm_heartbeat_unlink'],
                                self.number(b + 0x58, 8) == self.symbols['stm_heartbeat_hrtimer_handler']))
            if self.failure == ('register', self.registrations):
                result = -5
            else:
                self.sources.append(b)
                result = 0
        elif name == 'stm_source_unregister_device':
            self.events.append(('unregister', self.source_name(a)))
            self.sources.remove(a)
            result = 0
        elif name == 'hrtimer_start_range_ns':
            self.events.append(('start', b, c, d))
            result = 0
        elif name == 'hrtimer_cancel':
            self.events.append(('cancel',))
            result = 0
        elif name == 'stm_source_write':
            self.events.append(('write', self.source_name(a), b, bytes(uc.mem_read(c, d)).decode(), d))
            result = d
        elif name == 'fake_get_time':
            result = 123456789
        elif name == 'hrtimer_forward':
            self.events.append(('forward', b, c))
            result = 1
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, count, failure):
    m = HeartbeatMachine(path, count, failure)
    init = m.call('init_module')
    expected = -22 if count < 0 or count > 32 else (
        (-12 if failure[0] == 'allocate' else -5) if failure else 0)
    assert init == expected, (init, expected)
    calls = [('init', init)]
    if init == 0:
        assert len(m.sources) == count
        assert all(e[4] and e[5] and e[6] for e in m.events if e[0] == 'register')
        if m.sources:
            source = m.sources[0]
            timer = source + 0x30
            calls.append(('link', m.call('stm_heartbeat_link', source)))
            base = SCRATCH + 0x8000
            m.uc.mem_write(timer + 0x30, struct.pack('<Q', base))
            m.uc.mem_write(base + 0x30, struct.pack('<Q', m.get_time))
            calls.append(('tick', m.call('stm_heartbeat_hrtimer_handler', timer)))
            calls.append(('unlink', m.call('stm_heartbeat_unlink', source)))
            assert ('start', 10000000, 0, 0) in m.events
            assert ('forward', 123456789, 10000000) in m.events
            assert ('cancel',) in m.events
            assert calls[-3:] == [('link', 0), ('tick', 1), ('unlink', 0)]
        calls.append(('cleanup', m.call('cleanup_module')))
        assert not m.sources
    elif failure:
        assert not m.sources
    return calls, m.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    cases = {}
    for count, failure in [(0, None), (1, None), (4, None), (32, None),
                           (-1, None), (33, None), (4, ('allocate', 3)), (4, ('register', 3))]:
        old = exercise(args.stock, count, failure)
        new = exercise(args.candidate, count, failure)
        if old != new:
            raise AssertionError((count, failure, old, new))
        cases[f'count_{count}_{failure or "success"}'] = True
    print(json.dumps({'match': True, 'cases': cases, 'physical_test': False}, indent=2))


if __name__ == '__main__':
    main()
