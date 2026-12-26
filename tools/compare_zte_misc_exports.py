#!/usr/bin/env python3
"""Compare CRC values of the three zte_misc exports in little-endian ELF64 modules."""
import argparse
import json
from pathlib import Path
import struct

EXPORTS = ("zte_misc_register_callback", "zte_misc_get_node_val",
           "zte_poweroff_charging_status")


def export_crcs(path):
    data = Path(path).read_bytes()
    if data[:6] != b"\x7fELF\x02\x01":
        raise ValueError("Expected little-endian ELF64")
    header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
    shoff, shsize, count = header[6], header[11], header[12]
    if shsize != 64 or not count or shoff + count * shsize > len(data):
        raise ValueError("Invalid section table")
    sections = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shsize)
                for i in range(count)]
    found = {}
    for section in sections:
        if section[1] != 2:  # SHT_SYMTAB
            continue
        strings = sections[section[6]]
        names = data[strings[4]:strings[4] + strings[5]]
        if section[9] != 24:
            raise ValueError("Invalid symbol size")
        for offset in range(section[4], section[4] + section[5], 24):
            name, _, _, index, value, _ = struct.unpack_from("<IBBHQQ", data, offset)
            end = names.find(b"\0", name)
            symbol = names[name:end].decode("ascii", errors="replace")
            if not symbol.startswith("__crc_") or symbol[6:] not in EXPORTS:
                continue
            target = sections[index]
            if value + 4 > target[5]:
                raise ValueError("Invalid CRC offset")
            found[symbol[6:]] = "0x%08x" % struct.unpack_from("<I", data, target[4] + value)[0]
    if set(found) != set(EXPORTS):
        raise ValueError("Missing export CRC symbols")
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True)
    parser.add_argument("--candidate", required=True)
    args = parser.parse_args()
    stock, candidate = export_crcs(args.stock), export_crcs(args.candidate)
    print(json.dumps({name: {"stock": stock[name], "candidate": candidate[name],
                             "matches": stock[name] == candidate[name]}
                      for name in EXPORTS}, indent=2))


if __name__ == "__main__":
    main()
