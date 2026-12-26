#!/usr/bin/env python3
"""Explore top-level pointer qualifiers with Clang KCFI and gendwarfksyms.

Compiles synthetic local objects only. Requires pyelftools and the kernel's
gendwarfksyms executable. Parameter names are held fixed.
"""
import argparse
from itertools import product
import json
from pathlib import Path
import struct
import subprocess
import tempfile

from elftools.elf.elffile import ELFFile
from compare_zte_misc_exports import export_crcs
from check_zte_misc_kcfi import prefixes

QUALIFIERS = ('', 'const', 'volatile', 'const volatile', 'restrict',
              'const restrict', 'volatile restrict', 'const volatile restrict')
DEFINITION = ('struct zte_misc_ops { const char *name; '
              'int (*set)(const char *, const void *); '
              'int (*get)(char *, const void *); '
              'int (*show)(char *, const void *); void *priv; };\n')


def probe(directory, clang, gendwarf, public, target_crc, target_kcfi):
    directory = Path(directory)
    (directory / 'ops.h').write_text(DEFINITION)
    source = '#include "ops.h"\n' if public else DEFINITION
    variants = {}
    for first, second in product(QUALIFIERS, repeat=2):
        name = f'probe_{len(variants)}'
        variants[name] = (first, second)
        source += (f'int {name}(struct zte_misc_ops * {first} callback, '
                   f'void * {second} priv) {{ return 0; }}\n')
    src = directory / 'probe.c'
    obj = directory / 'probe.o'
    src.write_text(source)
    subprocess.run([clang, '-target', 'aarch64-linux-gnu', '-g', '-O2',
                    '-fsanitize=kcfi',
                    '-fsanitize-cfi-icall-experimental-normalize-integers',
                    '-c', str(src), '-o', str(obj)], check=True)
    result = subprocess.run([gendwarf, str(obj)], input=''.join(n + '\n' for n in variants),
                            text=True, capture_output=True, check=True)
    versions = {name: crc for _, name, crc in
                (line.split() for line in result.stdout.splitlines()
                 if line.startswith('#SYMVER '))}
    if versions.keys() != variants.keys():
        raise ValueError('Missing generated symbol versions')
    with obj.open('rb') as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name('.symtab')
        matching_kcfi = []
        for name in variants:
            symbol = table.get_symbol_by_name(name)[0]
            data = elf.get_section(symbol['st_shndx']).data()
            prefix = struct.unpack_from('<I', data, symbol['st_value'] - 4)[0]
            if f'0x{prefix:08x}' == target_kcfi:
                matching_kcfi.append(name)
    return {'variants': len(variants), 'kcfi_matches': len(matching_kcfi),
            'baseline_crc': versions['probe_0'],
            'crc_matches': [list(variants[name]) for name in matching_kcfi
                            if versions[name] == target_crc]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang', required=True)
    parser.add_argument('--gendwarfksyms', required=True)
    parser.add_argument('--stock', required=True)
    args = parser.parse_args()
    name = 'zte_misc_register_callback'
    target_crc = export_crcs(args.stock)[name]
    target_kcfi = prefixes(args.stock)[name]
    with tempfile.TemporaryDirectory(prefix='zte-misc-qualifiers-') as directory:
        result = {label: probe(directory, args.clang, args.gendwarfksyms, public,
                               target_crc, target_kcfi)
                  for label, public in [('source_definition', False), ('header_definition', True)]}
    print(json.dumps({'stock_crc': target_crc, 'stock_kcfi': target_kcfi,
                      'fixed_parameter_names': ['callback', 'priv'], 'results': result}, indent=2))


if __name__ == '__main__':
    main()
