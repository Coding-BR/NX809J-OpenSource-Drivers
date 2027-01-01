#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare clearing report queues through the frame ioctl."""
import argparse, hashlib, itertools, json, struct
from pathlib import Path
from test_zte_tpd_ioctl_wait import WaitIoctl
from test_zte_tpd_ioctls import SYN
from unicorn import arm64_const as arm

NODES = SYN + 0x2000
DATA = SYN + 0x2400

class ClearIoctl(WaitIoctl):
    def setup(self, uc, pc, size, ctx):
        super().setup(uc, pc, size, ctx)
        head = SYN + 0x4f8
        chain = [head] + [NODES + i*0x40 for i in range(self.nodes)]
        for i, addr in enumerate(chain):
            uc.mem_write(addr, struct.pack('<QQ', chain[(i+1) % len(chain)], chain[i-1]))
            if i:
                uc.mem_write(addr+0x10, struct.pack('<Q', DATA+(i-1)*0x20))
        uc.mem_write(SYN+0x4f0, struct.pack('<I', self.count))

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) == 'kfree':
            addr = uc.reg_read(arm.UC_ARM64_REG_X0)
            self.calls.append(('kfree', addr-SYN))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run_clear(self, nodes, count):
        self.nodes, self.count = nodes, count
        result = self.run_case(25, 0, 0, False, False)
        return (result, bytes(self.uc.mem_read(SYN+0x4f0, 24)).hex(),
                tuple(bytes(self.uc.mem_read(NODES+i*0x40, 0x18)).hex() for i in range(nodes)))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = ClearIoctl(args.stock), ClearIoctl(args.candidate)
    count, failures, frees = 0, [], False
    for nodes, frames in itertools.product(range(5), range(7)):
        a, b = stock.run_clear(nodes, frames), candidate.run_clear(nodes, frames)
        count += 1
        frees |= any(c[0] == 'kfree' for c in a[0][1])
        if a != b:
            failures.append(dict(nodes=nodes, frames=frames,
                                 fields=[i for i,(x,y) in enumerate(zip(a,b)) if x != y]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures and frees,
                          free_path_exercised=frees, failures=failures[:8], device_access=False,
                          scope='Valid report lists, count updates, node releases and list poisoning'), indent=2))
    if failures or not frees:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
