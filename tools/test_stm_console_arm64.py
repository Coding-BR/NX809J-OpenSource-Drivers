#!/usr/bin/env python3
"""Compare stock and candidate STM console paths in local ARM64 emulation."""
import argparse
import json

from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                                 UC_ARM64_REG_X3, UC_ARM64_REG_PC, UC_ARM64_REG_LR)
from test_zte_misc_arm64 import Machine, MASK, SCRATCH


class ConsoleMachine(Machine):
    def __init__(self, path, fail=False):
        self.fail = fail
        self.events = []
        self.source = None
        self.console = None
        super().__init__(path)

    def number(self, addr, size):
        return int.from_bytes(self.uc.mem_read(addr, size), 'little')

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c, d = (uc.reg_read(r) for r in
                      (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3))
        if name == 'stm_source_register_device':
            assert a == 0
            self.source = b
            self.events.append(('source_register', self.string(self.number(b, 8)).decode(),
                                self.number(b + 8, 4), self.number(b + 12, 4),
                                self.number(b + 16, 8) == self.symbols['stm_console_link'],
                                self.number(b + 24, 8) == self.symbols['stm_console_unlink']))
            result = -12 if self.fail else 0
        elif name == 'register_console':
            self.console = a
            self.events.append(('console_register', self.string(a).decode(),
                                self.number(a + 16, 8) == self.symbols['stm_console_write'],
                                self.number(a + 0x48, 2)))
            result = 0
        elif name == 'stm_source_write':
            assert a == self.source and b == 0
            self.events.append(('write', bytes(uc.mem_read(c, d)).decode(), d))
            result = d
        elif name == 'unregister_console':
            assert a == self.console
            self.events.append(('console_unregister',))
            result = 0
        elif name == 'stm_source_unregister_device':
            assert a == self.source
            self.events.append(('source_unregister',))
            result = 0
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, fail):
    m = ConsoleMachine(path, fail)
    result = m.call('init_module')
    if not fail:
        assert result == 0
        assert m.call('stm_console_link', m.source) == 0
        buf = m.put(0x100, b'kernel test\n')
        m.call('stm_console_write', m.console, buf, 12)
        m.call('stm_console_unlink', m.source)
        m.call('cleanup_module')
    else:
        assert result == -12
    return result, m.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    results = {}
    for fail in (False, True):
        old, new = exercise(args.stock, fail), exercise(args.candidate, fail)
        assert old == new, (old, new)
        results['registration_failure' if fail else 'link_write_unlink_exit'] = True
    print(json.dumps({'match': True, 'cases': results, 'physical_test': False}, indent=2))


if __name__ == '__main__':
    main()
