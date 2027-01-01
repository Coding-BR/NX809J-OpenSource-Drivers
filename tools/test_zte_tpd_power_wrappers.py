#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch power wrappers and probe cancellation with modeled services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE

from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, TEXT, arm


class PowerWrappers(Touch):
    functions = ("tpd_goodix_ts_resume", "tpd_goodix_ts_suspend", "tpd_probe_work_deinit")
    services = dict.fromkeys(("_printk", "syna_dev_resume", "syna_dev_suspend",
                              "cancel_delayed_work_sync"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 0x2000)
        # The stock module can branch directly to its local power functions.
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name(".symtab")
            for name in ("syna_dev_resume", "syna_dev_suspend"):
                symbol, = symbols.get_symbol_by_name(name)
                address = TEXT + symbol["st_value"]
                self.stubs[address] = name
                self.uc.mem_write(address, struct.pack("<I", 0xd65f03c0))
                self.uc.hook_add(UC_HOOK_CODE, self.service, begin=address, end=address)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        arg = uc.reg_read(arm.UC_ARM64_REG_X0)
        result = 0
        if name in ("syna_dev_resume", "syna_dev_suspend"):
            assert arg == INPUT + 16
            self.events.append((name, arg))
            result = self.result & 0xffffffff
        elif name == "cancel_delayed_work_sync":
            assert arg == DEVICE + 0x8d0
            self.events.append((name, arg))
            result = bool(self.result)
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, name, result):
        uc = self.uc
        self.events, self.result = [], result
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 8, struct.pack("<Q", INPUT))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        value = None if name == "tpd_probe_work_deinit" else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        return value, tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PowerWrappers(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(PowerWrappers.functions, (-5, 0, 1)):
        assert stock.run(*case) == candidate.run(*case), case
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Power wrapper arguments and probe cancellation with modeled services."), indent=2))


if __name__ == "__main__":
    main()
