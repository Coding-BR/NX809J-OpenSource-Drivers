#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame consumption with modeled copies, frees and IRQ callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import TEXT
from test_zte_tpd_ioctls import Ioctl, TASK, SYN, HW, USER, PARAM, BSS, arm

NODE = TASK + 0xa000
DATA = TASK + 0xb000


class Consume(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as f:
            symbols = ELFFile(f).get_section_by_name('.symtab')
            found = symbols.get_symbol_by_name('qword_31708')
            self.limit_addr = BSS + found[0]['st_value'] if found else BSS + 0x878
            for sym in symbols.get_symbol_by_name('list_del') or []:
                address = TEXT + sym['st_value']
                self.uc.hook_add(UC_HOOK_CODE, self.list_del, begin=address, end=address)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.configure, begin=start, end=start)

    def list_del(self, uc, pc, size, ctx):
        # Model the out-of-line kernel list helper for valid queue entries.
        node = uc.reg_read(arm.UC_ARM64_REG_X0)
        nxt, prev = struct.unpack('<QQ', uc.mem_read(node, 16))
        assert struct.unpack('<Q', uc.mem_read(prev, 8))[0] == node
        assert struct.unpack('<Q', uc.mem_read(nxt+8, 8))[0] == node
        uc.mem_write(nxt+8, struct.pack('<Q', prev))
        uc.mem_write(prev, struct.pack('<Q', nxt))
        uc.mem_write(node, struct.pack('<QQ', 0xdead000000000100, 0xdead000000000122))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def configure(self, uc, pc, size, ctx):
        head = SYN + 0x4f8
        nodes = [NODE + i * 0x40 for i in range(self.nodes)]
        chain = [head, *nodes]
        for i, addr in enumerate(chain):
            uc.mem_write(addr, struct.pack('<QQ', chain[(i+1) % len(chain)], chain[i-1]))
        for i, addr in enumerate(nodes):
            uc.mem_write(addr+16, struct.pack('<QII', DATA+i*0x40, self.size, 0))
            uc.mem_write(DATA+i*0x40, bytes(range(32)))
        uc.mem_write(SYN+0x4f0, struct.pack('<I', self.count))
        uc.mem_write(HW+0xbc, bytes([self.irq]))
        uc.mem_write(self.limit_addr, struct.pack('<Q', self.limit))
        uc.mem_write(USER, struct.pack('<IIQ', self.capacity, self.capacity, PARAM))
        uc.mem_write(PARAM, bytes(32))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == 'kfree':
            self.calls.append(('free', 'node' if x == NODE else 'data' if x == DATA else hex(x)))
            result = 0
        elif name in ('__arch_copy_to_user', 'raw_copy_to_user') and x == PARAM:
            self.calls.append(('frame_copy', n))
            result = min(n, self.remainder)
            if n > result:
                uc.mem_write(x, bytes(uc.mem_read(y, n-result)))
        elif name in ('__list_del_entry_valid_or_report', '_list_del_entry_valid_or_report'):
            result = 1
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def check(self, nodes, count, size, capacity, irq, present, limit, remainder):
        self.nodes, self.count, self.size, self.capacity = nodes, count, size, capacity
        self.irq, self.limit, self.remainder = irq, limit, remainder
        out = self.run(21, 0, present, 0, 0, (0, 0), (8, 16))
        return out, bytes(self.uc.mem_read(SYN+0x4f0, 24)), bytes(self.uc.mem_read(NODE, 0x80))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (Consume(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((1, 2), (0, 1, 2), (0, 1, 4, 8), (0, 4, 8),
                                  (0, 1, 2), (False, True), (0, 2, 3), (0, 1)):
        x, y = (m.check(*case) for m in (stock, candidate))
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Frame consumption with modeled copies, list operations and IRQ callbacks.'), indent=2))


if __name__ == '__main__':
    main()
