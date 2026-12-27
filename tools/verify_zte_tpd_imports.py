#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read CRCs from collected NX809J consumers, without modifying symvers."""
import argparse
import json
from pathlib import Path
from audit_zte_power_supply_abi import versions, sha256

EXTRA = {'power_supply_put', 'power_supply_get_property', 'power_supply_unreg_notifier'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--modules', type=Path, required=True)
    args = parser.parse_args()
    files = sorted(args.modules.glob('*.ko'))
    if len(files) != 305:
        parser.error('Expected the 305-module reference collection')
    evidence = {name: {} for name in sorted(EXTRA)}
    for file in files:
        imported = versions(file, '--show-modversions')
        for name in EXTRA & imported.keys():
            evidence[name][file.name] = {'crc': imported[name], 'sha256': sha256(file)}
    result = {}
    for name, consumers in evidence.items():
        crcs = {v['crc'] for v in consumers.values()}
        if len(consumers) < 2 or len(crcs) != 1:
            raise ValueError(f'Insufficient or conflicting evidence for {name}')
        result[name] = dict(crc=crcs.pop(), consumers=consumers)
    print(json.dumps(dict(modules=len(files), imports=result), indent=2))


if __name__ == '__main__':
    main()
