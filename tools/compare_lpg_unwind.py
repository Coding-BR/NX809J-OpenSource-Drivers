#!/usr/bin/env python3
"""Compare AArch64 unwind rules for the verified LPG instruction mapping."""
import argparse
from io import BytesIO
import json

from elftools.dwarf.callframe import CIE, FDE, CallFrameInfo
from elftools.dwarf.constants import DW_CFA
from elftools.dwarf.structs import DWARFStructs
from elftools.elf.elffile import ELFFile

INSERT = 0x9a4

def require(condition, message):
    if not condition:
        raise ValueError(message)

def frames(path):
    result = {}
    with open(path, "rb") as f:
        elf = ELFFile(f)
        require(elf["e_machine"] == "EM_AARCH64" and elf.little_endian, "Expected AArch64")
        section = elf.get_section_by_name(".init.eh_frame")
        relsec = elf.get_section_by_name(".rela.init.eh_frame")
        symbols = elf.get_section(relsec["sh_link"])
        rel = {r["r_offset"]: r for r in relsec.iter_relocations()}
        funcs = {}
        for sym in elf.get_section_by_name(".symtab").iter_symbols():
            if sym["st_info"]["type"] == "STT_FUNC" and sym["st_size"]:
                key = (sym["st_shndx"], sym["st_value"])
                require(key not in funcs, "Aliased function")
                funcs[key] = (sym.name, sym["st_size"])
        data = section.data()
        parser = CallFrameInfo(BytesIO(data), len(data), 0,
                               DWARFStructs(little_endian=True, dwarf_format=32, address_size=8),
                               for_eh_frame=True)
        cies = []
        for entry in parser.get_entries():
            if isinstance(entry, CIE):
                cies.append(data[entry.offset:entry.offset + entry["length"] + 4])
                require(not any(i.opcode == DW_CFA.AARCH64_negate_ra_state for i in entry.instructions),
                        "Unexpected CIE return-address state")
                continue
            require(isinstance(entry, FDE), "Unexpected frame entry")
            relocation = rel[entry.offset + 8]
            require(relocation["r_info_type"] == 261, "Unexpected FDE relocation")
            symbol = symbols.get_symbol(relocation["r_info_sym"])
            name, size = funcs[(symbol["st_shndx"], symbol["st_value"] + relocation["r_addend"])]
            require(size == entry["address_range"] and size % 4 == 0, "Unexpected function range")
            require(name not in result, "Duplicate FDE")
            base = entry["initial_location"]
            rows = [(r["pc"] - base, repr(r.get("cfa")),
                     tuple(sorted((k, repr(v)) for k, v in r.items() if isinstance(k, int))))
                    for r in entry.get_decoded().table]
            pc, ra, stack, states = 0, 0, [], [(0, 0)]
            for ins in entry.instructions:
                op = ins.opcode
                if op in (DW_CFA.advance_loc, DW_CFA.advance_loc1, DW_CFA.advance_loc2, DW_CFA.advance_loc4):
                    pc += ins.args[0] * entry.cie["code_alignment_factor"]
                elif op == DW_CFA.set_loc:
                    raise ValueError("Unexpected absolute CFI location")
                elif op == DW_CFA.AARCH64_negate_ra_state:
                    ra ^= 1
                    states.append((pc, ra))
                elif op == DW_CFA.remember_state:
                    stack.append(ra)
                elif op == DW_CFA.restore_state:
                    ra = stack.pop()
                    states.append((pc, ra))
            def state_at(offset, rows=rows, states=states):
                row = next(r for r in reversed(rows) if r[0] <= offset)
                ra_state = next(r[1] for r in reversed(states) if r[0] <= offset)
                return row[1:], ra_state
            result[name] = (size, state_at)
        require(len(cies) == 1, "Expected one CIE")
    return result, cies[0]

def compare(stock, candidate):
    old, old_cie = frames(stock)
    new, new_cie = frames(candidate)
    require(old.keys() == new.keys() and old_cie == new_cie, "Frame names or CIE differ")
    count = 0
    for name, (size, state) in new.items():
        old_size, old_state = old[name]
        require(old_size == size + (4 if name == "lpg_probe" else 0), "Unexpected size for " + name)
        for off in range(0, size, 4):
            mapped = off + (4 if name == "lpg_probe" and off >= INSERT else 0)
            require(state(off) == old_state(mapped), f"Unwind mismatch in {name}+{off:x}")
            if name == "lpg_probe" and off == INSERT:
                require(state(off) == old_state(off), "Shared return unwind differs")
            count += 1
    return {"match": True, "frames": len(new), "instruction_positions_checked": count,
            "checks": ["CIE bytes", "CFA and register rules", "AArch64 return-address signing state"],
            "mapping": "LPG shared return mapping checked separately by audit_lpg_scoped.py"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    a = p.parse_args()
    print(json.dumps(compare(a.stock, a.candidate), indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
