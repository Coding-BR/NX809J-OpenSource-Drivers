#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame ioctl wait paths with mocked scheduler services."""
import argparse, hashlib, itertools, json
from pathlib import Path
from test_zte_tpd_ioctls import Ioctl, SYN, PARAM
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
import struct
class WaitIoctl(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.setup, begin=start, end=start)
    def setup(self, uc, pc, size, ctx):
        head = SYN+0x4f8
        uc.mem_write(head, struct.pack('<QQ', head, head))
        uc.mem_write(SYN+0x4f0, struct.pack('<I', self.ready))
        uc.mem_write(PARAM, struct.pack('<I', self.timeout))
    def service(self, uc, pc, size, ctx):
        name=self.stubs.get(pc)
        if name in ('msecs_to_jiffies','__msecs_to_jiffies','init_wait_entry',
                    'prepare_to_wait_event','schedule_timeout','finish_wait'):
            x,y=(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
            self.calls.append((name, (x-SYN if name in ('prepare_to_wait_event','finish_wait') else
                                      x if name in ('msecs_to_jiffies','__msecs_to_jiffies','schedule_timeout') else 0)))
            ret=x if name in ('msecs_to_jiffies','__msecs_to_jiffies') else 0
            if name=='prepare_to_wait_event' and self.signal: ret=-512
            if name=='schedule_timeout' and self.wake:
                uc.mem_write(SYN+0x4f0,struct.pack('<I',1))
                ret=1
            uc.reg_write(arm.UC_ARM64_REG_X0, ret & 0xffffffffffffffff)
        else:
            super().service(uc,pc,size,ctx)
    def run_case(self, opcode, timeout, ready, signal, wake):
        self.timeout,self.ready,self.signal,self.wake=timeout,ready,signal,wake
        return self.run(opcode,0,True,0,1,(0,0),(8,16))
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = WaitIoctl(args.stock), WaitIoctl(args.candidate)
    failures, observed, count = [], set(), 0
    for case in itertools.product((21, 24), (0, 1, 5, 100, 1000), (0, 1),
                                  (False, True), (False, True)):
        a, b = stock.run_case(*case), candidate.run_case(*case)
        count += 1
        observed.update(call[0] for call in a[1])
        if a != b:
            failures.append(dict(case=case, fields=[i for i, (x, y) in enumerate(zip(a, b)) if x != y]))
    required = {'__msecs_to_jiffies', 'init_wait_entry', 'prepare_to_wait_event',
                'schedule_timeout', 'finish_wait', 'copy_to'}
    coverage = required <= observed
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures and coverage,
                          observed_services=sorted(observed), coverage_complete=coverage,
                          failures=failures[:8], device_access=False,
                          scope='Frame ioctl waits, timeouts, signals and notification with mocked services; empty frame list'), indent=2))
    if failures or not coverage:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
