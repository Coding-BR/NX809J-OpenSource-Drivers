#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare character-device opening with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, TEXT, BSS, STACK, STOP, arm

MEM = 0xb00000
PLATFORM, STATE, TCM, NODES = (MEM + i * 0x1000 for i in range(1, 5))


class Open(Touch):
    functions = ('syna_cdev_open', 'syna_cdev_release')
    extra_data = ('g_cdev_data',)
    services = dict.fromkeys(('_printk', 'mutex_lock', 'mutex_unlock', 'kfree',
                              '__list_del_entry_valid_or_report',
                              'syna_tcm_clear_data_duplicator'), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM, 0x10000)
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            if symbols.get_symbol_by_name('qword_316A0'):
                self.globals = {n: BSS + symbols.get_symbol_by_name(n)[0]['st_value']
                                for n in ('qword_316A0', 'qword_316D0', 'qword_31700',
                                          'qword_31708', 'qword_31710')}
            else:
                self.globals = dict(zip(('qword_316A0', 'qword_316D0', 'qword_31700',
                                         'qword_31708', 'qword_31710'),
                                        (BSS+0x810, BSS+0x840, BSS+0x870,
                                         BSS+0x878, BSS+0x880)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = uc.reg_read(arm.UC_ARM64_REG_X0)
        result = 0
        if name in ('mutex_lock', 'mutex_unlock'):
            locks = (self.globals['qword_316A0'], self.globals['qword_316D0'])
            self.calls.append((name, locks.index(x)))
        elif name == 'kfree':
            self.calls.append((name, x - NODES))
        elif name == 'syna_tcm_clear_data_duplicator':
            assert x == TCM
            self.calls.append((name,))
        elif name == '__list_del_entry_valid_or_report':
            result = 1
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, opened, count, reported, write_size, read_size, saved, operation='open'):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(self.symbols['g_cdev_data'], struct.pack('<Q', PLATFORM))
        uc.mem_write(PLATFORM + 0xa8, struct.pack('<Q', STATE))
        uc.mem_write(STATE, struct.pack('<Q', TCM))
        uc.mem_write(STATE + 0x384, struct.pack('<I', opened))
        uc.mem_write(STATE + 0x4f0, struct.pack('<I', reported))
        uc.mem_write(STATE + 0x584, b'\x01')
        uc.mem_write(TCM + 0x38, struct.pack('<II', write_size, read_size))
        uc.mem_write(TCM + 0x37a, b'\x01')
        for name in ('qword_31700', 'qword_31708', 'qword_31710'):
            uc.mem_write(self.globals[name], struct.pack('<Q', saved))
        head = STATE + 0x4f8
        nodes = [NODES + i * 0x40 for i in range(count)]
        chain = [head, *nodes]
        for i, address in enumerate(chain):
            uc.mem_write(address, struct.pack('<QQ', chain[(i+1) % len(chain)], chain[i-1]))
        for node in nodes:
            uc.mem_write(node+16, struct.pack('<Q', node+32))
        self.calls = []
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_cdev_' + operation][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Open did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy(),
                bytes(uc.mem_read(STATE + 0x384, 4)),
                bytes(uc.mem_read(STATE + 0x4f0, 24)),
                bytes(uc.mem_read(STATE + 0x584, 1)),
                bytes(uc.mem_read(TCM + 0x37a, 1)),
                bytes(uc.mem_read(TCM + 0x38, 8)),
                [bytes(uc.mem_read(n, 24)) for n in nodes],
                [bytes(uc.mem_read(self.globals[n], 8))
                 for n in ('qword_31700', 'qword_31708', 'qword_31710')])

    def invalid(self, missing, operation):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(self.symbols['g_cdev_data'], struct.pack('<Q', 0 if missing == 0 else PLATFORM))
        uc.mem_write(PLATFORM + 0xa8, struct.pack('<Q', STATE if missing == 2 else 0))
        self.calls = []
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_cdev_' + operation][0], STOP, count=10000)
        return (uc.reg_read(arm.UC_ARM64_REG_PC) == STOP and
                uc.reg_read(arm.UC_ARM64_REG_X0) == (0xffffffed if operation == 'open' else 0)
                and not self.calls)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--operation', choices=('open', 'release'), default='open')
    a = p.parse_args()
    stock, candidate = Open(a.stock), Open(a.candidate)
    failures, count = [], 0
    for case in itertools.product((0, 1, 3, 0xffffffff), range(5), (0, 1, 4, 0xffffffff),
                                  (0, 64, 0xffffffff), (0, 128, 0xffffffff),
                                  (0, 0x12345678abcdef01)):
        count += 1
        old, new = stock.run(*case, a.operation), candidate.run(*case, a.operation)
        if old != new:
            failures.append(list(case))
    guards = [candidate.invalid(missing, a.operation) for missing in range(3)]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:10], invalid_input_guards_passed=sum(guards),
                          invalid_input_guard_cases=len(guards), device_access=False,
                          scope='Character-device ' + a.operation + ', queue cleanup, saved limits and lock ordering'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
