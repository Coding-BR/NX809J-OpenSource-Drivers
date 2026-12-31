#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare enabled SAFG trace calls in isolated ARM64 emulation."""
import argparse
import json
import random
import struct
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_sched_walt_nbia_emulation import ARGS, RING, Image, UC_HOOK_CODE, arm, digest, STOCK_SHA256

EVENTS = {"safg_update_sau_counter": 10, "safg_sau_cnt_calc": 6, "safg_sau_adjust_util": 9}


class TraceImage(Image):
    def __init__(self, path):
        super().__init__(path)
        self.enable_counter_simulation()
        self.events = []
        patched = set()
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name(".symtab")
            tick = symbols.get_symbol_by_name("safg_sau_update_tick_handler")[0]
            base = self.symbols[tick.name] - tick["st_value"]
            relocs = list(elf.get_section_by_name(".rela__jump_table").iter_relocations())
            by_offset = {r["r_offset"]: r for r in relocs}
            for rel in relocs:
                symbol = symbols.get_symbol(rel["r_info_sym"])
                name = symbol.name.removeprefix("__tracepoint_")
                if name not in EVENTS or symbol.name != "__tracepoint_" + name:
                    continue
                first = rel["r_offset"] - 8
                code_rel, target_rel = by_offset[first], by_offset[first + 4]
                if any(symbols.get_symbol(r["r_info_sym"])["st_shndx"] != tick["st_shndx"]
                       for r in (code_rel, target_rel)):
                    raise ValueError("Unexpected jump-label section")
                code = base + code_rel["r_addend"]
                target = base + target_rel["r_addend"]
                delta = target - code
                if (bytes(self.uc.mem_read(code, 4)) != struct.pack("<I", 0xd503201f)
                        or delta % 4 or not -(1 << 27) <= delta < (1 << 27)):
                    raise ValueError("Unexpected jump-label instruction or target")
                self.uc.mem_write(code, struct.pack("<I", 0x14000000 | ((delta // 4) & 0x3ffffff)))
                patched.add(name)
        if patched != set(EVENTS):
            raise ValueError("Missing SAFG jump labels")
        for name, count in EVENTS.items():
            address = self.symbols["__traceiter_" + name]

            def hook(uc, pc, size, data, name=name, count=count):
                args = [uc.reg_read(reg) for reg in ARGS[:min(count, 8)]]
                if count > 8:
                    size = (count - 8) * 8
                    args.extend(struct.unpack("<" + "Q" * (count - 8),
                                              uc.mem_read(uc.reg_read(arm.UC_ARM64_REG_SP), size)))
                self.events.append((name, args))
                uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))

            self.uc.hook_add(UC_HOOK_CODE, hook, begin=address, end=address)

    def step(self, cpu, online, enabled, last, elapsed, capacity, scale, freq, counters, previous):
        uc = self.uc
        uc.mem_write(RING + 0xa000 + 40, struct.pack("<I", cpu))
        uc.mem_write(RING + 0xa000 + 0x10, struct.pack("<Q", 1))
        if "nr_cpu_ids" in self.stubs:
            uc.mem_write(self.stubs["nr_cpu_ids"], struct.pack("<I", 32))
        uc.mem_write(self.stubs["__cpu_online_mask"], struct.pack("<I", online))
        uc.mem_write(self.symbols["safg_enable"], struct.pack("<I", enabled))
        normal = self.symbols["sau_normal_util"]
        for index in range(8):
            offset = RING + 0x40000 + index * 0x2000 - normal
            uc.mem_write(RING + 0xf0000 + index * 8, struct.pack("<Q", offset))
        offset = struct.unpack("<Q", uc.mem_read(RING + 0xf0000 + cpu * 8, 8))[0]
        wrq = self.symbols["walt_rq"] + offset
        uc.mem_write(wrq + 8, struct.pack("<Q", RING + 0xd000))
        uc.mem_write(wrq + 632, struct.pack("<Q", capacity))
        uc.mem_write(RING + 0xd000 + 40, struct.pack("<I", freq))
        uc.mem_write(self.symbols.get("cpu_scale", normal + 0x1000) + offset, struct.pack("<Q", scale))
        for name, values in (("sau_cntr", [0] * 4), ("sau_prev_cntr", previous), ("sau_delta", [0] * 4)):
            uc.mem_write(self.symbols[name] + offset, struct.pack("<4Q", *values))
        for name, value in (("sau_last_update_time", last), ("sau_update_delta_time", 123),
                            ("sau_normal_util", 350), ("sau_stall_util", 200)):
            uc.mem_write(self.symbols[name] + offset, struct.pack("<Q", value))
        self.now, self.amu_values, self.amu_reads = last + elapsed, counters, 0
        self.amu_supported = True
        self.events = []
        self.call("safg_sau_update_tick_handler", 0, 0)
        state = []
        for name, size in (("sau_cntr", 32), ("sau_prev_cntr", 32), ("sau_delta", 32),
                           ("sau_last_update_time", 8), ("sau_update_delta_time", 8),
                           ("sau_normal_util", 8), ("sau_stall_util", 8)):
            state.append(bytes(uc.mem_read(self.symbols[name] + offset, size)))
        return self.events[:], state, self.amu_reads


def compare(stock, candidate, cases=1200):
    images = [TraceImage(stock), TraceImage(candidate)]
    rng = random.Random(809)
    failures = []
    counts = {"cases": cases, "calc_events": 0, "zero_divisor_calc_events": 0, "update_events": 0,
              "stock_update_payload_differences": 0}
    for index in range(cases):
        cpu = rng.randrange(8)
        online = rng.choice((0, 1 << cpu, 1 << cpu, 1 << cpu))
        enabled = rng.choice((0, 1, 1, 1))
        last = rng.choice((0, 100, 9000000))
        elapsed = rng.choice((0, 8000000, 8000001, 16000000, 100000000))
        capacity = rng.choice((0, 256, 512, 1024))
        scale = rng.choice((0, 512, 768, 1024))
        freq = rng.choice((0, 300000, 1000000, 3200000))
        counters = [rng.randrange(1 << 35) for _ in range(4)]
        previous = [rng.randrange(1 << 35) for _ in range(4)]
        args = (cpu, online, enabled, last, elapsed, capacity, scale, freq, counters, previous)
        original, rebuilt = (image.step(*args) for image in images)
        stock_events, stock_state, stock_reads = original
        new_events, new_state, new_reads = rebuilt
        calc = lambda events: [values for name, values in events if name == "safg_sau_cnt_calc"]
        updates = lambda events: [values for name, values in events if name == "safg_update_sau_counter"]
        su, cu = updates(stock_events), updates(new_events)
        if su and cu and su[0] != cu[0]:
            counts["stock_update_payload_differences"] += 1
        counts["calc_events"] += len(calc(new_events))
        counts["zero_divisor_calc_events"] += sum(values[4] == 0 for values in calc(new_events))
        counts["update_events"] += len(cu)
        expected_update = []
        if enabled and elapsed > 8000000 and online:
            sampled = [counters[i] for i in (1, 0, 2, 3)]
            deltas = [(a - b) & ((1 << 64) - 1) for a, b in zip(sampled, previous)]
            expected_update = [[0, cpu, last + elapsed, *deltas, elapsed, 350, 200]]
        # The stock update traceiter has a two-argument implementation. Its
        # additional registers are not a reliable oracle for the extra fields.
        if (stock_state != new_state or stock_reads != new_reads or calc(stock_events) != calc(new_events)
                or [v[:3] for v in su] != [v[:3] for v in cu] or cu != expected_update):
            if len(failures) < 10:
                failures.append({"case": index, "inputs": list(args), "stock": stock_events, "candidate": new_events,
                                 "state_matches": stock_state == new_state, "reads_match": stock_reads == new_reads})
    return {"stock_sha256": digest(stock), "candidate_sha256": digest(candidate), **counts,
            "passed": not failures, "failures": failures,
            "scope": "Emulated jump labels and trace call arguments. Stock update trace additional registers "
                     "are not compared as defined arguments. No kernel execution or physical validation."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if digest(args.stock) != STOCK_SHA256:
        raise SystemExit("Unexpected stock hash")
    report = compare(args.stock, args.candidate)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
