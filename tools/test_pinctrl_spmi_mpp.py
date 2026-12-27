#!/usr/bin/env python3
"""Check the candidate's ARM64 OF match table against the stock ELF."""
import argparse
import struct
from elftools.elf.elffile import ELFFile

EXPECTED = {
    "qcom,pm8019-mpp": 6, "qcom,pm8226-mpp": 8, "qcom,pm8841-mpp": 4,
    "qcom,pm8916-mpp": 4, "qcom,pm8941-mpp": 8, "qcom,pm8950-mpp": 4,
    "qcom,pmi8950-mpp": 4, "qcom,pm8994-mpp": 8, "qcom,pma8084-mpp": 8,
    "qcom,pmi8994-mpp": 4,
}


def table(path):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian ARM64 ELF")
        symbol = next(s for s in elf.get_section_by_name(".symtab").iter_symbols()
                      if s.name == "__mod_of__pmic_mpp_of_match_device_table")
        section = elf.get_section(symbol["st_shndx"])
        start, size = symbol["st_value"], symbol["st_size"]
        data = section.data()[start:start + size]
        if size % 200 or data[-200:] != bytes(200):
            raise ValueError("Invalid ARM64 OF table or terminator")
        rows = []
        for offset in range(0, size - 200, 200):
            row = data[offset:offset + 200]
            if any(row[:64]) or b"\0" not in row[64:192]:
                raise ValueError("Unexpected OF name or type")
            compatible = row[64:192].split(b"\0", 1)[0].decode()
            value = struct.unpack_from("<Q", row, 192)[0]
            rows.append((compatible, value))
        if len(dict(rows)) != len(rows):
            raise ValueError("Duplicate compatible")
        return dict(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    args = p.parse_args()
    stock, candidate = table(args.stock), table(args.candidate)
    if stock != EXPECTED or candidate != stock:
        raise SystemExit("OF compatible or pin-count mismatch")
    print("PASS: 10 ARM64 MPP compatible and pin-count checks")


if __name__ == "__main__":
    main()
