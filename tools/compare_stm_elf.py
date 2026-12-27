#!/usr/bin/env python3
"""Compare STM driver executable/data sections and their normalized relocations."""
import argparse
import hashlib
import json
from elftools.elf.elffile import ELFFile


def inspect(path):
    with open(path, 'rb') as f:
        elf = ELFFile(f)
        assert elf['e_machine'] == 'EM_AARCH64'
        result = {}
        for name in ('.text', '.init.text', '.exit.text', '.data', '.rodata.str1.1'):
            section = elf.get_section_by_name(name)
            result[name] = hashlib.sha256(section.data()).hexdigest() if section else None
        for name in ('.rela.text', '.rela.init.text', '.rela.exit.text', '.rela.data'):
            section = elf.get_section_by_name(name)
            if not section:
                result[name] = None
                continue
            symbols = elf.get_section(section['sh_link'])
            relocations = []
            for rel in section.iter_relocations():
                sym = symbols.get_symbol(rel['r_info_sym'])
                idx = sym['st_shndx']
                if isinstance(idx, int):
                    target = elf.get_section(idx).name
                    value = sym['st_value'] + rel['r_addend']
                else:
                    target, value = sym.name, rel['r_addend']
                relocations.append((rel['r_offset'], rel['r_info_type'], target, value))
            result[name] = sorted(relocations)
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    old, new = inspect(args.stock), inspect(args.candidate)
    matches = {k: old[k] == new[k] for k in old}
    print(json.dumps({'match': all(matches.values()), 'sections': matches}, indent=2))
    if not all(matches.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
