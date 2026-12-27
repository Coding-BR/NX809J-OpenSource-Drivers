#!/usr/bin/env python3
"""Compare local panel notifier modules with synthetic registrations and events."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm


def exercise(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = elf.get_section_by_name(".symtab")
        def symbol(name):
            found = syms.get_symbol_by_name(name)
            if not found:
                raise ValueError("Missing " + name)
            return found[0]
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        base = lambda i: 0x10000000 + i * 0x100000
        mapped, calls = set(), {}
        def map_section(i):
            if i in mapped:
                return
            sec = elf.get_section(i)
            size = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if size > 0x100000:
                raise ValueError("Section too large")
            uc.mem_map(base(i), size)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(i), sec.data())
            mapped.add(i)
        text = elf.get_section_index(".text")
        map_section(text)
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != text:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                loc = base(text) + rel["r_offset"]
                sym = table.get_symbol(rel["r_info_sym"])
                kind, idx = rel["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind not in (282, 283):
                        raise ValueError("Unexpected external relocation " + sym.name)
                    calls[loc] = sym.name
                    continue
                if not isinstance(idx, int):
                    raise ValueError("Unsupported relocation target")
                map_section(idx)
                target = base(idx) + sym["st_value"] + rel["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind in (284, 285, 286):
                    shift = {284: 1, 285: 2, 286: 3}[kind]
                    word = (word & ~(0xfff << 10)) | (((target & 0xfff) >> shift) << 10)
                else:
                    raise ValueError("Unsupported relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        entries = symbol("panel_event_notifier_entries")
        entry_base = base(entries["st_shndx"]) + entries["st_value"]
        uc.mem_map(0x200000, 0x10000)
        uc.mem_map(0x500000, 0x1000)
        callback = 0x500004
        uc.mem_write(callback - 4, struct.pack("<II", 0x40116f97, 0xd65f03c0))
        panel, other_panel, notification = 0x201000, 0x201100, 0x202000
        events, locked = [], False
        def hook(machine, address, _size, _data):
            nonlocal locked
            if address == callback:
                args = [machine.reg_read(r) for r in (arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2)]
                if locked:
                    raise ValueError("Callback invoked with mutex held")
                events.append(["callback", *args])
                machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))
            elif address in calls:
                name = calls[address]
                if name == "mutex_lock":
                    if locked:
                        raise ValueError("Recursive lock")
                    locked = True
                elif name == "mutex_unlock":
                    if not locked:
                        raise ValueError("Unlock without lock")
                    locked = False
                elif name == "_printk":
                    events.append(["printk"])
                else:
                    raise ValueError("Unexpected call " + name)
                machine.reg_write(arm.UC_ARM64_REG_X0, 0)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        def call(name, args, returns=True):
            fn = symbol(name)
            for reg, value in zip((arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2,
                                   arm.UC_ARM64_REG_X3, arm.UC_ARM64_REG_X4), args):
                uc.reg_write(reg, value)
            uc.reg_write(arm.UC_ARM64_REG_SP, 0x20f000)
            uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
            events.clear()
            uc.emu_start(base(fn["st_shndx"]) + fn["st_value"], 0x400000, count=10000)
            if locked:
                raise ValueError("Mutex left locked")
            result = uc.reg_read(arm.UC_ARM64_REG_X0) if returns else None
            if result is not None and entry_base <= result < entry_base + entries["st_size"]:
                result = "entry:" + str((result - entry_base) // 32)
            elif result is not None and result >= (1 << 64) - 4095:
                result -= 1 << 64
            return {"return": result, "events": list(events)}
        def notify(tag, target):
            uc.mem_write(notification, struct.pack("<I", 1) + b"\0" * 12 + struct.pack("<Q", target))
            return call("panel_event_notification_trigger", [tag, notification], False)
        results = {}
        reg = "panel_event_notifier_register"
        unreg = "panel_event_notifier_unregister"
        results["invalid_tag"] = call(reg, [0, 0, panel, callback, 10])
        results["invalid_client"] = call(reg, [1, 4, panel, callback, 10])
        results["null_callback"] = call(reg, [1, 0, panel, 0, 10])
        results["register"] = call(reg, [1, 0, panel, callback, 10])
        results["duplicate"] = call(reg, [1, 0, panel, callback, 10])
        results["other_client"] = call(reg, [2, 1, panel, callback, 20])
        results["primary"] = notify(1, panel)
        results["secondary"] = notify(2, panel)
        results["other_panel"] = notify(1, other_panel)
        results["unregister"] = call(unreg, [entry_base], False)
        results["after_unregister"] = notify(1, panel)
        results["null_unregister"] = call(unreg, [0], False)
        return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = (exercise(path) for path in (a.stock, a.candidate))
    expected = {"invalid_tag": -22, "invalid_client": -22, "null_callback": -22,
                "register": "entry:0", "duplicate": -17, "other_client": "entry:1"}
    valid = all(old[k]["return"] == v for k, v in expected.items())
    valid &= any(e[0] == "callback" and e[-1] == 10 for e in old["primary"]["events"])
    valid &= any(e[0] == "callback" and e[-1] == 20 for e in old["secondary"]["events"])
    valid &= not any(e[0] == "callback" for k in ("other_panel", "after_unregister") for e in old[k]["events"])
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    passed = old == new and valid
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": passed, "case_count": len(old), "stock": old, "candidate": new}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
