#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0
"""Compare STM packet and source writes with mocked callbacks and SRCU."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE, UcError
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {"off_stm_data_packet": 0x28, "off_stm_source_data_src": 8,
          "off_stm_source_device_link": 0x3a0, "off_stm_source_device_output": 0x3b8,
          "off_stm_output_nr_chans": 0xc, "off_stm_device_pdrv": 0x428,
          "off_stm_device_data": 0x3d8, "off_stm_protocol_driver_write": 0x10}


def verify_layout(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        table = elf.get_section_by_name(".symtab")
        actual = {}
        for name in LAYOUT:
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            actual[name] = int.from_bytes(data[sym["st_value"]:sym["st_value"] + 8], "little")
    assert actual == LAYOUT, (actual, LAYOUT)
    return actual


class StmModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.callback = MEM + 0x7000
        self.uc.hook_add(UC_HOOK_CODE, self.on_callback, begin=self.callback, end=self.callback)

    def on_callback(self, uc, pc, size, ctx):
        if self.case["op"] == "packet":
            args = [self.x(i) for i in range(7)]
            assert args[0] == MEM + 0x1000
            self.events.append(("packet", *args[1:6], args[6] - (MEM + 0x6000)))
            result = self.case["result"]
            if result > 0:
                result = min(result, args[5])
        else:
            args = [self.x(i) for i in range(6)]
            assert args[0] == MEM + 0x3000 and args[1] == MEM + 0x2000 + 0x3b8
            assert args[3] == MEM + 0x6000 and args[5] == MEM + 0x1000
            self.events.append(("write", args[2], args[4]))
            result = self.case["result"]
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        assert a == self.symbols["stm_source_srcu"]
        if name == "__srcu_read_lock":
            assert not self.locked
            self.locked = True
            self.events.append(("srcu_lock",))
            result = 1
        elif name == "__srcu_read_unlock":
            assert self.locked and b == 1
            self.locked = False
            self.events.append(("srcu_unlock",))
            result = 0
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def scenario(self, case):
        self.case, self.events, self.locked = case, [], False
        self.put(MEM, bytes(0x9000))
        type_id = 0xcdeee379 if case["op"] == "packet" else 0x6aee43c4
        self.put(self.callback - 4, struct.pack("<I", type_id ^ int(case.get("bad_type", False))))
        self.put(self.callback, struct.pack("<I", 0xd65f03c0))
        if case["op"] == "packet":
            self.u64(MEM + 0x1000 + 0x28, self.callback)
            result = self.invoke("stm_data_write", MEM + 0x1000, 2, 3, case["timestamp"],
                                 MEM + 0x6000, case["count"])
        else:
            data, src, stm, pdrv = (MEM + i for i in (0x1000, 0x2000, 0x4000, 0x5000))
            self.u64(data + 8, src)
            self.u32(src + 0x3b8 + 0xc, case["channels"])
            self.u64(src + 0x3a0, stm if case["linked"] else 0)
            self.u64(stm + 0x428, pdrv if case["protocol"] else 0)
            self.u64(stm + 0x3d8, MEM + 0x3000)
            self.u64(pdrv + 0x10, self.callback)
            result = self.invoke("stm_source_write", data, case["channel"], MEM + 0x6000, case["count"])
        assert not self.locked
        return result, list(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--layout", type=Path, required=True)
    args = p.parse_args()
    layout = verify_layout(args.layout)
    stock, candidate = StmModule(args.stock), StmModule(args.candidate)
    counts = {"packet": 0, "source": 0}
    def compare(case):
        left, right = stock.scenario(case), candidate.scenario(case)
        assert left == right, (case, left, right)
        counts[case["op"]] += 1
    for count, timestamp, result in itertools.product(range(33), (0, 1), (-5, 0, 1, 3, 8)):
        compare(dict(op="packet", count=count, timestamp=timestamp, result=result))
    for channels, channel, linked, protocol, result, count in itertools.product(
            (0, 1, 4), (0, 1, 4, 0xffffffff), (False, True), (False, True), (-5, 0, 1, 16), (0, 16)):
        compare(dict(op="source", channels=channels, channel=channel, linked=linked, protocol=protocol,
                     result=result, count=count))
    traps = 0
    for case in (dict(op="packet", count=1, timestamp=1, result=1, bad_type=True),
                 dict(op="source", channels=1, channel=0, linked=True, protocol=True,
                      count=1, result=1, bad_type=True)):
        old = stock.scenario(case)
        assert any(event[0] in ("packet", "write") for event in old[1])
        try:
            candidate.scenario(case)
        except UcError:
            pc = candidate.uc.reg_read(arm.UC_ARM64_REG_PC)
            assert bytes(candidate.uc.mem_read(pc, 4)) == struct.pack("<I", 0xd4304520)
            traps += 1
        else:
            raise AssertionError("Expected KCFI type mismatch trap")
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=sum(counts.values()), paths=counts, unexpected_differences=0,
                          candidate_kcfi_bad_type_traps=traps, layout=layout,
                          limitations=["Packet, protocol callbacks and SRCU are mocked",
                                       "Policy setup, concurrent unlink and physical tracing remain untested"]), indent=2))


if __name__ == "__main__":
    main()
