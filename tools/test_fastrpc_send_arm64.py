#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC message construction up to the transport boundary."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_soc_fan_emulation import Module, MEM, STACK, STOP, arm

USER, CHANNEL, CTX, BUF, DEV = (MEM + x for x in (0x1000, 0x2000, 0x3000, 0x4000, 0x5000))


def load_layout(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        result = {}
        for sym in table.iter_symbols():
            if sym.name.startswith("nx_layout_") and isinstance(sym["st_shndx"], int):
                sec = elf.get_section(sym["st_shndx"])
                pos = sym["st_value"]
                result[sym.name.removeprefix("nx_layout_")] = int.from_bytes(sec.data()[pos:pos+8], "little")
    return result


class SendModule(Module):
    def __init__(self, path, **kwargs):
        super().__init__(path, **kwargs)
        addr = self.symbols["fastrpc_transport_send"]
        self.uc.hook_add(UC_HOOK_CODE, self.transport, begin=addr, end=addr)

    def transport(self, uc, pc, size, ctx):
        assert self.x(0) == CHANNEL and self.x(1) == CTX + self.layout["ctx_msg"]
        assert self.x(2) == self.layout["msg_size"]
        self.message = bytes(uc.mem_read(self.x(1), self.x(2)))
        uc.emu_stop()

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "_dev_err":
            assert self.x(0) == DEV
            self.errors += 1
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))
        else:
            raise AssertionError("Unexpected service: " + name)

    def scenario(self, tid, priority, kernel, pd, length, has_buf):
        l = self.layout
        self.message, self.errors = None, 0
        self.put(USER, bytes(0x1000))
        self.put(CHANNEL, bytes(0x1000))
        self.put(CTX, bytes(0x1000))
        self.put(BUF, bytes(0x1000))
        self.u64(USER + l["user_cctx"], CHANNEL)
        self.u32(USER + l["user_tgid"], 1234)
        self.u32(USER + l["user_pd"], pd)
        self.u64(CHANNEL + l["channel_dev"], DEV)
        self.u64(CTX + l["ctx_fl"], USER)
        self.u32(CTX + l["ctx_sc"], 0x12345678)
        self.u64(CTX + l["ctx_id"], 0x123450)
        self.u64(CTX + l["ctx_size"], length)
        self.u64(CTX + l["ctx_buf"], BUF if has_buf else 0)
        self.u64(BUF + l["buf_phys"], 0x123456789000)
        self.u32(MEM + 0x8000 + l["task_pid"], tid)
        for reg, value in ((arm.UC_ARM64_REG_X0, priority), (arm.UC_ARM64_REG_X1, CTX),
                           (arm.UC_ARM64_REG_X2, kernel), (arm.UC_ARM64_REG_X3, 0x87654321),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.symbols["fastrpc_invoke_send"], STOP, count=30000)
        if self.message is not None:
            return ("transport", self.message, self.errors)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return ("return", self.x(0) & 0xffffffff, self.errors)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = load_layout(a.layout)
    assert layout["msg_size"] == 40
    assert tuple(layout["msg_" + n] for n in ("pid", "tid", "ctx", "handle", "sc", "addr", "length")) == (0, 4, 8, 16, 20, 24, 32)
    assert (layout["prio_mask"] & 0xffffffff) == 0xffffffff ^ ((1 << layout["prio_pos"]) - 1)
    modules = [SendModule(path, large_sections=True) for path in (a.stock, a.candidate)]
    for m in modules:
        m.layout = layout
    count = invalid = 0
    for tid, prio, kernel, pd, length, buf in itertools.product(
        (1, 12345, 0x3ffffff, 0x4000000, 0x80000001), (0, 1, 7, 63),
        (0, layout["zero_pid"]), (layout["root_pd"], layout["sensors_pd"], 0xffffffff),
        (0, 1, 4095, 4096, 4097), (False, True)
    ):
        case = (tid, prio, kernel, pd, length, buf)
        old, new = (m.scenario(*case) for m in modules)
        assert old == new, (case, old, new)
        if prio and tid & layout["prio_mask"]:
            assert old == ("return", (-14) & 0xffffffff, 1), (case, old)
            invalid += 1
        else:
            kind, message, errors = old
            assert kind == "transport" and errors == 0
            pid, actual_tid, ctxid, handle, sc, addr, size = struct.unpack("<IIQIIQQ", message)
            pd_index = 0 if pd == layout["root_pd"] else 2 if pd == layout["sensors_pd"] else 1
            assert (pid, actual_tid, ctxid, handle, sc, addr, size) == (
                0 if kernel == layout["zero_pid"] else 1234,
                (tid | (prio << layout["prio_pos"])) & 0xffffffff,
                0x123450 | pd_index, 0x87654321, 0x12345678,
                0x123456789000 if buf else 0, (length + 4095) & ~4095), case
        count += 1
    print(json.dumps({
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "layout_sha256": hashlib.sha256(a.layout.read_bytes()).hexdigest(),
        "cases": count, "rejected_priority_cases": invalid, "differences": 0,
        "scope": "ARM64 message construction and priority rejection before transport; transport, trace and DSP are not exercised."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
