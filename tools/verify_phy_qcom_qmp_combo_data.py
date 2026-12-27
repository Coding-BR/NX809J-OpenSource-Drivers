#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify selected SM8850 tables and configuration against the recorded module."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from extract_phy_qcom_qmp_combo_data import STOCK_SHA256, TABLES
from audit_offline_candidate import run


class Image:
    def __init__(self, path):
        self.stream = path.open('rb')
        self.elf = ELFFile(self.stream)
        if self.elf['e_machine'] != 'EM_AARCH64' or self.elf['e_type'] != 'ET_REL':
            raise ValueError('Expected AArch64 relocatable ELF')
        self.syms = self.elf.get_section_by_name('.symtab')
        self.names = {}
        self.locations = {}
        for s in self.syms.iter_symbols():
            if isinstance(s['st_shndx'], int) and s['st_size']:
                self.locations.setdefault((s['st_shndx'], s['st_value']), []).append(s.name)
        for sec in self.elf.iter_sections():
            if sec['sh_type'] == 'SHT_RELA':
                self.names.setdefault(sec['sh_info'], []).extend(sec.iter_relocations())

    def symbol(self, name):
        sym, = self.syms.get_symbol_by_name(name)
        return sym

    def data(self, name):
        s = self.symbol(name)
        sec = self.elf.get_section(s['st_shndx'])
        return sec.data()[s['st_value']:s['st_value'] + s['st_size']]

    def pointers(self, name):
        s = self.symbol(name)
        out = {}
        for r in self.names.get(s['st_shndx'], []):
            off = r['r_offset'] - s['st_value']
            if not 0 <= off < s['st_size']:
                continue
            target = self.syms.get_symbol(r['r_info_sym'])
            loc = (target['st_shndx'], target['st_value'] + r['r_addend'])
            names = self.locations.get(loc, [])
            out[off] = sorted(names) if names else [target.name + '+' + hex(r['r_addend'])]
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True, type=Path)
    p.add_argument('--candidate', required=True, type=Path)
    a = p.parse_args()
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    if sha(a.stock) != STOCK_SHA256:
        raise ValueError('Unexpected original module')
    old, new = Image(a.stock), Image(a.candidate)
    checks = {}
    for name in TABLES:
        x, y = old.data(name), new.data(name)
        if len(x) % 12 or len(y) % 24:
            raise ValueError('Unexpected table layout')
        stock = list(struct.iter_unpack('<IIB3x', x))
        candidate = [(struct.unpack_from('<I', y, i)[0], struct.unpack_from('<I', y, i+4)[0], y[i+16])
                     for i in range(0, len(y), 24)]
        checks[name] = dict(match=stock == candidate, entries=len(stock))
    checks['offsets_v8'] = dict(match=old.data('qmp_combo_offsets_v8') == new.data('qmp_combo_offsets_v8'))
    x, y = old.data('qmp_v6_usb3phy_regs_layout'), new.data('qmp_v6_usb3phy_regs_layout')
    checks['register_layout'] = dict(match=x == y)
    name = 'sm8850_usb3dpphy_cfg'
    x, y = old.data(name), new.data(name)
    op, np = old.pointers(name), new.pointers(name)
    checks['configuration'] = dict(scalar_match=x == y, pointer_targets_match=op == np,
                                  differing_targets={hex(i): [op.get(i), np.get(i)]
                                                     for i in sorted(op.keys() | np.keys()) if op.get(i) != np.get(i)})
    aliases = lambda path: set(run('modinfo', '-F', 'alias', str(path)).splitlines())
    oa, na = aliases(a.stock), aliases(a.candidate)
    checks['aliases'] = dict(match=oa == na, stock_only=sorted(oa-na), candidate_only=sorted(na-oa))
    passed = all(c.get('match', c.get('scalar_match') and c.get('pointer_targets_match')) for c in checks.values())
    print(json.dumps(dict(stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                          match=passed, checks=checks, hardware_tested=False), indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
