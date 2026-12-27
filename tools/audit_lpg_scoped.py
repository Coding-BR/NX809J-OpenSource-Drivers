#!/usr/bin/env python3
"""Check the specific LPG branch-merge difference and selected ELF data offline."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from compare_ledtrig_functions import inspect as functions
from compare_module_runtime import inspect as relocations, compare_contents, named_objects
from audit_offline_candidate import versions, exports, verify_signature, build_id, run
from compare_lpg_unwind import compare as compare_unwind

INSERT = 0x9a4
MOV_W24_W0 = 0x2a0003f8

def require(condition, message):
    if not condition:
        raise ValueError(message)

def text(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        require(elf["e_machine"] == "EM_AARCH64" and elf.little_endian, "Expected AArch64")
        section = elf.get_section_by_name(".text")
        idx = elf.get_section_index(".text")
        symbols = elf.get_section_by_name(".symtab")
        funcs = {s.name: (s["st_value"], s["st_size"]) for s in symbols.iter_symbols()
                 if s["st_shndx"] == idx and s["st_info"]["type"] == "STT_FUNC" and s["st_size"]}
        return section.data(), funcs

def word(data, p):
    require(0 <= p <= len(data) - 4 and p % 4 == 0, "Invalid instruction address")
    return struct.unpack_from("<I", data, p)[0]

def branch(w, pc):
    for mask, opcode, bits, shift in (
        (0x7c000000, 0x14000000, 26, 0), (0xff000010, 0x54000000, 19, 5),
        (0x7e000000, 0x34000000, 19, 5), (0x7e000000, 0x36000000, 14, 5)):
        if w & mask == opcode:
            field = (w >> shift) & ((1 << bits) - 1)
            value = field - (1 << bits) if field & (1 << (bits - 1)) else field
            return w & ~(((1 << bits) - 1) << shift), pc + value * 4
    return None

def check_code(stock, candidate):
    a, af = text(stock)
    b, bf = text(candidate)
    require(af.keys() == bf.keys(), "Different text function names")
    start, size = bf["lpg_probe"]
    old_start, old_size = af["lpg_probe"]
    require(old_size == size + 4 and INSERT + 8 < size, "Unexpected probe layout")

    def translate(p):
        if start <= p < start + size:
            return old_start + p - start + (4 if p - start >= INSERT else 0)
        for name, (v, z) in bf.items():
            if v <= p < v + z:
                return af[name][0] + p - v
        return None

    def same_target(c, s):
        if translate(c) == s:
            return True
        # The compiler shares an identical mov-and-branch return block.
        if word(b, c) != MOV_W24_W0 or word(a, s) != MOV_W24_W0:
            return False
        cb, sb = branch(word(b, c + 4), c + 4), branch(word(a, s + 4), s + 4)
        return bool(cb and sb and cb[0] == sb[0] == 0x14000000 and translate(cb[1]) == sb[1])

    for off in range(0, size, 4):
        cp = start + off
        sp = old_start + off + (4 if off >= INSERT else 0)
        cw, sw = word(b, cp), word(a, sp)
        if off == INSERT:
            cb = branch(cw, cp)
            require(cb and cb[0] == 0x14000000, "Expected branch to shared return")
            target = cb[1]
            require(word(b, target) == word(a, sp - 4) == MOV_W24_W0, "Different return move")
            cn, sn = branch(word(b, target + 4), target + 4), branch(sw, sp)
            require(cn and sn and cn[0] == sn[0] == 0x14000000
                    and translate(cn[1]) == sn[1], "Different return destination")
            continue
        cb, sb = branch(cw, cp), branch(sw, sp)
        require((not cb and not sb and cw == sw) or
                (cb and sb and cb[0] == sb[0] and same_target(cb[1], sb[1])),
                f"Probe instruction mismatch at {off:x}")
    for name, (cp, length) in bf.items():
        if name == "lpg_probe":
            continue
        sp, old_length = af[name]
        require(length == old_length, f"Different size for {name}")
        for off in range(0, length, 4):
            cw, sw = word(b, cp + off), word(a, sp + off)
            cb, sb = branch(cw, cp + off), branch(sw, sp + off)
            require((not cb and not sb and cw == sw) or
                    (cb and sb and cb[0] == sb[0] and same_target(cb[1], sb[1])),
                    f"Instruction mismatch in {name}+{off:x}")
    return len(bf), size // 4

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate", "certificate", "symbol-map", "host-result"):
        p.add_argument("--" + n, type=Path, required=True)
    args = p.parse_args()
    verify_signature(args.candidate, args.certificate)
    require(versions(args.stock) == versions(args.candidate), "Version CRCs differ")
    require(exports(args.stock) == exports(args.candidate), "Exports differ")
    sm = run("modinfo", "-F", "vermagic", str(args.stock)).partition(" ")[2]
    cm = run("modinfo", "-F", "vermagic", str(args.candidate)).partition(" ")[2]
    require(sm == cm and sm, "Vermagic flags differ")
    host = args.host_result.read_text().strip()
    require(host == "PASS: 8 simulated LPG frequency checks", "Host test failed")
    aliases = json.loads(args.symbol_map.read_text())
    sf, cf = functions(args.stock), functions(args.candidate)
    require(sf.keys() == cf.keys(), "Different function names")
    exact = [n for n in sf if sf[n]["raw_sha256"] == cf[n]["raw_sha256"]]
    require(set(sf) - set(exact) == {"lpg_probe"}, "Unexpected function byte differences")
    text_funcs, probe_instructions = check_code(args.stock, args.candidate)
    unwind = compare_unwind(args.stock, args.candidate)
    sr, cr = relocations(args.stock), relocations(args.candidate, aliases)
    def remap(identity):
        m = re.fullmatch(r"lpg_probe\+([0-9a-f]+)", identity)
        return f"lpg_probe+{int(m[1], 16) + 4:x}" if m and int(m[1], 16) >= INSERT else identity
    for name in sr:
        mapped = sorted((remap(a), kind, remap(target)) for a, kind, target in cr[name])
        require(sr[name] == mapped, "Relocations differ in " + name)
    ro, rc = named_objects(args.stock, ".rodata"), named_objects(args.candidate, ".rodata", aliases)
    require(ro["objects"] == rc["objects"] and ro["prefix"] == rc["prefix"]
            and ro["suffix"] == rc["suffix"], "Named rodata differs")
    contents = compare_contents(args.stock, args.candidate)
    require(all(v for k, v in contents.items() if k not in (".text", ".rodata", ".init.eh_frame")),
            "Unexpected section difference")
    report = {
        "status": "OFFLINE_SCOPED_MATCH",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_signed_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "certificate_sha256": hashlib.sha256(args.certificate.read_bytes()).hexdigest(),
        "candidate_build_id": build_id(args.candidate),
        "version_entries": len(versions(args.stock)), "export_entries": len(exports(args.stock)),
        "function_entries": len(sf), "identical_function_bytes": len(exact),
        "text_functions_control_flow_checked": text_funcs,
        "probe_candidate_instructions_checked": probe_instructions,
        "named_rodata_objects": len(ro["objects"]),
        "rodata_zero_padding_bytes": {"stock": ro["padding_size"], "candidate": rc["padding_size"]},
        "selected_relocations_match_after_mapping": True,
        "selected_content_comparisons": contents,
        "unwind_byte_equal": contents.get(".init.eh_frame"),
        "unwind_semantic_comparison": unwind,
        "host_result": host, "cms_verified": True,
        "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False,
        "limits": "One shared return block is checked by instruction and branch mapping. Unwind bytes differ; decoded CFA, register and return-address signing rules match at mapped instruction positions."
    }
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
