#!/usr/bin/env python3
"""Inventory relevant NX809J firmware in a local tar without extracting it."""
import argparse
import hashlib
import json
import tarfile


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('archive')
    args = parser.parse_args()
    prefix = 'usr/lib/firmware/'
    groups = ('ath12k/', 'qca/', 'goodix/', 'qcom/gen80200_',
              'qcom/kaanapali/nubia/nx809j/')
    items = []
    with tarfile.open(args.archive, 'r:*') as archive:
        for member in archive:
            path = member.name.removeprefix('./')
            if not member.isfile() or not path.startswith(prefix):
                continue
            relative = path[len(prefix):]
            if not relative.startswith(groups):
                continue
            digest = hashlib.sha256()
            with archive.extractfile(member) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(chunk)
            items.append({'path': relative, 'bytes': member.size,
                          'sha256': digest.hexdigest()})
    print(json.dumps({'source': 'local stock firmware archive',
                      'files': sorted(items, key=lambda item: item['path'])},
                     indent=2))


if __name__ == '__main__':
    main()
