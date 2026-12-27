#!/usr/bin/env python3
"""Compare stock and candidate STM ftrace paths in local ARM64 emulation."""
import argparse
import json

from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                                 UC_ARM64_REG_X3, UC_ARM64_REG_PC, UC_ARM64_REG_LR,
                                 UC_ARM64_REG_SP_EL0)
from test_zte_misc_arm64 import Machine, MASK


class FtraceMachine(Machine):
    def __init__(self, path, mask, cpu, failure):
        self.mask, self.cpu, self.failure = mask, cpu, failure
        self.events = []
        self.source = self.export = None
        super().__init__(path)
        self.uc.mem_write(self.external['__cpu_possible_mask'], mask.to_bytes(8, 'little'))
        task = self.uc.reg_read(UC_ARM64_REG_SP_EL0)
        self.uc.mem_write(task + 0x28, cpu.to_bytes(4, 'little'))

    def number(self, addr, size):
        return int.from_bytes(self.uc.mem_read(addr, size), 'little')

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c, d = (uc.reg_read(r) for r in
                      (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3))
        if name == '__sw_hweight64':
            result = a.bit_count()
        elif name == 'stm_source_register_device':
            assert a == 0
            self.source = b
            self.events.append(('source_register', self.string(self.number(b, 8)).decode(),
                                self.number(b + 0x14, 4), self.number(b + 0x18, 4),
                                self.number(b + 0x20, 8) == self.symbols['stm_ftrace_link'],
                                self.number(b + 0x28, 8) == self.symbols['stm_ftrace_unlink']))
            result = -12 if self.failure == 'source' else 0
        elif name == 'register_ftrace_export':
            self.export = a
            self.events.append(('export_register', self.number(a + 8, 8) ==
                                self.symbols['stm_ftrace_write'], self.number(a + 16, 4)))
            result = -22 if self.failure == 'export' else 0
        elif name == 'stm_source_write':
            assert a == self.source
            self.events.append(('write', b, bytes(uc.mem_read(c, d)).decode(), d))
            result = d
        elif name == 'unregister_ftrace_export':
            assert a == self.export
            self.events.append(('export_unregister',))
            result = 0
        elif name == 'stm_source_unregister_device':
            assert a == self.source
            self.events.append(('source_unregister',))
            result = 0
        elif name == '_printk':
            self.events.append(('log', self.string(a).decode()))
            result = 0
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, mask, cpu, failure):
    m = FtraceMachine(path, mask, cpu, failure)
    init = m.call('init_module')
    if failure == 'source':
        assert init == -12
        return init, m.events
    assert init == 0
    link = m.call('stm_ftrace_link', m.source)
    if failure == 'export':
        assert link == -22
        m.call('cleanup_module')
        return init, link, m.events
    assert link == 0
    buf = m.put(0x100, b'trace data')
    m.call('stm_ftrace_write', m.export, buf, 10)
    m.call('stm_ftrace_unlink', m.source)
    m.call('cleanup_module')
    return init, link, m.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    cases = {}
    for mask, cpu, failure in [(1, 0, None), (7, 2, None), (255, 7, None),
                               (15, 1, 'source'), (15, 1, 'export')]:
        old = exercise(args.stock, mask, cpu, failure)
        new = exercise(args.candidate, mask, cpu, failure)
        assert old == new, (old, new)
        cases[f'mask_{mask}_cpu_{cpu}_{failure or "success"}'] = True
    print(json.dumps({'match': True, 'cases': cases, 'physical_test': False}, indent=2))


if __name__ == '__main__':
    main()
