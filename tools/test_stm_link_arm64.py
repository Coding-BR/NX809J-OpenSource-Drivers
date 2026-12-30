#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare STM link inspection and detach with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {
    "off_stm_source_device_data": 0x390, "off_stm_source_device_link_lock": 0x398,
    "off_stm_source_device_link": 0x3a0, "off_stm_source_device_link_entry": 0x3a8,
    "off_stm_source_device_output": 0x3b8, "off_stm_device_owner": 0x390,
    "off_stm_device_data": 0x3d8, "off_stm_device_link_lock": 0x410,
    "off_stm_output_master": 4, "off_stm_output_channel": 8,
    "off_stm_source_data_unlink": 0x28, "off_stm_data_unlink": 0x40,
    "off_device_init_name": 0x70, "off_device_kobj_name": 0,
}


def verify_layout(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        table = elf.get_section_by_name(".symtab")
        for name, expected in LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            offset = sym["st_value"]
            assert int.from_bytes(data[offset:offset + 8], "little") == expected, name


class LinkModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.output_free = self.symbols["stm_output_free"]
        self.src_unlink, self.stm_unlink = MEM + 0x7000, MEM + 0x7100
        for addr in (self.output_free, self.src_unlink, self.stm_unlink):
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)

    def finish_call(self, result=0):
        self.uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_PC, self.uc.reg_read(arm.UC_ARM64_REG_X30))

    def internal(self, uc, pc, size, ctx):
        if pc == self.output_free:
            assert (self.x(0), self.x(1)) == (self.stm, self.src + 0x3b8)
            self.events.append(("output_free",))
        elif pc == self.src_unlink:
            assert self.x(0) == self.src_data
            self.events.append(("source_unlink",))
        elif pc == self.stm_unlink:
            assert self.x(0) == self.stm_data
            self.events.append(("stm_unlink", self.x(1), self.x(2)))
        else:
            raise AssertionError(pc)
        self.finish_call()

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name in ("_raw_spin_lock", "_raw_spin_unlock"):
            names = {self.src + 0x398: "source", self.stm + 0x410: "stm"}
            assert a in names
            self.events.append((name, names[a]))
        elif name == "__srcu_read_lock":
            assert a == self.symbols["stm_source_srcu"] and not self.srcu
            self.srcu = True
            self.events.append(("srcu_lock",))
            uc.reg_write(arm.UC_ARM64_REG_X0, 1)
        elif name == "__srcu_read_unlock":
            assert a == self.symbols["stm_source_srcu"] and self.srcu and b == 1
            self.srcu = False
            self.events.append(("srcu_unlock",))
        elif name == "sprintf":
            assert a == self.buf and self.string(b) == b"%s\n" and self.srcu
            data = self.string(c) + b"\n"
            self.put(a, data + b"\0")
            self.events.append(("format", data.decode()))
            uc.reg_write(arm.UC_ARM64_REG_X0, len(data))
        elif name == "ktime_get_mono_fast_ns":
            self.events.append(("clock",))
            uc.reg_write(arm.UC_ARM64_REG_X0, 123456)
        elif name == "__pm_runtime_suspend":
            assert a == self.stm and b == 13
            self.events.append(("runtime_suspend",))
        elif name == "module_put":
            assert a == self.owner
            self.events.append(("module_put",))
        elif name == "put_device":
            assert a == self.stm
            self.events.append(("put_device",))
        else:
            raise AssertionError(f"Unexpected service {name}")
        # External stub contains RET; preserve the return value set above.

    def scenario(self, case):
        self.src, self.stm, self.src_data, self.stm_data, self.buf, self.owner = (
            MEM + n for n in (0x1000, 0x2000, 0x3000, 0x3400, 0x6200, 0x6500))
        self.put(MEM, bytes(0x9000))
        self.events, self.srcu = [], False
        self.u64(self.src + 0x390, self.src_data)
        self.u64(self.stm + 0x3d8, self.stm_data)
        self.u64(self.stm + 0x390, self.owner)
        linked = {"same": self.stm, "other": MEM + 0x2800, "none": 0}[case["link"]]
        self.u64(self.src + 0x3a0, linked)
        entry, prev, nxt = self.src + 0x3a8, MEM + 0x4000, MEM + 0x4100
        self.u64(entry, nxt); self.u64(entry + 8, prev)
        self.u64(prev, entry); self.u64(nxt + 8, entry)
        self.u32(self.src + 0x3bc, case["master"])
        self.u32(self.src + 0x3c0, case["channel"])
        for addr, tag, enabled in ((self.src_unlink, 0xa5d9cddf, case["source_cb"]),
                                   (self.stm_unlink, 0x8f9ba0dc, case["stm_cb"])):
            self.put(addr - 4, struct.pack("<I", tag))
            self.put(addr, struct.pack("<I", 0xd65f03c0))
            if enabled:
                self.u64((self.src_data + 0x28) if addr == self.src_unlink
                         else (self.stm_data + 0x40), addr)
        if case["op"] == "show":
            if case["name"] in ("init", "both"):
                self.u64(self.stm + 0x70, MEM + 0x6000)
                self.put(MEM + 0x6000, b"trace-init\0")
            if case["name"] in ("kobj", "both"):
                self.u64(self.stm, MEM + 0x6100)
                self.put(MEM + 0x6100, b"trace-kobj\0")
            result = self.invoke("stm_source_link_show", self.src, 0, self.buf)
            expected = (b"<none>" if case["link"] == "none" else
                        b"trace-init" if case["name"] in ("init", "both") else b"trace-kobj")
            assert self.string(self.buf) == expected + b"\n"
            assert result == len(expected) + 1
            assert self.events == [("srcu_lock",), ("format", (expected + b"\n").decode()),
                                   ("srcu_unlock",)]
            result = (result, self.string(self.buf))
        else:
            result = self.invoke("__stm_source_link_drop", self.src, self.stm) & 0xffffffff
            result = result - (1 << 32) if result & (1 << 31) else result
            result = (result, self.read(self.src + 0x3a0, 8),
                      self.read(entry, 8), self.read(entry + 8, 8),
                      self.read(prev, 8), self.read(nxt + 8, 8),
                      self.read(self.stm + 0x208, 8))
            expected_events = [("_raw_spin_lock", "stm"), ("_raw_spin_lock", "source")]
            if case["link"] == "same":
                expected_events += [("output_free",), ("clock",), ("runtime_suspend",),
                                    ("module_put",), ("put_device",)]
            expected_events += [("_raw_spin_unlock", "source"), ("_raw_spin_unlock", "stm")]
            if case["link"] == "same" and case["source_cb"]:
                expected_events.append(("source_unlink",))
            if case["link"] == "same" and case["stm_cb"]:
                expected_events.append(("stm_unlink", case["master"], case["channel"]))
            assert self.events == expected_events
            assert result[0] == (0 if case["link"] == "same" else -11)
            assert result[1] == (0 if case["link"] == "same" else linked)
            expected_list = ((entry, entry, nxt, prev, 123456) if case["link"] == "same"
                             else (nxt, prev, entry, entry, 0))
            assert result[2:] == expected_list
        assert not self.srcu
        return result, list(self.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    verify_layout(args.layout)
    stock, candidate = LinkModule(args.stock), LinkModule(args.candidate)
    counts = {"show": 0, "drop": 0}
    def compare(case):
        left, right = stock.scenario(case), candidate.scenario(case)
        assert left == right, (case, left, right)
        counts[case["op"]] += 1
    for link, name in itertools.product(("same", "none"), ("init", "kobj", "both")):
        compare(dict(op="show", link=link, name=name, master=0, channel=0,
                     source_cb=False, stm_cb=False))
    for link, source_cb, stm_cb, master, channel in itertools.product(
            ("same", "other", "none"), (False, True), (False, True), (0, 7), (0, 31)):
        compare(dict(op="drop", link=link, source_cb=source_cb, stm_cb=stm_cb,
                     master=master, channel=channel))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=sum(counts.values()), paths=counts, unexpected_differences=0,
                          layout=LAYOUT, limitations=["Kernel locks, power, callbacks and output_free are mocked.",
                                                     "Real concurrency and hardware are untested."]), indent=2))


if __name__ == "__main__":
    main()
