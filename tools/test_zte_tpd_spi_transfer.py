#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare stock and reconstructed SPI messages in an offline ARM64 emulator."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, DEVICE, STACK, STOP

TASK, TRANSFERS, RX, TX, USER, SPI = (0xb00000 + i * 0x4000 for i in range(6))
SERVICES = dict.fromkeys(('_printk', '__stack_chk_fail', 'mutex_lock', 'mutex_unlock',
                         'syna_spi_alloc_mem', 'spi_sync', 'memcpy', 'memset',
                         '__list_add_valid_or_report'), 0)


class Transport(Touch):
    extra_data = ('xfer', 'rx_buf', 'tx_buf')
    services = SERVICES

    def __init__(self, path):
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            syms = elf.get_section_by_name('.symtab')
            helper = bool(syms.get_symbol_by_name('syna_spi_transfer'))
            alloc, = syms.get_symbol_by_name('syna_spi_alloc_mem')
            alloc_address = TEXT + alloc['st_value']
        self.functions = ('syna_spi_read', 'syna_spi_write') + (('syna_spi_transfer',) if helper else ())
        super().__init__(path)
        self.stubs[alloc_address] = 'syna_spi_alloc_mem'
        self.uc.hook_add(UC_HOOK_CODE, self.direct_alloc, begin=alloc_address, end=alloc_address)
        self.uc.mem_map(TASK, 0x18000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))

    def direct_alloc(self, uc, pc, size, context):
        self.service(uc, pc, size, context)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def read64(self, addr):
        return struct.unpack('<Q', self.uc.mem_read(addr, 8))[0]

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == '__stack_chk_fail' or name == '__list_add_valid_or_report':
            raise ValueError(name)
        if name in ('mutex_lock', 'mutex_unlock'):
            if x != DEVICE + 0x70:
                raise ValueError('Unexpected mutex')
        elif name == 'syna_spi_alloc_mem':
            self.calls.append(('allocate', x, y))
            if self.failure == 'allocate':
                result = -12
            else:
                for sym, addr in (('xfer', TRANSFERS), ('rx_buf', RX), ('tx_buf', TX)):
                    uc.mem_write(self.symbols[sym], struct.pack('<Q', addr))
                uc.mem_write(TRANSFERS, bytes(x * 0x88))
        elif name == 'memcpy':
            uc.mem_write(x, bytes(uc.mem_read(y, n)))
            result = x
        elif name == 'memset':
            uc.mem_write(x, bytes([y & 255]) * n)
            result = x
        elif name == 'spi_sync':
            if x != SPI:
                raise ValueError('Unexpected SPI device')
            head, node, messages, total = y, self.read64(y), [], 0
            while node != head:
                if not TRANSFERS <= node < TRANSFERS + 64 * 0x88 or len(messages) >= 64:
                    raise ValueError('Invalid transfer list')
                transfer = node - 0x70
                tx, rx = self.read64(transfer), self.read64(transfer + 8)
                length, = struct.unpack('<I', uc.mem_read(transfer + 0x10, 4))
                if length > 64 or not tx:
                    raise ValueError('Invalid transfer')
                payload = bytes(uc.mem_read(tx, length)).hex()
                messages.append((length, payload, bool(rx)))
                if rx and self.failure != 'sync':
                    uc.mem_write(rx, bytes((total + i + 0x40) & 255 for i in range(length)))
                total += length
                node = self.read64(node)
            self.calls.append(('sync', messages))
            result = -5 if self.failure == 'sync' else 0
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, read, length, delay, failure):
        self.failure = failure
        self.calls.clear()
        hw = bytearray(0x190)
        struct.pack_into('<Q', hw, 0, SPI)
        struct.pack_into('<Q', hw, 8, DEVICE)
        struct.pack_into('<I', hw, 0x64, delay)
        self.uc.mem_write(DEVICE, bytes(hw))
        self.uc.mem_write(USER, bytes(range(1, length + 1)))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE + 8), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.fn['syna_spi_read' if read else 'syna_spi_write'][0], STOP, count=10000)
        if self.uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Transport did not return')
        return (self.uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(self.uc.mem_read(USER, length)).hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Transport(args.stock), Transport(args.candidate)
    cases = list(itertools.product((False, True), (1, 2, 7, 64), (0, 5), (None, 'allocate', 'sync')))
    failures = []
    for case in cases:
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=len(cases)-len(failures), case_count=len(cases),
                          failures=failures, device_access=False,
                          scope='Mock SPI messages, successful transfers and allocation or bus errors'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
