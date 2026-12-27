#!/usr/bin/env python3
"""Compare code, normalized relocations and exported interface for reboot-mode."""
import argparse
import hashlib
import json
from elftools.elf.elffile import ELFFile
from compare_stm_elf import inspect


def extra(path):
    with open(path, 'rb') as f:
        elf = ELFFile(f)
        result = {}
        for name in ('.rodata.str', '__ksymtab_gpl', '__kcrctab_gpl', '__ksymtab_strings'):
            section = elf.get_section_by_name(name)
            result[name] = hashlib.sha256(section.data()).hexdigest() if section else None
        section = elf.get_section_by_name('.rela__ksymtab_gpl')
        rels = []
        if section:
            symbols = elf.get_section(section['sh_link'])
            for rel in section.iter_relocations():
                sym = symbols.get_symbol(rel['r_info_sym'])
                idx = sym['st_shndx']
                target = elf.get_section(idx).name if isinstance(idx, int) else sym.name
                rels.append((rel['r_offset'], rel['r_info_type'], target,
                             sym['st_value'] + rel['r_addend']))
        result['.rela__ksymtab_gpl'] = sorted(rels)
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    a = p.parse_args()
    old = inspect(a.stock) | extra(a.stock)
    new = inspect(a.candidate) | extra(a.candidate)
    sections = {key: old[key] == new[key] for key in old}
    print(json.dumps({'match': all(sections.values()), 'sections': sections}, indent=2))
    if not all(sections.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
