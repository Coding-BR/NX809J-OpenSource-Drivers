#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import argparse, hashlib, itertools, json, struct, sys
from pathlib import Path
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STUB, STACK, STOP, arm

TCM, SRC, DST, ALLOC, TRANSPORT, DEVICE = (MEM+i*0x1000 for i in range(1, 7))
CALLBACK = STUB+0x800

def put(uc, p, fmt, *values):
    uc.mem_write(p, struct.pack(fmt, *values))

class Preserve(BufferCopy):
    extra_stubs = ('__stack_chk_fail',)
    def __init__(self, path):
        super().__init__(path, 0, 'syna_tcm_preserve_touch_report_config')
        self.stubs[CALLBACK] = 'write_message'
        put(self.uc, CALLBACK-4, '<I', 606091918)
        put(self.uc, CALLBACK, '<I', 0xd65f03c0)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        result = 0
        if name == '_printk':
            pass
        elif name == 'write_message':
            self.calls.append((name, *x[:6]))
            result = self.write_result
        elif name in ('mutex_lock', 'mutex_unlock', 'devm_kfree'):
            self.calls.append((name, *x[:2 if name == 'devm_kfree' else 1]))
        elif name == 'syna_request_managed_device':
            self.calls.append((name,))
            result = DEVICE if self.device else 0
        elif name == 'devm_kmalloc':
            self.calls.append((name, *x[:3]))
            result = ALLOC if self.alloc else 0
            if result:
                uc.mem_write(result, bytes(x[1]))
        elif name == 'memset':
            uc.mem_write(x[0], bytes([x[1]&255])*x[2])
            result = x[0]
        elif name == 'memcpy':
            if x[2]:
                uc.mem_write(x[0], bytes(uc.mem_read(x[1], x[2])))
            result = x[0]
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, data, mode=1, delay=0, flags=0, write_result=0,
            src_present=True, src_cap=None, dst_cap=0, dst_present=False,
            device=True, alloc=True, present=True, transport_present=True, callback_present=True):
        self.write_result, self.device, self.alloc = write_result, device, alloc
        self.calls = []
        uc = self.uc
        uc.mem_write(TCM, bytes(0x7000))
        uc.mem_write(SRC, data or b'\0')
        uc.mem_write(DST, b'\xa5'*256)
        put(uc, TCM+9, '<B', mode)
        put(uc, TCM+0x48, '<Q', TRANSPORT if transport_present else 0)
        put(uc, TRANSPORT+0x14, '<B', flags)
        put(uc, TCM+0x20c, '<I', 123)
        put(uc, TCM+0x148, '<QII', SRC if src_present else 0,
            len(data) if src_cap is None else src_cap, len(data))
        put(uc, TCM+0x190, '<QII', DST if dst_present else 0, dst_cap, 0x55)
        put(uc, TCM+0x1d8, '<IIII', 0x123, 0x456, 0x789, 0xabc)
        put(uc, TCM+0x38c, '<I', 0x42)
        put(uc, TCM+0x398, '<Q', CALLBACK if callback_present else 0)
        for i, v in enumerate((TCM if present else 0, delay)):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('preserve did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0)&0xffffffff,
                bytes(uc.mem_read(TCM, 0x400)), bytes(uc.mem_read(DST, 256)),
                bytes(uc.mem_read(ALLOC, 256)), self.calls.copy())

def main():
    parser = argparse.ArgumentParser(description="Compare preserved touch configuration behavior in ARM64")
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    old, new = Preserve(args.stock), Preserve(args.candidate)
    tokens = (b'\0', b'\1', b'\2', b'\3', b'\4',
              b'\5\0', b'\x06\x08', b'\x20\xff')
    cases = ((b''.join(seq),) for n in range(1, 5)
             for seq in itertools.product(tokens, repeat=n))
    states = ((b'\x05\x08\x03\x06\x10\x04', mode, delay, flags, result,
               src, cap, dst, dest, device, alloc, present)
              for mode, delay, flags, result, src, cap, dst, dest, device, alloc, present
              in itertools.product((1, 2), (0, 5), (0, 1), (-5, 0),
                                   (False, True), (0, 6), (0, 3, 8),
                                   (False, True), (False, True), (False, True), (False, True))
              if (cap or not src) and (dest or dst == 0)
              and (device and alloc or dst >= 6 or not present or mode != 1
                   or result < 0 or not src))
    count, failures = 0, []
    for case in itertools.chain(cases, states):
        a, b = old.run(*case), new.run(*case)
        count += 1
        if a != b:
            detail = [i for i in range(len(a)) if a[i] != b[i]]
            failures.append((repr(case), detail, a[0], b[0]))
            if len(failures) == 4:
                break

    def state(result):
        return (result[0], result[1][0x188], result[1][0x1d0],
                struct.unpack_from('<I', result[1], 0x38c)[0])

    # Stock leaves the destination locked on allocation failure. Compare
    # that observation explicitly and verify that the candidate releases it.
    sample = b'\x05\x08\x03\x06\x10\x04'
    stock_failure = state(old.run(sample, alloc=False))
    new_failure = state(new.run(sample, alloc=False))
    guards = [
        state(new.run(b'\x05')) == (0xffffffea, 0, 0, 0),
        state(new.run(sample, src_cap=3)) == (0xffffffea, 0, 0, 0),
        state(new.run(sample, device=False)) == (0xffffff0d, 0, 0, 0),
        new_failure == (0xffffff0d, 0, 0, 0),
        stock_failure == (0xffffff0d, 0, 1, 0),
        state(new.run(sample, transport_present=False)) == (0xffffff0f, 0, 0, 0x42),
        state(new.run(sample, callback_present=False)) == (0xffffff0f, 0, 0, 0x42),
    ]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures, invalid_input_guard_cases=len(guards),
                          invalid_input_guards_passed=sum(guards), device_access=False,
                          scope="Bit counts, buffer contents, lock and service traces with mocked kernel calls; logs excluded",
                          safety_difference="Both buffer locks are released after allocation failure; stock leaves the destination locked"),
                     indent=2))
    if failures or not all(guards):
        sys.exit(1)

if __name__ == '__main__':
    main()
