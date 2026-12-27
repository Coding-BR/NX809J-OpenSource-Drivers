#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the USB power-on clock prefix up to the first clock prepare."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

TEXT, STUB, MEM, STACK = (n << 20 for n in range(1, 5))


class ClockPrefix:
    def __init__(self, path, layout, stride):
        self.layout = layout
        self.stride = stride
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.calls = []
        for addr, size in ((STUB, 4096), (MEM, 0x10000), (STACK, 0x4000)):
            uc.mem_map(addr, size)
        with path.open('rb') as f:
            elf = ELFFile(f)
            if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL':
                raise ValueError('Expected AArch64 module')
            syms = elf.get_section_by_name('.symtab')
            sym, = syms.get_symbol_by_name('qmp_combo_usb_power_on')
            sec = elf.get_section(sym['st_shndx'])
            data = sec.data()
            uc.mem_map(TEXT, (len(data) + 4095) & ~4095)
            uc.mem_write(TEXT, data)
            self.start = TEXT + sym['st_value']
            table, = syms.get_symbol_by_name('sm8850_usb3_serdes_tbl')
            raw = elf.get_section(table['st_shndx']).data()[table['st_value']:table['st_value']+table['st_size']]
            if stride == 12:
                self.target_table = list(struct.iter_unpack('<IIB3x', raw))
            else:
                self.target_table = [(struct.unpack_from('<I', raw, i)[0],
                                      struct.unpack_from('<I', raw, i+4)[0], raw[i+16])
                                     for i in range(0, len(raw), stride)]
            write, = syms.get_symbol_by_name('writel')
            self.writel = TEXT + write['st_value']
            uc.hook_add(UC_HOOK_CODE, self.write_service, begin=self.writel, end=self.writel)
            rels = []
            for rs in elf.iter_sections():
                if rs['sh_type'] != 'SHT_RELA' or rs['sh_info'] != sym['st_shndx']:
                    continue
                for r in rs.iter_relocations():
                    if sym['st_value'] <= r['r_offset'] < sym['st_value'] + sym['st_size']:
                        rels.append((r['r_offset'], r['r_info_type'], syms.get_symbol(r['r_info_sym']).name))
            end = min(off for off, typ, name in rels if name == 'clk_prepare' and typ == 283)
            self.stubs = {STUB: 'clk_set_parent', STUB + 4: 'clk_prepare'}
            for off, typ, name in rels:
                if off > end:
                    continue
                if typ != 283 or name not in ('clk_set_parent', 'clk_prepare'):
                    raise ValueError(f'Unexpected prefix relocation {name}')
                pc = TEXT + off
                target = STUB + (4 if name == 'clk_prepare' else 0)
                word, = struct.unpack('<I', uc.mem_read(pc, 4))
                uc.mem_write(pc, struct.pack('<I', (word & ~0x3ffffff) | (((target-pc) >> 2) & 0x3ffffff)))
        uc.mem_write(STUB, struct.pack('<II', 0xd65f03c0, 0xd65f03c0))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB+4)

    def write_service(self, uc, pc, size, ctx):
        self.calls.append(('writel', uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                           uc.reg_read(arm.UC_ARM64_REG_X1)))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name == 'clk_prepare':
            self.calls.append((name, uc.reg_read(arm.UC_ARM64_REG_X0)))
            uc.emu_stop()
        else:
            self.calls.append((name, uc.reg_read(arm.UC_ARM64_REG_X0), uc.reg_read(arm.UC_ARM64_REG_X1)))
            # The original ignores the parent-switch return value in this prefix.
            uc.reg_write(arm.UC_ARM64_REG_X0, 0xfffffffffffffffb)

    def run(self, has_table, count, target=False):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        qmp, phy, cfg = MEM+0x1000, MEM+0x2000, MEM+0x3000
        def put(addr, fmt, value):
            uc.mem_write(addr, struct.pack(fmt, value))
        put(phy+0x98, '<Q', qmp)
        put(qmp+8, '<Q', cfg)
        put(qmp+0x18, '<Q', MEM+0x5000)
        put(cfg+8, '<Q', MEM+0x4000 if has_table else 0)
        put(cfg+0x10, '<I', count & 0xffffffff)
        for i in range(max(0, count) if has_table else 0):
            addr = MEM+0x4000+i*self.stride
            offset, value, lane = self.target_table[i] if target else (i*4, i+0x10, 0xff)
            put(addr, '<I', offset)
            put(addr+4, '<I', value)
            put(addr+(8 if self.stride == 12 else 16), '<B', lane)
        for off, val in zip(self.layout, (0x1234, 0x2345, 0x3456)):
            put(qmp+off, '<Q', val)
        self.calls.clear()
        uc.reg_write(arm.UC_ARM64_REG_X0, phy)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.start, 0, count=10000)
        if not self.calls or self.calls[-1][0] != 'clk_prepare':
            raise ValueError('Clock prepare was not reached')
        return self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    old = ClockPrefix(a.stock, (0x80, 0x88, 0x90), 12)
    new = ClockPrefix(a.candidate, (0x78, 0x1b0, 0x1b8), 24)
    count, failures = 0, []
    for present in (False, True):
        for n in (-1, 0, 1, 48):
            count += 1
            x, y = old.run(present, n), new.run(present, n)
            if x != y:
                failures.append(dict(table=present, count=n, stock=x, candidate=y))
    count += 1
    x, y = old.run(True, len(old.target_table), True), new.run(True, len(new.target_table), True)
    if x != y:
        failures.append(dict(target_table=True, stock=x, candidate=y))
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                          cases=count, match=not failures, failures=failures,
                          scope='Mocked serdes writes and parent selection before clk_prepare', device_access=False), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
