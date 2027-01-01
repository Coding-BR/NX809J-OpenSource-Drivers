#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check independent character-device mutex storage in the candidate ELF."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    locks = ('qword_31668', 'qword_316A0', 'qword_316D0')
    values = ('qword_31658', 'qword_31660', 'qword_31698',
              'qword_31700', 'qword_31708', 'qword_31710')
    with args.candidate.open('rb') as stream:
        elf = ELFFile(stream)
        if elf['e_machine'] != 'EM_AARCH64':
            raise ValueError('Expected an AArch64 candidate')
        symbols = elf.get_section_by_name('.symtab')
        layout = {}
        for name in locks + values:
            found = symbols.get_symbol_by_name(name) or []
            if len(found) != 1:
                raise ValueError('Missing or duplicate symbol '+name)
            sym = found[0]
            layout[name] = (sym['st_shndx'], sym['st_value'], sym['st_size'])

    def disjoint(a, b):
        sa, va, na = layout[a]
        sb, vb, nb = layout[b]
        return sa != sb or va+na <= vb or vb+nb <= va

    checks = [16 <= layout[n][2] <= 0x30 for n in locks]
    checks += [disjoint(a, b) for a, b in itertools.combinations(locks, 2)]
    checks += [disjoint(a, b) for a, b in itertools.product(locks, values)]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=len(checks), passed=sum(checks), match=all(checks),
                          mutex_sizes={n: layout[n][2] for n in locks}, device_access=False,
                          scope='ELF object sizes and non-overlapping mutex and state storage'), indent=2))
    if not all(checks):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
