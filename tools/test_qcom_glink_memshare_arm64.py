#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare GLINK DMA mapping bounds using ARM64 code and mocked DMA services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {"off_qcom_glink_mem_entry_dev": 0, "off_qcom_glink_mem_entry_va": 8,
          "off_qcom_glink_mem_entry_dma": 16, "off_qcom_glink_mem_entry_len": 24,
          "off_qcom_glink_mem_entry_da": 32, "off_qcom_glink_mem_entry_node": 40,
          "size_qcom_glink_mem_entry": 56}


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


class GlinkModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_raw_spin_lock_irqsave":
            assert a == self.symbols["qcom_glink_mem_entry_lock"] and not self.locked
            self.locked = True
            result = 0x1234
        elif name == "_raw_spin_unlock_irqrestore":
            assert a == self.symbols["qcom_glink_mem_entry_lock"] and b == 0x1234 and self.locked
            self.locked = False
        elif name == "__dma_sync_single_for_cpu":
            assert self.locked and a == MEM + 0x4000 and d == 2
            self.sync.append((b, c, d))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, da, length, mapped):
        self.locked, self.sync = False, []
        self.put(MEM, bytes(0x6000))
        head = self.symbols["qcom_glink_mem_entries"]
        entry, va = MEM + 0x1000, MEM + 0x5000
        node = entry + 40
        self.u64(head, node)
        self.u64(head + 8, node)
        self.u64(entry, MEM + 0x4000)
        self.u64(entry + 8, va if mapped else 0)
        self.u64(entry + 16, 0x1000)
        self.u64(entry + 24, 32)
        self.u32(entry + 32, 0x1000)
        self.u64(node, head)
        self.u64(node + 8, head)
        result = self.invoke("qcom_glink_prepare_da_for_cpu", da, length)
        assert not self.locked
        return result, list(self.sync)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--layout", type=Path, required=True)
    args = p.parse_args()
    layout = verify_layout(args.layout)
    stock, candidate = GlinkModule(args.stock, large_sections=True), GlinkModule(args.candidate, large_sections=True)
    cases = corrected = 0
    for delta, length, mapped in itertools.product(range(-1, 41), (*range(41), MASK), (False, True)):
        for high in (0, 1 << 32, 1 << 63):
            da = 0x1000 + delta + high
            old, new = stock.scenario(da, length, mapped), candidate.scenario(da, length, mapped)
            valid = mapped and 0 <= delta <= 32 and length <= 32 - delta and high == 0
            expected = (MEM + 0x5000 + delta, [(da, length, 2)]) if valid else (0, [])
            assert new == expected, (da, length, mapped, new, expected)
            if old != new:
                assert mapped and (high or length == MASK), (da, length, mapped, old, new)
                corrected += 1
            cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, corrected_out_of_bounds_results=corrected,
                          unexpected_differences=0, layout=layout,
                          limitations=["DMA synchronization and spinlocks are mocked",
                                       "Mapping lifetime and concurrent access are untested"]), indent=2))


if __name__ == "__main__":
    main()
