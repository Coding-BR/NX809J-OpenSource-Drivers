#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the configuration reply with modeled state and service failures."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, USER, PARAM, CONFIG, TASK, TEXT, BSS, arm


class ConfigReply(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as f:
            symbols = ELFFile(f).get_section_by_name('.symtab')
            names = ('qword_31658', 'qword_31660', 'qword_31698', 'qword_31700', 'qword_31708')
            if symbols.get_symbol_by_name(names[0]):
                self.globals = {n: BSS + symbols.get_symbol_by_name(n)[0]['st_value'] for n in names}
            else:
                self.globals = dict(zip(names, (BSS+0x7c8, BSS+0x7d0, BSS+0x808,
                                                BSS+0x870, BSS+0x878)))
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.configure, begin=start, end=start)

    def configure(self, uc, pc, size, ctx):
        g = self.globals
        uc.mem_write(USER, struct.pack('<IIQ', self.length, 32, PARAM))
        uc.mem_write(SYN+0x582, bytes([self.connected]))
        uc.mem_write(SYN+0x57c, struct.pack('<I', self.power))
        uc.mem_write(TCM+0x80, bytes([self.protocol]))
        uc.mem_write(TCM+0x37a, bytes([self.predict]))
        uc.mem_write(CONFIG, b'\xa5'*64)
        uc.mem_write(PARAM, b'\x5a'*64)
        uc.mem_write(g['qword_31658'], struct.pack('<Q', CONFIG if self.capacity else 0))
        uc.mem_write(g['qword_31660'], struct.pack('<Q', self.capacity | (0x1234 << 32)))
        uc.mem_write(g['qword_31700'], struct.pack('<Q', self.flags))
        uc.mem_write(g['qword_31708'], struct.pack('<Q', self.limit))
        self.requests = 0

    def helper(self, uc, pc, size, name):
        if name != 'syna_request_managed_device':
            return super().helper(uc, pc, size, name)
        self.requests += 1
        self.calls.append(('device', self.requests))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0 if self.requests == self.fail_device else TASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == 'devm_kmalloc':
            self.calls.append(('alloc', y))
            result = 0 if self.fail_alloc else CONFIG
        elif name == 'devm_kfree':
            self.calls.append(('free', y == CONFIG))
            result = 0
        elif name in ('__arch_copy_to_user', 'raw_copy_to_user') and x == PARAM:
            self.calls.append(('copy_reply', n))
            result = 1 if self.fail_copy else 0
            uc.mem_write(x, bytes(uc.mem_read(y, n-result)))
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def check(self, length, capacity, connected, power, protocol, predict, flags, limit,
              fail_device, fail_alloc, fail_copy):
        self.length, self.capacity, self.connected, self.power = length, capacity, connected, power
        self.protocol, self.predict, self.flags, self.limit = protocol, predict, flags, limit
        self.fail_device, self.fail_alloc, self.fail_copy = fail_device, fail_alloc, fail_copy
        out = self.run(34, 0, True, 0, 0, (0, 0), (0x12345678, 0x87654321))
        return out, bytes(self.uc.mem_read(CONFIG, 64)), bytes(self.uc.mem_read(PARAM, 64)), \
            bytes(self.uc.mem_read(self.globals['qword_31660'], 8)), \
            bool(int.from_bytes(self.uc.mem_read(self.globals['qword_31658'], 8), 'little'))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    old, new = (ConfigReply(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((19, 20, 32), (0, 20, 32), (0, 1, 8), (0, 3),
                                  (0, 4), (0, 1), (0, 0x123456789abcdef0), (0, 0x3fc),
                                  (0, 1, 2), (False, True), (False, True)):
        x, y = old.check(*case), new.check(*case)
        if x != y:
            raise AssertionError((case, x[0][:2], y[0][:2], [i for i in range(1, 5) if x[i] != y[i]]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Configuration reply, allocation and copy failures modeled.'), indent=2))


if __name__ == '__main__':
    main()
