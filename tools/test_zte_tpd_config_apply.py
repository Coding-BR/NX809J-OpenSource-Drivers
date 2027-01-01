#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare configuration application with modeled callbacks and buffer failures."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_config_reply import ConfigReply
from test_zte_tpd_ioctls import SYN, TCM, USER, PARAM, CONFIG, TEXT, TASK, arm


class Apply(ConfigReply):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as f:
            symbols = ELFFile(f).get_section_by_name('.symtab')
            for sym in symbols.get_symbol_by_name('syna_tcm_enable_predict_reading') or []:
                address = TEXT + sym['st_value']
                self.uc.hook_add(UC_HOOK_CODE, self.predict_call, begin=address, end=address)

    def predict_call(self, uc, pc, size, ctx):
        tcm = uc.reg_read(arm.UC_ARM64_REG_X0)
        enabled = uc.reg_read(arm.UC_ARM64_REG_X1) & 1
        assert tcm == TCM
        self.calls.append(('predict', enabled))
        uc.mem_write(TCM + 0x37a, bytes([enabled]))
        uc.mem_write(TCM + 0x37c, bytes(4))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def configure(self, uc, pc, size, ctx):
        g = self.globals
        uc.mem_write(USER, struct.pack('<IIQ', self.length, 20, PARAM))
        uc.mem_write(SYN+0x582, bytes([self.connected]))
        uc.mem_write(TCM+0x37a, bytes([self.predict]))
        uc.mem_write(TCM+0x37c, struct.pack('<I', 99))
        uc.mem_write(CONFIG, b'\xa5'*64)
        payload = bytearray(20)
        struct.pack_into('<HH', payload, 2, *self.sizes)
        struct.pack_into('<H', payload, 8, self.flags)
        payload[10] = self.limit_byte
        uc.mem_write(PARAM, bytes(payload)+b'\x5a'*44)
        uc.mem_write(g['qword_31658'], struct.pack('<Q', CONFIG if self.capacity else 0))
        uc.mem_write(g['qword_31660'], struct.pack('<Q', self.capacity))
        uc.mem_write(g['qword_31700'], struct.pack('<Q', 0x1122334455667788))
        uc.mem_write(g['qword_31708'], struct.pack('<Q', 0x1234567800000020))
        self.requests = 0

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name in ('__arch_copy_from_user', 'raw_copy_from_user') and y == PARAM and self.fail_copy:
            self.calls.append(('copy_payload_failed', n))
            if n > 1:
                uc.mem_write(x, bytes(uc.mem_read(y, n-1)))
            uc.reg_write(arm.UC_ARM64_REG_X0, 1)
        else:
            super().service(uc, pc, size, ctx)

    def check(self, connected, sizes, initial, flags, limit_byte, predict, result,
              capacity, fail_device, fail_alloc, fail_copy, length=20):
        self.connected, self.sizes, self.flags, self.limit_byte = connected, sizes, flags, limit_byte
        self.predict, self.capacity = predict, capacity
        self.fail_device, self.fail_alloc, self.fail_copy = fail_device, fail_alloc, fail_copy
        self.length = length
        out = self.run(33, 0, True, result, 0, (0, 0), initial)
        return (out, bytes(self.uc.mem_read(CONFIG, 64)), bytes(self.uc.mem_read(TCM+0x37a, 6)),
                *(bytes(self.uc.mem_read(self.globals[n], 8)) for n in ('qword_31660', 'qword_31700', 'qword_31708')))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    old, new = (Apply(path) for path in (a.stock, a.candidate))
    normal = ((c, sizes, init, flags, limit, predict, result, 20, 0, False, False, 20)
              for c, sizes, init, flags, limit, predict, result in itertools.product(
                  (0, 1, 2), ((0, 0), (0, 8), (8, 0), (8, 16), (16, 8), (8, 8), (32, 64)),
                  ((8, 16), (32, 64)), (0, 1, 0x123, 0x301), (0, 3), (0, 1), (0, -5)))
    failures = ((1, (8, 16), (32, 64), 0x301, 3, 0, 0, cap, dev, alloc, copy, length)
                for cap, dev, alloc, copy, length in itertools.product(
                    (0, 20), (0, 1, 2), (False, True), (False, True), (19, 20, 32)))
    count = 0
    for case in itertools.chain(normal, failures):
        x, y = (m.check(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[0][:2], y[0][:2], [i for i in range(1, 6) if x[i] != y[i]]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Configuration application, callbacks and buffer failures modeled.'), indent=2))


if __name__ == '__main__':
    main()
