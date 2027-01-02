#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare shared send-buffer allocation, reuse and cleanup."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_send_response import ReplyIoctl
from test_zte_tpd_ioctls import CONFIG, TASK, BSS, USER, PARAM, arm


class BufferSend(ReplyIoctl):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as f:
            symbols = ELFFile(f).get_section_by_name('.symtab')
            names = ('qword_31658', 'qword_31660', 'qword_31698')
            if symbols.get_symbol_by_name(names[0]):
                self.globals = {n: BSS + symbols.get_symbol_by_name(n)[0]['st_value'] for n in names}
            else:
                self.globals = dict(zip(names, (BSS+0x7c8, BSS+0x7d0, BSS+0x808)))

    def setup(self, uc, pc, size, ctx):
        super().setup(uc, pc, size, ctx)
        uc.mem_write(USER, struct.pack('<IIQ', self.capacity, self.capacity, PARAM))
        uc.mem_write(self.globals['qword_31658'], struct.pack('<Q', CONFIG if self.initial_capacity else 0))
        uc.mem_write(self.globals['qword_31660'], struct.pack('<Q', self.initial_capacity | (0x1234 << 32)))
        uc.mem_write(self.globals['qword_31698'], bytes([self.depth]))
        self.requests = 0

    def helper(self, uc, pc, size, name):
        if name != 'syna_request_managed_device':
            return super().helper(uc, pc, size, name)
        self.requests += 1
        self.calls.append(('device', self.requests))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0 if self.requests == self.fail_device else TASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) == 'devm_kmalloc':
            length = uc.reg_read(arm.UC_ARM64_REG_X1)
            self.calls.append(('alloc', length))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0 if self.fail_alloc else CONFIG)
        else:
            super().service(uc, pc, size, ctx)

    def check_buffer(self, capacity, prefix, request_size, device, alloc, depth):
        self.capacity, self.prefix, self.declared = request_size, prefix, 0
        self.length, self.reply_capacity, self.has_data = 1, 1, True
        self.code, self.command_result = 1, 0
        self.initial_capacity = capacity
        self.fail_device, self.fail_alloc, self.depth = device, alloc, depth
        out = self.run(22, 0, True, 0, 1, (0, 0), (8, 16))
        return out, bytes(self.uc.mem_read(CONFIG, 64)), \
            *(bytes(self.uc.mem_read(self.globals[n], 8)) for n in self.globals)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    old, new = (BufferSend(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 5, 8, 32), (0, 2, 3), (5, 8, 16),
                                  (0, 1, 2, 3), (False, True), (0, 1, 255)):
        x, y = (m.check_buffer(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[0][:2], y[0][:2], [i for i in range(1, len(x)) if x[i] != y[i]]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Send-buffer allocation, reuse and cleanup with modeled services.'), indent=2))


if __name__ == '__main__':
    main()
