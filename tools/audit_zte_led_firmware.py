#!/usr/bin/env python3
"""Inspect local AW22XXX firmware and configuration files without modifying them."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

CONFIG = re.compile(r"^(?:aw_cfg|aw_touch|aw_fan|m_led_|fan_led_|touch_led_|lamps_init|nubia_all_rgb_).*\.bin$")
FLASH_REGS = {17, 32, 33, 34, 35, 36, 48, 53, 56, 128}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    image = (args.directory / "aw22xxx_fw.bin").read_bytes()
    if len(image) < 40:
        raise SystemExit("Firmware header is truncated")
    expected = int.from_bytes(image[:2], "big")
    checksum = sum(image[2:]) & 0xffff
    declared = int.from_bytes(image[38:40], "big")
    files = sorted(p for p in args.directory.iterdir() if p.is_file() and CONFIG.fullmatch(p.name))
    registers, pages = Counter(), Counter()
    odd, sensitive = [], []
    for path in files:
        data = path.read_bytes()
        if len(data) % 2:
            odd.append(path.name)
        page = 0
        for reg, value in zip(data[::2], data[1::2]):
            if reg == 255:
                page = value
                pages[page] += 1
                continue
            registers[(page, reg)] += 1
            if reg in FLASH_REGS:
                sensitive.append({"file": path.name, "page": page, "register": reg})
    result = {
        "firmware": {"size": len(image), "declared_payload_bytes": declared,
                     "payload_in_bounds": 0 < declared <= len(image) - 40,
                     "byte_checksum_valid": checksum == expected,
                     "sha256": hashlib.sha256(image).hexdigest()},
        "config": {"files": len(files), "odd_length_files": odd,
                   "page_select_counts": dict(sorted(pages.items())),
                   "register_counts": [{"page": p, "register": r, "writes": n}
                                       for (p, r), n in sorted(registers.items())],
                   "flash_register_matches": sensitive},
        "scope": "Register matches are heuristic and do not establish hardware safety.",
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
