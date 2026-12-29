#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run two compiled mac80211 callbacks in Unicorn with synthetic kernel services."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, STUB, DATA, STACK, STOP = 0x100000, 0x180000, 0x200000, 0x300000, 0x400000
MASK = (1 << 64) - 1
SERVICES = {"ieee80211_vif_set_links": STUB, "__traceiter_drv_get_txpower": STUB + 16,
            "preempt_schedule_notrace": STUB + 32, "driver_get_txpower": STUB + 48,
            "__cpu_online_mask": DATA + 0x30000}


def field(path, typename, name):
    text = subprocess.check_output(["pahole", "-C", typename, str(path)], text=True,
                                   stderr=subprocess.DEVNULL)
    pattern = r"\(\*" + re.escape(name) + r"\)|\b" + re.escape(name) + r"(?:\[\])?\s*(?:__attribute__.*)?;"
    offsets = []
    for line in text.splitlines():
        if re.search(pattern, line):
            match = re.search(r"/\*\s*(\d+)\s+(\d+)\s*\*/", line)
            if match:
                offsets.append(int(match[1]))
    if len(offsets) != 1:
        raise ValueError(f"Cannot determine {typename}.{name}: {offsets}")
    return offsets[0]


def load_function(path, name, trace_enabled=False):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or elf["e_type"] != "ET_REL" or not elf.little_endian:
            raise ValueError("Expected AArch64 little-endian relocatable ELF")
        table = elf.get_section_by_name(".symtab")
        found = [s for s in table.get_symbol_by_name(name) or []
                 if s["st_info"]["type"] == "STT_FUNC" and s["st_size"]]
        if len(found) != 1:
            raise ValueError("Expected one function " + name)
        sym = found[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        body = bytearray(elf.get_section(idx).data()[start:start + size])
        for sec in elf.iter_sections():
            if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                continue
            for rel in sec.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                target_name = table.get_symbol(rel["r_info_sym"]).name
                if target_name not in SERVICES or rel["r_addend"]:
                    raise ValueError(f"Unsupported target {target_name}")
                target, pc, typ = SERVICES[target_name], CODE + pos, rel["r_info_type"]
                word = struct.unpack_from("<I", body, pos)[0]
                if typ == 283:
                    delta = target - pc
                    if delta % 4 or not -(1 << 27) <= delta < (1 << 27):
                        raise ValueError("CALL26 out of range")
                    word = (word & ~0x3ffffff) | ((delta >> 2) & 0x3ffffff)
                elif typ == 275:
                    delta = (target >> 12) - (pc >> 12)
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif typ == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                else:
                    raise ValueError(f"Unsupported relocation {typ}")
                struct.pack_into("<I", body, pos, word)
        if trace_enabled:
            table_sec = elf.get_section_by_name(".rela__jump_table")
            if not table_sec:
                raise ValueError("Missing jump table")
            entries = defaultdict(dict)
            for rel in table_sec.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                entries[rel["r_offset"] // 16 * 16][rel["r_offset"] % 16] = (
                    sym["st_shndx"], sym["st_value"] + rel["r_addend"], sym.name)
            matches = []
            for entry in entries.values():
                if set(entry) != {0, 4, 8} or entry[8][2] != "__tracepoint_drv_get_txpower":
                    continue
                code_idx, code_pos, _ = entry[0]
                target_idx, target_pos, _ = entry[4]
                if code_idx == idx and target_idx == idx and start <= code_pos < start + size:
                    matches.append((code_pos - start, target_pos - start))
            if len(matches) != 1:
                raise ValueError("Expected one get_txpower trace jump")
            pos, dest = matches[0]
            if struct.unpack_from("<I", body, pos)[0] != 0xd503201f or not 0 <= dest < size:
                raise ValueError("Unexpected static branch layout")
            struct.pack_into("<I", body, pos, 0x14000000 | (((dest - pos) >> 2) & 0x3ffffff))
        return bytes(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True, help="Candidate ELF with DWARF")
    args = parser.parse_args()
    layout = {}
    for typename, names in {
        "wiphy": ["priv"], "ieee80211_local": ["hw", "ops", "emulate_chanctx"],
        "ieee80211_hw": ["conf"], "ieee80211_conf": ["power_level"],
        "ieee80211_sub_if_data": ["wdev", "flags", "vif"],
        "ieee80211_vif": ["bss_conf"], "ieee80211_bss_conf": ["txpower"],
        "ieee80211_ops": ["get_txpower"], "wireless_dev": ["valid_links"],
    }.items():
        for name in names:
            layout[typename + "." + name] = field(args.candidate, typename, name)
    def off(name):
        return layout[name]
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for base, size in ((CODE, 0x10000), (STUB, 0x10000), (DATA, 0x40000),
                       (STACK, 0x10000), (STOP, 0x1000)):
        uc.mem_map(base, size)
    def write(addr, value, size):
        uc.mem_write(addr, (value & ((1 << (size * 8)) - 1)).to_bytes(size, "little"))
    def read(addr, size):
        return int.from_bytes(uc.mem_read(addr, size), "little")
    events = []
    driver_status = 0
    def reg(n):
        return uc.reg_read(arm.UC_ARM64_REG_X0 + n)
    def hook(engine, pc, size, _):
        if not STUB <= pc < STUB + 0x10000:
            return
        name = next((n for n, addr in SERVICES.items() if addr == pc), None)
        if name == "ieee80211_vif_set_links":
            events.append([name, reg(0), reg(1), reg(2)])
        elif name == "driver_get_txpower":
            events.append([name, reg(0), reg(1)])
            write(reg(2), 23, 4)
            uc.reg_write(arm.UC_ARM64_REG_X0, driver_status & MASK)
        elif name == "__traceiter_drv_get_txpower":
            events.append([name, reg(1), reg(2), reg(3) & 0xffffffff, reg(4) & 0xffffffff])
        elif name == "preempt_schedule_notrace":
            events.append([name])
        else:
            raise ValueError(f"Unexpected service at {pc:x}")
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))
    uc.hook_add(UC_HOOK_CODE, hook)
    # CFI type hash used by the selected compiled indirect call.
    write(SERVICES["driver_get_txpower"] - 4, 0xcf475333, 4)
    phy, sdata, ops, output, task = DATA, DATA + 0x10000, DATA + 0x20000, DATA + 0x28000, DATA + 0x29000
    local = phy + off("wiphy.priv")
    wdev = sdata + off("ieee80211_sub_if_data.wdev")
    def run(name, trace_enabled=False):
        body = load_function(args.candidate, name, trace_enabled)
        uc.mem_write(CODE, body)
        uc.ctl_remove_cache(CODE, CODE + 0x10000)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xff00)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, task)
        for n, value in enumerate(values):
            uc.reg_write(arm.UC_ARM64_REG_X0 + n, value & MASK)
        events.clear()
        uc.emu_start(CODE, STOP, count=1000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Function did not return")
        return reg(0) & 0xffffffff
    # Set up each input explicitly.
    write(wdev + off("wireless_dev.valid_links"), 0x89, 2)
    values = [phy, wdev, 3]
    run("ieee80211_del_intf_link")
    assert events == [["ieee80211_vif_set_links", sdata, 0x81, 0]]
    assert read(wdev + off("wireless_dev.valid_links"), 2) == 0x89
    passed = ["link mask passed to cleanup; original bitmap preserved"]
    write(local + off("ieee80211_local.ops"), ops, 8)
    write(ops + off("ieee80211_ops.get_txpower"), SERVICES["driver_get_txpower"], 8)
    flag_addr = sdata + off("ieee80211_sub_if_data.flags")
    emulate_addr = local + off("ieee80211_local.emulate_chanctx")
    power_addr = (sdata + off("ieee80211_sub_if_data.vif") + off("ieee80211_vif.bss_conf")
                  + off("ieee80211_bss_conf.txpower"))
    hw_power = local + off("ieee80211_local.hw") + off("ieee80211_hw.conf") + off("ieee80211_conf.power_level")
    values = [phy, wdev, output]
    write(flag_addr, 0, 4)
    write(emulate_addr, 1, 1)
    write(hw_power, 19, 4)
    assert run("ieee80211_get_tx_power") == 0 and read(output, 4) == 19 and not events
    passed.append("stopped interface uses emulated channel power")
    write(emulate_addr, 0, 1)
    write(power_addr, -2147483648, 4)
    assert run("ieee80211_get_tx_power") == (-22 & 0xffffffff) and not events
    write(power_addr, 17, 4)
    assert run("ieee80211_get_tx_power") == 0 and read(output, 4) == 17 and not events
    passed.append("interface power and unset error")
    write(flag_addr, 1 << 5, 4)
    assert run("ieee80211_get_tx_power") == 0 and read(output, 4) == 23
    assert events == [["driver_get_txpower", local, sdata + off("ieee80211_sub_if_data.vif")]]
    passed.append("active interface calls driver")
    driver_status = -5
    assert run("ieee80211_get_tx_power") == (-5 & 0xffffffff)
    passed.append("driver error propagated")
    driver_status = 0
    write(SERVICES["__cpu_online_mask"], 1, 8)
    assert run("ieee80211_get_tx_power", trace_enabled=True) == 0 and read(output, 4) == 23
    assert [e[0] for e in events] == ["driver_get_txpower", "__traceiter_drv_get_txpower",
                                      "preempt_schedule_notrace"]
    assert events[1][1:] == [local, sdata, 23, 0]
    assert read(task + 16, 4) == 0
    write(SERVICES["__cpu_online_mask"], 0, 8)
    passed.append("tracepoint and preemption bookkeeping")
    write(ops + off("ieee80211_ops.get_txpower"), 0, 8)
    assert run("ieee80211_get_tx_power") == 0 and read(output, 4) == 17 and not events
    passed.append("missing driver callback falls back")
    print(json.dumps({"scope": "Candidate ARM64 instructions in Unicorn with synthetic memory "
                     "and mocked driver, link, trace and scheduling services. No device or firmware execution.",
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "layout_from_candidate_dwarf": layout, "passed": passed}, indent=2))


if __name__ == "__main__":
    main()
