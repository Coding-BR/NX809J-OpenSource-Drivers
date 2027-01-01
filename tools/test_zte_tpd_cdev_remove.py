#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare character-device removal with mocked kernel services."""
import sys, json, struct, itertools
from pathlib import Path
from elftools.elf.elffile import ELFFile
from test_zte_tpd_cdev_open import Open, MEM, PLATFORM, STATE, TCM, NODES, BSS, STACK, STOP, arm

CLASS, DEV, MANAGED, SAVED = (MEM + i*0x1000 for i in (8, 7, 6, 9))

class Remove(Open):
    functions = ('syna_cdev_remove',)
    services = dict.fromkeys((*Open.services, 'device_destroy', 'class_destroy', 'cdev_del',
                              'unregister_chrdev_region', 'syna_request_managed_device', 'devm_kfree'), 0)

    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            syms = ELFFile(stream).get_section_by_name('.symtab')
            names = ('qword_31658', 'qword_31660', 'qword_31698')
            self.extra = ([BSS + syms.get_symbol_by_name(n)[0]['st_value'] for n in names]
                          if syms.get_symbol_by_name(names[0]) else [BSS+0x7c8, BSS+0x7d0, BSS+0x808])

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == 'syna_request_managed_device':
            self.calls.append((name,))
            result = MANAGED if self.managed else 0
        elif name in ('device_destroy', 'class_destroy', 'cdev_del', 'devm_kfree',
                      'unregister_chrdev_region'):
            count = {'device_destroy': 2, 'class_destroy': 1, 'cdev_del': 1,
                     'devm_kfree': 2, 'unregister_chrdev_region': 2}[name]
            self.calls.append((name, *(v & 0xffffffff if name == 'unregister_chrdev_region' else v
                                       for v in (x, y)[:count])))
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, count, reported, device, managed, saved, devt, null=False):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        self.managed = managed
        uc.mem_write(self.symbols['g_cdev_data'], struct.pack('<Q', PLATFORM))
        for addr, value in zip(self.extra, (SAVED if saved else 0, saved, saved)):
            uc.mem_write(addr, struct.pack('<Q', value))
        uc.mem_write(STATE+0x380, struct.pack('<I', devt))
        uc.mem_write(STATE+0x384, struct.pack('<I', 3))
        uc.mem_write(STATE+0x388, struct.pack('<QQ', CLASS if device else 0, DEV if device else 0))
        uc.mem_write(STATE+0x4f0, struct.pack('<I', reported))
        head = STATE+0x4f8
        nodes = [NODES+i*0x40 for i in range(count)]
        chain = [head, *nodes]
        for i, addr in enumerate(chain):
            uc.mem_write(addr, struct.pack('<QQ', chain[(i+1)%len(chain)], chain[i-1]))
        for node in nodes:
            uc.mem_write(node+16, struct.pack('<Q', node+32))
        self.calls = []
        for reg, value in ((arm.UC_ARM64_REG_X0, 0 if null else STATE),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_cdev_remove'][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.calls.copy(), bytes(uc.mem_read(STATE+0x380, 24)),
                bytes(uc.mem_read(STATE+0x4f0, 24)), [bytes(uc.mem_read(n, 24)) for n in nodes],
                [bytes(uc.mem_read(x, 8)) for x in (*self.extra, self.symbols['g_cdev_data'])])

def main():
    import argparse
    import hashlib
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    a, b = Remove(args.stock), Remove(args.candidate)
    fails, count = [], 0
    for case in itertools.product(range(5), (0, 1, 4, 0xffffffff), (False, True),
                                  (False, True), (0, 0x12345678abcdef01),
                                  (0, 0xffffffff), (False, True)):
        old, new = a.run(*case), b.run(*case)
        count += 1
        if old != new:
            fails.append(list(case))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not fails, passed=count-len(fails), case_count=count,
                          failures=fails[:5], device_access=False,
                          scope='Removal, resource teardown, queue cleanup and missing managed device'), indent=2))
    if fails:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
