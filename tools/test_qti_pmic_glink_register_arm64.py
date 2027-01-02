#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PMIC GLINK registration in ARM64 with modeled kernel services."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK, STUB

DEV, PARENT, DATA, PG, CLIENT, NAME, COPY, CACHE = (MEM + n * 0x800 for n in range(1, 9))
CALLBACK = STUB + 0x8000
OTHER, OTHER_PARENT = MEM + 0x7000, MEM + 0x7800
ERR = lambda n: (-n) & MASK


def layout_values(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        symbols = elf.get_section_by_name(".symtab")
        result = {}
        for sym in symbols.iter_symbols():
            if sym.name.startswith(("off_", "size_")):
                section = elf.get_section(sym["st_shndx"])
                start = sym["st_value"]
                result[sym.name] = int.from_bytes(section.data()[start:start + 8], "little")
    assert len(result) == 29, result
    return result


class Registration(Module):
    def __init__(self, path, layout):
        self.external_data = {"kmalloc_caches": CACHE}
        self.layout = layout
        super().__init__(path, large_sections=True)

    def off(self, name):
        return self.layout["off_" + name]

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("mutex_lock", "mutex_unlock", "down_read", "up_read", "__mutex_init"):
            if name == "mutex_lock":
                assert a in (self.symbols["pmic_glink_dev_lock"], PG + self.off("pmic_glink_dev_client_lock"),
                             CLIENT + self.off("pmic_glink_client_lock"))
            self.events.append(name)
        elif name == "__kmalloc_cache_noprof":
            assert c == self.layout["size_pmic_glink_client"]
            self.events.append("alloc")
            result = 0 if self.failure == "alloc" else CLIENT
        elif name == "kstrdup":
            assert a == NAME and self.string(a) == b"test"
            self.events.append("strdup")
            result = 0 if self.failure == "strdup" else COPY
            if result:
                self.put(COPY, b"test\0")
        elif name == "idr_alloc":
            assert a == PG + self.off("pmic_glink_dev_client_idr") and b == CLIENT
            self.events.append(("idr_alloc", c & 0xffffffff, d & 0xffffffff))
            start = c & 0xffffffff
            result = (ERR(22) if start & 0x80000000 else ERR(28) if self.failure == "idr"
                      else ERR(12) if self.failure == "idr_oom" else start)
        elif name == "kfree":
            assert a in (CLIENT, COPY)
            self.events.append(("free", "client" if a == CLIENT else "name"))
        elif name == "__list_add_valid_or_report":
            self.events.append("list_validate")
            result = 1
        elif name in ("_printk", "ipc_log_string"):
            pass
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, dev, parent, found, active, ident, msg, name, state, failure):
        self.failure, self.events = failure, []
        self.put(MEM, bytes(0x5000))
        self.u64(CACHE + 0x38, MEM + 0x4800)
        self.u64(DEV + self.off("device_parent"), PARENT if parent else 0)
        self.u64(DATA + self.off("pmic_glink_client_data_name"), NAME if name else 0)
        self.u32(DATA + self.off("pmic_glink_client_data_id"), ident)
        self.u64(DATA + self.off("pmic_glink_client_data_priv"), MEM + 0x4700)
        self.u64(DATA + self.off("pmic_glink_client_data_msg_cb"), CALLBACK if msg else 0)
        self.u64(DATA + self.off("pmic_glink_client_data_state_cb"), CALLBACK + 4 if state else 0)
        self.put(NAME, b"test\0")
        head = self.symbols["pmic_glink_dev_list"]
        node = PG + self.off("pmic_glink_dev_dev_list")
        other_node = OTHER + self.off("pmic_glink_dev_dev_list")
        nodes = ([other_node] if found in ("other", "later") else []) + ([node] if found in ("match", "later") else [])
        self.u64(head, nodes[0] if nodes else head)
        self.u64(head + 8, nodes[-1] if nodes else head)
        for i, entry in enumerate(nodes):
            self.u64(entry, nodes[i + 1] if i + 1 < len(nodes) else head)
            self.u64(entry + 8, nodes[i - 1] if i else head)
        self.u64(OTHER + self.off("pmic_glink_dev_dev"), OTHER_PARENT)
        self.u64(PG + self.off("pmic_glink_dev_dev"), PARENT)
        self.u32(PG + self.off("pmic_glink_dev_state"), int(active))
        list_head = PG + self.off("pmic_glink_dev_client_dev_list")
        self.u64(list_head, list_head)
        self.u64(list_head + 8, list_head)
        result = self.invoke("pmic_glink_register_client", DEV if dev else 0, DATA)
        fields = None
        if result == CLIENT:
            fields = {f: self.read(CLIENT + self.off("pmic_glink_client_" + f), width)
                      for f, width in (("pgdev", 8), ("name", 8), ("id", 4),
                                       ("priv", 8), ("msg_cb", 8), ("state_cb", 8))}
            assert fields == {"pgdev": PG, "name": COPY, "id": ident,
                              "priv": MEM + 0x4700, "msg_cb": CALLBACK,
                              "state_cb": CALLBACK + 4 if state else 0}, fields
            node = CLIENT + self.off("pmic_glink_client_node")
            assert self.read(list_head, 8) == (node if state else list_head)
            assert self.read(list_head + 8, 8) == (node if state else list_head)
            if state:
                assert self.read(node, 8) == self.read(node + 8, 8) == list_head
        else:
            assert self.read(list_head, 8) == self.read(list_head + 8, 8) == list_head
        return result, self.events[:], fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    layout = layout_values(args.layout)
    stock, candidate = Registration(args.stock, layout), Registration(args.candidate, layout)
    cases = 0
    outcomes = Counter()
    for dev, parent, found, active, ident, msg, name, state, failure in itertools.product(
            (False, True), (False, True), ("empty", "other", "match", "later"), (False, True),
            (0, 1, 17, 0x7fffffff, 0x80000000, 0xffffffff), (False, True), (False, True), (False, True),
            (None, "alloc", "strdup", "idr", "idr_oom")):
        scenario = (dev, parent, found, active, ident, msg, name, state, failure)
        a, b = stock.run(*scenario), candidate.run(*scenario)
        expected = (ERR(19) if not dev or not parent else ERR(22) if not ident or not msg or not name
                    else ERR(19) if found not in ("match", "later") else ERR(517) if not active else ERR(12)
                    if failure in ("alloc", "strdup") else ERR(22) if ident & 0x80000000
                    else ERR(28) if failure == "idr" else ERR(12) if failure == "idr_oom" else CLIENT)
        assert a == b and a[0] == expected, (scenario, a, b, expected)
        outcomes["success" if a[0] == CLIENT else str(a[0] - (1 << 64))] += 1
        cases += 1
    report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "layout": layout, "cases": cases, "outcomes": dict(outcomes), "differences": 0,
              "scope": "ARM64 registration only. Allocation, IDR, locks and logging are modeled. No concurrency, hardware or kernel acceptance tested."}
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
