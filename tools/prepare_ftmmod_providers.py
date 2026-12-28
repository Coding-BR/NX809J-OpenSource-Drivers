#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Restore two observed provider owners in a diagnostic symbol table."""
import argparse
import hashlib
from pathlib import Path
import subprocess

from elftools.elf.elffile import ELFFile

PROVIDERS = (
    ("kmparam.ko", "is_secboot_device", "0x7851be11", "__ksymtab",
     "9813fc808fa7de6fd86494bb33fce596a7b131b1a6d6c0e4e8346335f3c814b0", "EXPORT_SYMBOL"),
    ("qcom-scm.ko", "qcom_scm_qseecom_call", "0xbf1bc3c1", "__ksymtab_gpl",
     "0ce277e1903c855b49d274e0dc305628d6bdf817f8687c91db44bf699cb49d94", "EXPORT_SYMBOL_GPL"),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--providers", type=Path, required=True)
    parser.add_argument("--symvers", type=Path, required=True)
    args = parser.parse_args()
    lines = args.symvers.read_text().splitlines()
    for filename, symbol, crc, section, digest, kind in PROVIDERS:
        path = args.providers / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected provider hash: {filename}")
        exports = dict(line.split()[::-1] for line in
                       subprocess.check_output(["modprobe", "--show-exports", str(path)], text=True).splitlines())
        if exports.get(symbol) != crc:
            raise ValueError(f"Unexpected CRC: {symbol}")
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            entries = elf.get_section_by_name(".symtab").get_symbol_by_name("__ksymtab_" + symbol)
            if len(entries or []) != 1 or elf.get_section(entries[0]["st_shndx"]).name != section:
                raise ValueError(f"Unexpected export class: {symbol}")
        indexes = [i for i, line in enumerate(lines) if line.split()[1:2] == [symbol]]
        if len(indexes) != 1 or lines[indexes[0]].split()[0] != crc:
            raise ValueError(f"Diagnostic CRC differs: {symbol}")
        lines[indexes[0]] = f"{crc}\t{symbol}\t{path.stem}\t{kind}\t"
    args.symvers.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
