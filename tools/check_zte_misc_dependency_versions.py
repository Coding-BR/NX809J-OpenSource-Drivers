#!/usr/bin/env python3
"""Check zte_misc export CRCs against the versions requested by consumer modules.

Uses kmod's modprobe in inspection mode only. No modules are loaded.
"""
import argparse
import json
from pathlib import Path

from compare_module_versions import versions
from compare_zte_misc_exports import EXPORTS, export_crcs


def compare(stock_path, candidate_path, consumers):
    stock = export_crcs(stock_path)
    candidate = export_crcs(candidate_path)
    result = {}
    for path in consumers:
        imported = versions(path, '--show-modversions')
        requested = {name: imported[name] for name in EXPORTS if name in imported}
        if 'zte_misc_register_callback' not in requested:
            raise ValueError(f'{path} does not import zte_misc_register_callback')
        result[str(Path(path).name)] = {
            name: {'requested': crc, 'stock': stock[name], 'candidate': candidate[name],
                   'stock_matches': crc == stock[name],
                   'candidate_matches': crc == candidate[name]}
            for name, crc in sorted(requested.items())
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--consumer', action='append', required=True)
    args = parser.parse_args()
    result = compare(args.stock, args.candidate, args.consumer)
    print(json.dumps(result, indent=2))
    if not all(entry['stock_matches'] and entry['candidate_matches']
               for consumer in result.values() for entry in consumer.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
