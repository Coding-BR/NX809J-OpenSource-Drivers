#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare UFP queue initialization and teardown with mocked kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import arm64_const as arm
from test_zte_tpd_buffer_copy import BufferCopy, CODE, STR, ROD, DEVICE, MEM, STACK, STOP, STUB

QUEUE = MEM + 0x9000
PDEV = DEVICE + 0xe00

class Ufp(BufferCopy):
    extra_stubs = ('alloc_workqueue', 'init_timer_key', 'delayed_work_timer_fn',
                   'wakeup_source_add', '__init_swait_queue_head', 'cancel_delayed_work_sync',
                   '__flush_workqueue', 'destroy_workqueue', 'wakeup_source_remove')

    def __init__(self, path, name):
        self.data_symbols = {'unused': 0}
        super().__init__(path, 0, name)
        with path.open('rb') as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name('.symtab')
            bases = {'.text': CODE, '.bss': 0x700000, '.data': 0x800000}
            self.address = {}
            for name in ('ufp_tp_ops', 'tpd_cdev', 'tp_wakeup', 'ufp_single_tap_work'):
                sym, = syms.get_symbol_by_name(name)
                sec = elf.get_section(sym['st_shndx']).name
                self.address[name] = bases[sec] + sym['st_value']

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, q = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        ops = self.address['ufp_tp_ops']
        result = 0
        if name == 'alloc_workqueue':
            fmt = bytes(uc.mem_read(x, 64)).split(b'\0')[0].decode()
            arg = bytes(uc.mem_read(q, 64)).split(b'\0')[0].decode()
            self.calls.append((name, fmt, y & 0xffffffff, z & 0xffffffff, arg))
            result = 0 if self.fail else QUEUE
        elif name == 'init_timer_key':
            timer_fn = self.stubs.get(y, 'unknown')
            self.calls.append((name, x - ops, timer_fn, z & 0xffffffff, bool(q)))
        elif name == '__init_swait_queue_head':
            self.calls.append((name, x - ops))
            uc.mem_write(x, struct.pack('<QQQ', 0, x + 8, x + 8))
        elif name == 'cancel_delayed_work_sync':
            self.calls.append((name, x - ops))
        elif name in ('wakeup_source_add', 'wakeup_source_remove'):
            self.calls.append((name, x == self.address['tp_wakeup']))
        elif name in ('__flush_workqueue', 'destroy_workqueue'):
            self.calls.append((name, x == QUEUE))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, fail=False, pdev=True, exiting=False):
        self.fail, self.calls = fail, []
        uc, ops = self.uc, self.address['ufp_tp_ops']
        uc.mem_write(ops, bytes(0xa8))
        if exiting:
            uc.mem_write(ops, struct.pack('<Q', PDEV if pdev else 0))
            uc.mem_write(ops + 0x78, struct.pack('<Q', QUEUE))
        uc.mem_write(self.address['tpd_cdev'], struct.pack('<Q', DEVICE))
        uc.mem_write(DEVICE + 0xdd0, struct.pack('<Q', PDEV if pdev else 0))
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xfff0)
        uc.emu_start(self.start, STOP, count=3000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Function did not return')
        mem = bytearray(uc.mem_read(ops, 0xa8))
        # Normalize pointers that refer to the same logical objects in each ELF.
        for off in (0, 0x18, 0x20, 0x28, 0x78, 0x90, 0x98):
            value, = struct.unpack_from('<Q', mem, off)
            if value == PDEV: value = 1
            elif value == self.address['ufp_single_tap_work']: value = 2
            elif ops <= value < ops + 0xa8: value = 0x1000 + value - ops
            struct.pack_into('<Q', mem, off, value)
        return uc.reg_read(arm.UC_ARM64_REG_W0), self.calls.copy(), bytes(mem)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    count = 0
    for function in ('ufp_mac_init', 'ufp_mac_exit'):
        stock, candidate = [Ufp(path, function) for path in (a.stock, a.candidate)]
        for pdev in (False, True):
            exiting = function == 'ufp_mac_exit'
            old, new = stock.run(pdev=pdev, exiting=exiting), candidate.run(pdev=pdev, exiting=exiting)
            if exiting:
                # The candidate clears its freed queue pointer to make repeated teardown safe.
                old_mem = bytearray(old[2])
                if struct.unpack_from('<Q', old_mem, 0x78)[0] != QUEUE or struct.unpack_from('<Q', new[2], 0x78)[0]:
                    raise ValueError('Unexpected queue lifetime')
                struct.pack_into('<Q', old_mem, 0x78, 0)
                old = old[:2] + (bytes(old_mem),)
            if old != new:
                raise ValueError(f'{function} pdev={pdev}: calls {old[:2]} != {new[:2]} or memory differs')
            count += 1
    # Allocation failure is intentionally handled before touching the timer or wakeup source.
    candidate = Ufp(a.candidate, 'ufp_mac_init')
    result, calls, mem = candidate.run(fail=True)
    if result != 0xfffffff4 or len(calls) != 1 or any(mem):
        raise ValueError('Allocation failure was not safely handled')
    count += 1
    print(json.dumps({'stock_sha256': hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      'case_count': count, 'passed': count, 'match': True, 'device_access': False,
                      'scope': 'Successful init and teardown compared with stock; candidate clears the freed queue and handles allocation failure.'}, indent=2))

if __name__ == '__main__':
    main()
