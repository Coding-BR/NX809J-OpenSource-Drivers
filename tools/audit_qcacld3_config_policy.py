#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inspect selected QCACLD netlink parser limits and policy table sizes."""
import argparse
from bisect import bisect_left
from collections import defaultdict
from hashlib import file_digest, sha256
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile

FUNCTIONS = ("hdd_set_channel_width", "hdd_set_ul_mu_config",
             "wlan_hdd_cfg80211_wifi_configuration_set",
             "wlan_hdd_cfg80211_wifi_configuration_get")
POLICY = "wlan_hdd_wifi_config_policy"


def inspect(path):
    with path.open("rb") as f:
        digest = file_digest(f, "sha256").hexdigest()
        f.seek(0)
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 relocatable ELF")
        sections = list(elf.iter_sections())
        table = elf.get_section_by_name(".symtab")
        strings = sections[table["sh_link"]].data()
        selected, parsers = defaultdict(list), set()
        for index, (name, _info, _other, section, offset, size) in enumerate(
                struct.iter_unpack("<IBBHQQ", table.data())):
            label = strings[name:strings.index(b"\0", name)].decode()
            if label == "__nla_parse":
                parsers.add(index)
            if label in (*FUNCTIONS, POLICY) and section < len(sections) and size:
                selected[label].append((section, offset, size))
        rels = defaultdict(list)
        for sec in sections:
            if sec["sh_type"] == "SHT_RELA":
                for pos, info, _ in struct.iter_unpack("<QQq", sec.data()):
                    if info & 0xffffffff == 283 and info >> 32 in parsers:
                        rels[sec["sh_info"]].append(pos)
        for rows in rels.values():
            rows.sort()
        result = {}
        for name in (*FUNCTIONS, POLICY):
            rows = selected[name]
            if len(rows) != 1:
                result[name] = {"symbol_count": len(rows)}
                continue
            section, offset, size = rows[0]
            item = {"size": size}
            if name == POLICY:
                data = sections[section].data()[offset:offset + size]
                item["sha256_raw"] = sha256(data).hexdigest()
                if size % 16 == 0:
                    item["entries_raw"] = [data[i:i + 16].hex() for i in range(0, size, 16)]
            else:
                data = sections[section].data()
                positions = rels[section]
                calls = []
                for pos in positions[bisect_left(positions, offset):bisect_left(positions, offset + size)]:
                    immediate = None
                    for prev in range(pos - 4, max(offset - 1, pos - 36), -4):
                        word = struct.unpack_from("<I", data, prev)[0]
                        if word & 0xffe0001f == 0x52800001:
                            immediate = {"offset": prev - offset, "value": (word >> 5) & 0xffff}
                            break
                        if word & 0xfc000000 == 0x94000000:
                            break
                    calls.append({"offset": pos - offset, "nearby_movz_w1": immediate})
                item["parse_calls"] = calls
            result[name] = item
        return {"sha256": digest, "symbols": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    stock, candidate = inspect(a.stock), inspect(a.candidate)
    x = stock["symbols"][POLICY].pop("entries_raw", [])
    y = candidate["symbols"][POLICY].pop("entries_raw", [])
    differences = [{"index": i, "stock": x[i] if i < len(x) else None,
                    "candidate": y[i] if i < len(y) else None}
                   for i in range(max(len(x), len(y)))
                   if (x[i] if i < len(x) else None) != (y[i] if i < len(y) else None)]
    print(json.dumps({"scope": "Nearby MOVZ W1 is a heuristic, not full register data flow. Policy entries are raw 16-byte records; relocations are not resolved.",
                      "stock": stock, "candidate": candidate,
                      "policy_entry_differences": differences}, indent=2))


if __name__ == "__main__":
    main()
