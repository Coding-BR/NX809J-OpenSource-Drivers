#!/usr/bin/env python3
"""Execute the selected ARM64 MAC routine with synthetic kernel services."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STUB, MEM, STACK, STOP = 0x5000000, 0x6000000, 0x6100000, 0x6200000
MASK = (1 << 64) - 1
KNOWN = {"request_firmware", "firmware_request_nowarn", "hdd_firmware_request_nowarn",
         "release_firmware", "__qdf_mem_malloc", "__qdf_mem_free", "qdf_mem_copy",
         "qdf_mem_set", "sscanf", "hex2bin", "qdf_trace_msg", "hdd_populate_random_mac_addr",
         "sme_set_custom_mac_addr", "__stack_chk_fail", "strncmp", "memcpy", "memset",
         "strlen", "strnchr"}


class Emulator:
    def __init__(self, path, function="hdd_update_mac_config", helpers=None, services=None):
        self.uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        for base, size in ((STUB, 0x10000), (MEM, 0x10000), (STACK, 0x4000), (STOP, 0x1000)):
            self.uc.mem_map(base, size)
        self.names, self.external = {}, {}
        with path.open("rb") as f:
            elf = ELFFile(f)
            assert elf["e_machine"] == "EM_AARCH64" and elf["e_type"] == "ET_REL"
            sections = list(elf.iter_sections())
            table = elf.get_section_by_name(".symtab")
            bases = {}
            next_base = 0x100000
            for idx, sec in enumerate(sections):
                if not sec["sh_flags"] & 2 or not sec["sh_size"]:
                    continue
                size = (sec["sh_size"] + 4095) & ~4095
                assert next_base + size < STUB
                bases[idx] = next_base
                self.uc.mem_map(next_base, size)
                if sec["sh_type"] != "SHT_NOBITS":
                    self.uc.mem_write(next_base, sec.data())
                next_base += size
            def address(sym):
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if sym.name not in self.external:
                        addr = STUB + 16 * len(self.external)
                        assert addr < STUB + 0x10000
                        self.external[sym.name] = addr
                        self.names[addr] = sym.name
                    return self.external[sym.name]
                if idx == "SHN_ABS":
                    return sym["st_value"]
                return bases[idx] + sym["st_value"]
            wanted = set(helpers if helpers is not None else
                         ("i_trim", "get_next_line", "update_mac_from_string"))
            service_names = KNOWN if services is None else services
            wanted.update(service_names)
            wanted.add(function)
            string_table = sections[table["sh_link"]].data()
            found = {}
            for i, (offset, *_rest) in enumerate(struct.iter_unpack("<IBBHQQ", table.data())):
                end = string_table.index(b"\0", offset)
                name = string_table[offset:end].decode()
                if name in wanted:
                    found.setdefault(name, []).append(table.get_symbol(i))
            symbols = found.get(function, [])
            assert len(symbols) == 1
            fn = symbols[0]
            self.start, self.end = address(fn), address(fn) + fn["st_size"]
            idx = fn["st_shndx"]
            selected = [fn]
            for helper in (helpers if helpers is not None else
                           ("i_trim", "get_next_line", "update_mac_from_string")):
                selected.extend(s for s in found.get(helper, [])
                                if s["st_shndx"] == idx and s["st_size"])
            self.ranges = [(address(s), address(s) + s["st_size"]) for s in selected]
            offsets = [(s["st_value"], s["st_value"] + s["st_size"]) for s in selected]
            for name in service_names:
                for sym in found.get(name, []):
                    if isinstance(sym["st_shndx"], int) and sym["st_shndx"] in bases:
                        self.names[address(sym)] = name
            for sec in sections:
                if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] != idx:
                    continue
                for pos, info, add in struct.iter_unpack("<QQq", sec.data()):
                    if not any(lo <= pos < hi for lo, hi in offsets):
                        continue
                    typ, symidx = info & 0xffffffff, info >> 32
                    if not typ:
                        continue
                    pc = bases[idx] + pos
                    target = address(table.get_symbol(symidx)) + add
                    if typ == 257:
                        self.u64(pc, target)
                        continue
                    word = self.read(pc, 4)
                    if typ in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif typ == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif typ == 277:
                        word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                    elif typ in (278, 284, 285, 286):
                        shift = {278: 0, 284: 1, 285: 2, 286: 3}[typ]
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError("Unsupported relocation " + str(typ))
                    self.put(pc, struct.pack("<I", word))
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        self.u64(MEM + 0x8000 + 0x710, 0x123456789abcdef0)
        self.uc.hook_add(UC_HOOK_CODE, self.hook)

    def put(self, ptr, data):
        self.uc.mem_write(ptr, data)

    def read(self, ptr, n):
        return int.from_bytes(self.uc.mem_read(ptr, n), "little")

    def u64(self, ptr, value):
        self.put(ptr, struct.pack("<Q", value & MASK))

    def string(self, ptr):
        result = bytearray()
        for n in range(4096):
            byte = self.read(ptr + n, 1)
            if not byte:
                return bytes(result)
            result.append(byte)
        raise ValueError("Unterminated test string")

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def sscanf(self, data, fmt):
    # Only fixed wifiaddr formats and short synthetic inputs are supported.
        args = [self.x(i) for i in range(2, 8)]
        n, pos = 0, 0
        for token in re.findall(rb"%[0-9]*s|[ \t\n]+|.", fmt):
            if token.startswith(b"%"):
                width = int(token[1:-1] or b"4096")
                m = re.match(rb"\S{1,%d}" % width, data[pos:].lstrip())
                pos += len(data[pos:]) - len(data[pos:].lstrip())
                if not m:
                    break
                value = m[0]
                if len(value) > 2:
                    raise ValueError("Test would overflow stock sscanf buffer")
                self.put(args[n], value + b"\0")
                pos += len(value)
                n += 1
            elif token.isspace():
                while pos < len(data) and data[pos:pos+1].isspace():
                    pos += 1
            elif data[pos:pos+1] == token:
                pos += 1
            else:
                break
        return n

    def hook(self, uc, pc, size, _):
        if any(lo <= pc < hi for lo, hi in self.ranges) or pc == STOP:
            return
        name = self.names.get(pc)
        if name is None:
            raise ValueError(f"Unexpected code outside selected function at {pc:x}")
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("request_firmware", "firmware_request_nowarn", "hdd_firmware_request_nowarn"):
            path = self.string(b).decode()
            self.events.append(("request", path))
            self.u64(a, 0)
            data = (self.case["input"] if path.endswith("wifimac.dat")
                    else self.case.get("standard_input") if path.endswith("wlan_mac.bin")
                    else None)
            if data is not None:
                self.u64(MEM + 0x4100, len(data))
                self.u64(MEM + 0x4108, MEM + 0x4200)
                self.put(MEM + 0x4200, data + b"\0")
                self.u64(a, MEM + 0x4100)
            else:
                result = -2
        elif name == "__qdf_mem_malloc":
            result = 0 if self.case.get("alloc_fail") else MEM + 0x5000
        elif name == "__qdf_mem_free":
            assert a in (0, MEM + 0x5000)
            self.events.append(("free", "null" if a == 0 else "allocated"))
        elif name == "release_firmware":
            self.events.append(("release", a == MEM + 0x4100))
        elif name in ("qdf_mem_copy", "memcpy"):
            self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name in ("qdf_mem_set", "memset"):
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "sscanf":
            result = self.sscanf(self.string(a), self.string(b))
        elif name == "hex2bin":
            raw = bytes(uc.mem_read(b, c * 2))
            for i in range(c):
                try:
                    pair = raw[2*i:2*i+2]
                    if not re.fullmatch(rb"[0-9a-fA-F]{2}", pair):
                        raise ValueError("Invalid hex")
                    value = int(pair, 16)
                except ValueError:
                    result = -22
                    break
                self.put(a + i, bytes([value]))
        elif name == "qdf_trace_msg":
            pass
        elif name == "hdd_populate_random_mac_addr":
            self.events.append(("populate", b & 0xffffffff))
        elif name == "sme_set_custom_mac_addr":
            self.events.append(("custom", bytes(uc.mem_read(a, 6)).hex()))
            result = self.case.get("custom_status", 0)
        elif name == "strncmp":
            x, y = self.string(a)[:c], self.string(b)[:c]
            result = (x > y) - (x < y)
        elif name == "strlen":
            result = len(self.string(a))
        elif name == "strnchr":
            data = bytes(uc.mem_read(a, b))
            index = data.find(bytes([c & 255]))
            result = a + index if index >= 0 and b"\0" not in data[:index] else 0
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failure")
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run(self, case):
        self.case, self.events = case, []
        self.put(MEM, bytes(0x10000))
        self.put(STACK, bytes(0x4000))
        self.u64(MEM + 0x1000 + 0x68, MEM + 0x3000)
        self.u64(MEM + 0x1000 + 0x60, MEM + 0x4000)
        self.put(MEM + 0x3000 + 0xb4, bytes([case.get("enabled", 1)]))
        self.u64(MEM + 0x8000 + 0x710, 0x123456789abcdef0)
        self.uc.reg_write(arm.UC_ARM64_REG_X0, MEM + 0x1000)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.start, STOP, count=50000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        observation = {"status": self.x(0) & 0xffffffff, "events": self.events,
                "provisioned": bytes(self.uc.mem_read(MEM + 0x1000 + 0xeaf, 6)).hex(),
                "count": self.read(MEM + 0x1000 + 0xf04, 4)}
        if case.get("capture_addresses"):
            observation["address_bytes"] = bytes(
                self.uc.mem_read(MEM + 0x1000 + 0xeaf, 42)).hex()
        return observation


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = {
        "disabled": {"input": None, "enabled": 0},
        "missing": {"input": None},
        "empty": {"input": b""},
        "valid": {"input": b"wifiaddr: 0x02 0x11 0x22 0x33 0x44 0x55\n"},
        "zero": {"input": b"wifiaddr: 0x00 0x00 0x00 0x00 0x00 0x00\n"},
        "invalid_hex": {"input": b"wifiaddr: 0x02 0x11 0xGG 0x33 0x44 0x55\n"},
        "short": {"input": b"wifiaddr: 0x02 0x11\n"},
        "allocation_failure": {"input": b"wifiaddr: 0x02 0x11 0x22 0x33 0x44 0x55\n", "alloc_fail": True},
        "custom_failure": {"input": b"wifiaddr: 0x02 0x11 0x22 0x33 0x44 0x55\n", "custom_status": 16},
    }
    units = [Emulator(path) for path in (a.stock, a.candidate)]
    results = {}
    expected = {"disabled": (16, 0), "missing": (16, 0), "empty": (16, 0),
                "valid": (0, 1), "zero": (16, 0), "invalid_hex": (16, 0),
                "short": (16, 0), "allocation_failure": (2, 0),
                "custom_failure": (16, 1)}
    for name, case in cases.items():
        stock, candidate = (unit.run(case) for unit in units)
        for observation in (stock, candidate):
            assert (observation["status"], observation["count"]) == expected[name], name
            requests = [event[1] for event in observation["events"] if event[0] == "request"]
            expected_paths = [] if name == "disabled" else ["wlan/qca_cld/peach_v2/wifimac.dat"]
            if name in ("missing", "empty"):
                expected_paths.append("wlan/qca_cld/peach_v2/wlan_mac.bin")
            assert requests == expected_paths, name
            if name in ("valid", "custom_failure"):
                assert observation["provisioned"] == "021122334455", name
                assert ("populate", 6) in observation["events"], name
                assert ("custom", "021122334455") in observation["events"], name
        same_events = stock["events"] == candidate["events"]
        same_mac = stock["provisioned"] == candidate["provisioned"]
        assert same_mac, name
        if name == "allocation_failure":
            expected_events = list(stock["events"])
            expected_events.remove(("free", "null"))
            assert expected_events == candidate["events"], name
        else:
            assert same_events, name
        results[name] = {
            "status": [stock["status"], candidate["status"]],
            "provisioned_count": [stock["count"], candidate["count"]],
            "provisioned_matches": same_mac, "events_match": same_events,
            "stock_event_kinds": [event[0] for event in stock["events"]],
            "candidate_event_kinds": [event[0] for event in candidate["events"]],
            "stock_frees_null": ("free", "null") in stock["events"],
        }
    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()
    print(json.dumps({
        "scope": "ARM64 hdd_update_mac_config with synthetic inputs and mocked services",
        "stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
        "limitations": [
            "Only the selected function executes. MAC population and SME are mocked.",
            "The standard firmware fallback is modeled as missing.",
            "The stack starts zeroed. Short input may behave differently on a real kernel.",
            "Context offsets are inferred from disassembly and shared by both test fixtures.",
            "The sscanf mock rejects tokens longer than two bytes to avoid overflowing stock buffers.",
            "No kernel, firmware or hardware is exercised."
        ], "cases": results}, indent=2))


if __name__ == "__main__":
    main()
