#!/usr/bin/env python3
"""Verify the stock queue-label instruction and the available SMC provider CRC."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
from elftools.elf.elffile import ELFFile
from elftools.elf.relocation import RelocationSection

def versions(path, option):
    out = subprocess.check_output(["modprobe", option, str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in out.splitlines())}

def label_argument(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")
        fn = next(s for s in symbols.iter_symbols() if s.name == "sender_probe_handler")
        idx, start, size = fn["st_shndx"], fn["st_value"], fn["st_size"]
        code = elf.get_section(idx).data()
        for section in elf.iter_sections():
            if not isinstance(section, RelocationSection) or section["sh_info"] != idx:
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                offset = rel["r_offset"]
                if not start <= offset < start + size:
                    continue
                if table.get_symbol(rel["r_info_sym"]).name != "gh_msgq_register":
                    continue
                for pos in range(offset - 4, max(start - 1, offset - 64), -4):
                    word = struct.unpack_from("<I", code, pos)[0]
                    if word & 0xffe0001f == 0x52800000:
                        return (word >> 5) & 0xffff
    raise ValueError("No immediate w0 argument found before gh_msgq_register")

p = argparse.ArgumentParser(description=__doc__)
for name in ("stock", "candidate", "smcinvoke-provider", "queue-header"):
    p.add_argument("--" + name, type=Path, required=True)
a = p.parse_args()
stock = versions(a.stock, "--show-modversions")
candidate = versions(a.candidate, "--show-modversions")
provider = versions(a.smcinvoke_provider, "--show-exports")
match = re.search(r"GH_MSGQ_LABEL_SMMU_PROXY\s*=\s*(0x[0-9a-fA-F]+|\d+)", a.queue_header.read_text())
if not match:
    raise ValueError("Missing explicit queue label")
label = int(match.group(1), 0)
immediate = label_argument(a.stock)
smc = {"stock_import": stock.get("get_client_env_object"),
       "candidate_import": candidate.get("get_client_env_object"),
       "provider_export": provider.get("get_client_env_object")}
ok = label == immediate and None not in smc.values() and len(set(smc.values())) == 1
print(json.dumps({"match": ok, "stock_register_w0_immediate": immediate, "header_label": label,
                  "smcinvoke": smc, "other_provider_ownership_verified": False, "hardware_tested": False,
                  "sha256": {n: hashlib.sha256(v.read_bytes()).hexdigest() for n,v in vars(a).items()}},
                 indent=2, sort_keys=True))
if not ok:
    raise SystemExit(1)
