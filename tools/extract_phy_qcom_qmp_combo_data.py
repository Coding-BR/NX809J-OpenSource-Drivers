#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract the NX8850 register sequences from the recorded original module."""
import argparse
import hashlib
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile

STOCK_SHA256 = '88ab1db6f9a9abe93c0f4b9099abe82a3a2cf267a415d91fac925f88c1acacc2'
TABLES = ('sm8850_usb3_serdes_tbl', 'sm8850_usb3_tx_tbl', 'sm8850_usb3_rx_tbl',
          'sm8850_usb3_pcs_tbl', 'sm8850_usb3_pcs_usb_tbl')


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != STOCK_SHA256:
        raise ValueError('Unexpected original module hash')
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        syms = elf.get_section_by_name('.symtab')
        def data(name):
            sym, = syms.get_symbol_by_name(name)
            sec = elf.get_section(sym['st_shndx'])
            return sec.data()[sym['st_value']:sym['st_value'] + sym['st_size']]
        out = ['/* SPDX-License-Identifier: GPL-2.0-only */',
               '/* Register values extracted from the recorded NX809J module.',
               ' * Regenerate with tools/extract_phy_qcom_qmp_combo_data.py. */',
               '#ifndef QMP_COMBO_SM8850_DATA_H', '#define QMP_COMBO_SM8850_DATA_H', '']
        for name in TABLES:
            raw = data(name)
            if len(raw) % 12:
                raise ValueError('Unexpected register table size')
            out.append(f'static const struct qmp_phy_init_tbl {name}[] = {{')
            for offset, value, lane in struct.iter_unpack('<IIB3x', raw):
                out.append(f'\tQMP_PHY_INIT_CFG_LANE(0x{offset:04x}, 0x{value:02x}, 0x{lane:02x}),')
            out.extend(['};', ''])
        offsets = [v for v, in struct.iter_unpack('<H', data('qmp_combo_offsets_v8'))]
        fields = ('com', 'txa', 'rxa', 'txb', 'rxb', 'usb3_serdes', 'usb3_pcs_misc',
                  'usb3_pcs', 'usb3_pcs_aux', 'usb3_pcs_usb', 'dp_serdes', 'dp_txa',
                  'dp_txb', 'dp_dp_phy')
        if len(offsets) != len(fields):
            raise ValueError('Unexpected offset table size')
        out.append('static const struct qmp_combo_offsets qmp_combo_offsets_v8 = {')
        for field, value in zip(fields, offsets):
            out.append(f'\t.{field} = 0x{value:04x},')
        out.extend(['};', '', '#endif', ''])
        return '\n'.join(out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    result = extract(a.stock)
    if a.check:
        if a.output.read_text() != result:
            raise SystemExit('Generated header differs')
    else:
        a.output.write_text(result)


if __name__ == '__main__':
    main()
