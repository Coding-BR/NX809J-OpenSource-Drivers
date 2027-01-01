#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame-device open and release with independently compiled objects."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import string_at

FILE = MEM + 0x1000
MISC = MEM + 0x5000


class FileOperation(BufferCopy):
    data_symbols = {"unk_3BF68": MEM + 0x7000, "unk_3A388": MEM + 0x7100}

    def __init__(self, path, name):
        super().__init__(path, 0, name)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name != "_printk":
            raise AssertionError(name)
        fn = string_at(uc, uc.reg_read(arm.UC_ARM64_REG_X1))
        self.events.append((name, fn))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_file(self, inode, misc):
        uc = self.uc
        self.events = []
        uc.mem_write(FILE, bytes(0x100))
        uc.mem_write(FILE + 0x20, struct.pack("<Q", misc))
        for reg, value in ((arm.UC_ARM64_REG_X0, inode), (arm.UC_ARM64_REG_X1, FILE),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(FILE, 0x100)), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--objects", type=Path)
    g.add_argument("--candidate", type=Path)
    a = p.parse_args()
    count, failures = 0, []
    for name in ("syna_open", "syna_release"):
        old = FileOperation(a.stock, name)
        new = FileOperation(a.candidate if a.candidate else a.objects / (name + ".o"), name)
        for inode in (0, MEM + 0x2000):
            for misc in (MISC, MISC + 8, MISC + 0x100):
                count += 1
                if old.run_file(inode, misc) != new.run_file(inode, misc):
                    failures.append((name, inode, misc))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest() if a.candidate else None,
                          object_sha256={n:hashlib.sha256((a.objects/(n+".o")).read_bytes()).hexdigest()
                                         for n in ("syna_open","syna_release")} if a.objects else {},
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures, device_access=False,
                          scope="Open private-data conversion and release return with modeled logging."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
