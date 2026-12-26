#!/usr/bin/env python3
"""Compare ARM64 KCFI prefixes of the three zte_misc exports. Requires pyelftools."""
import argparse
import json
import struct

from elftools.elf.elffile import ELFFile

EXPORTS = ('zte_misc_register_callback', 'zte_misc_get_node_val',
           'zte_poweroff_charging_status')


def prefixes(path):
    result = {}
    with open(path, 'rb') as stream:
        elf = ELFFile(stream)
        if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL':
            raise ValueError('Expected AArch64 relocatable ELF')
        symbols = elf.get_section_by_name('.symtab')
        for name in EXPORTS:
            matches = symbols.get_symbol_by_name(name) or []
            if len(matches) != 1:
                raise ValueError(f'Missing or ambiguous symbol {name}')
            symbol = matches[0]
            offset = symbol['st_value']
            index = symbol['st_shndx']
            if not isinstance(index, int) or offset < 4:
                raise ValueError(f'Invalid function position for {name}')
            section = elf.get_section(index)
            if not section['sh_flags'] & 4:
                raise ValueError(f'Non-executable function section for {name}')
            value = struct.unpack_from('<I', section.data(), offset - 4)[0]
            result[name] = f'0x{value:08x}'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    args = parser.parse_args()
    stock, candidate = prefixes(args.stock), prefixes(args.candidate)
    result = {name: {'stock': stock[name], 'candidate': candidate[name],
                     'match': stock[name] == candidate[name]} for name in EXPORTS}
    print(json.dumps(result, indent=2))
    if not all(item['match'] for item in result.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
