#!/usr/bin/env python3
"""Inspect KCFI prefixes for 40-byte *_node descriptors in ARM64 consumer modules.

Descriptor selection is a naming/size heuristic. Requires pyelftools.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

EXPECTED = {8: 0x4cf999cb, 16: 0x2990b6e9}


def inspect(path):
    counts = {offset: Counter() for offset in EXPECTED}
    nodes = 0
    with open(path, 'rb') as stream:
        elf = ELFFile(stream)
        if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL':
            raise ValueError('Expected AArch64 relocatable ELF')
        symbols = list(elf.get_section_by_name('.symtab').iter_symbols())
        relocations = {s['sh_info']: s for s in elf.iter_sections()
                       if s['sh_type'] == 'SHT_RELA'}
        for node in symbols:
            section = node['st_shndx']
            if not (node.name.endswith('_node') and node['st_size'] == 40
                    and isinstance(section, int) and section in relocations):
                continue
            nodes += 1
            for rel in relocations[section].iter_relocations():
                offset = rel['r_offset'] - node['st_value']
                if offset not in EXPECTED:
                    continue
                target = symbols[rel['r_info_sym']]
                index = target['st_shndx']
                if not isinstance(index, int):
                    raise ValueError(f'Unresolved callback in {node.name}')
                data = elf.get_section(index).data()
                pos = target['st_value'] + rel['r_addend']
                if pos < 4 or pos > len(data):
                    raise ValueError(f'Invalid callback position in {node.name}')
                sig = struct.unpack_from('<I', data, pos - 4)[0]
                counts[offset][sig] += 1
    return {'descriptors': nodes, 'slots': {
        str(offset): {'expected': f'0x{EXPECTED[offset]:08x}',
                      'observed': {f'0x{k:08x}': v for k, v in sorted(values.items())},
                      'match': all(k == EXPECTED[offset] for k in values)}
        for offset, values in counts.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('modules', nargs='+')
    args = parser.parse_args()
    result = {Path(path).stem: inspect(path) for path in args.modules}
    print(json.dumps(result, indent=2))
    if not all(item['descriptors'] and any(slot['observed'] for slot in item['slots'].values())
               and all(slot['match'] for slot in item['slots'].values())
               for item in result.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
