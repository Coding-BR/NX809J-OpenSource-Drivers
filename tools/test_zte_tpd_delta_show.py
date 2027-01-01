#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import argparse, hashlib, itertools, json, struct
from pathlib import Path
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STUB, STACK, STOP, arm

KOBJ, PARENT, OWNER, TCM, PLATFORM, OUT, REPORT, ROW, DEVICE = (MEM+i*0x1000 for i in range(1, 10))
CALLBACK = STUB+0x800

def put(uc, p, fmt, *values):
    uc.mem_write(p, struct.pack(fmt, *values))

def readstr(uc, p, limit=1024):
    if not p:
        return '(null)'
    result = bytearray()
    for i in range(limit):
        b = bytes(uc.mem_read(p+i, 1))
        if b == b'\0':
            return result.decode()
        result += b
    raise ValueError('Unterminated string')

class Delta(BufferCopy):
    data_symbols = {'unused': 0}
    extra_stubs = ('__mutex_init', '__stack_chk_fail', '__fortify_panic',
                   'syna_tcm_enable_report', 'syna_tcm_wait_for_report',
                   'snprintf', 'scnprintf', 'strnlen')
    def __init__(self, path):
        super().__init__(path, 0, 'syna_sysfs_get_delta_show')
        self.stubs[CALLBACK] = 'irq'
        put(self.uc, CALLBACK-4, '<I', 0x342e61b1)
        put(self.uc, CALLBACK, '<I', 0xd65f03c0)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        result = 0
        if name == '_printk':
            fmt = readstr(uc, x[0])
            args = tuple(readstr(uc, x[i]) if typ == 's' else x[i] & 0xffffffff
                         for i, typ in enumerate(__import__('re').findall(r'%([sdx])', fmt), 1))
            self.calls.append(('log', fmt, args))
        elif name == '__mutex_init':
            self.calls.append((name,))
        elif name in ('mutex_lock', 'mutex_unlock'):
            self.calls.append((name, x[0]))
        elif name == 'irq':
            self.calls.append((name, x[0], x[1] & 0xffffffff))
        elif name == 'syna_tcm_enable_report':
            self.calls.append((name, *(v & 0xffffffff for v in x[:4])))
            result = -241 if not x[0] else self.enable_result if x[2] else 0
        elif name == 'syna_tcm_wait_for_report':
            self.calls.append((name, x[0], x[1], x[3], x[4]))
            if self.at >= len(self.frames):
                raise ValueError('Unexpected wait')
            result, data = self.frames[self.at]
            self.at += 1
            if result >= 0:
                if data:
                    uc.mem_write(REPORT, data)
                put(uc, x[2], '<QII', REPORT, len(data), len(data))
        elif name == 'syna_request_managed_device':
            self.calls.append((name,))
            result = DEVICE if self.device else 0
        elif name == 'devm_kmalloc':
            self.calls.append((name, x[0], x[1], x[2]))
            if x[1] > 2048:
                raise ValueError('Unexpected row size')
            result = ROW if self.alloc else 0
            if result:
                uc.mem_write(result, bytes(x[1]))
        elif name == 'devm_kfree':
            self.calls.append((name, x[0], x[1]))
        elif name in ('snprintf', 'scnprintf'):
            fmt = readstr(uc, x[2])
            if fmt == '%4d ':
                value = x[3] & 0xffffffff
                if value & 0x80000000:
                    value -= 1 << 32
                text = (('%4d ' % value)).encode()
            elif fmt == 'Fail to enable report %x\n':
                text = (fmt % (x[3] & 0xffffffff)).encode()
            elif fmt == 'Done\n':
                text = fmt.encode()
            else:
                raise ValueError('Unknown format '+repr(fmt))
            out = text[:max(0, x[1]-1)]
            if x[1]:
                uc.mem_write(x[0], out+b'\0')
            result = len(out) if name == 'scnprintf' else len(text)
        elif name == 'strnlen':
            data = bytes(uc.mem_read(x[0], x[1]))
            result = len(data.split(b'\0', 1)[0])
        elif name == 'memcpy':
            if x[2]:
                uc.mem_write(x[0], bytes(uc.mem_read(x[1], x[2])))
            result = x[0]
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, rows, cols, frames, enable_result=0, irq=True,
            device=True, alloc=True, present=True, parent=True, owner=True, tcm=True,
            platform=True):
        self.calls, self.at = [], 0
        self.frames, self.enable_result = frames, enable_result
        self.device, self.alloc = device, alloc
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        put(uc, KOBJ+0x18, '<Q', PARENT if parent else 0)
        put(uc, PARENT+0x98, '<Q', OWNER if owner else 0)
        put(uc, OWNER, '<Q', TCM if tcm else 0)
        put(uc, TCM+0x1c, '<II', rows, cols)
        put(uc, TCM+0x48, '<Q', PLATFORM if platform else 0)
        put(uc, PLATFORM+0x38, '<Q', CALLBACK if irq else 0)
        for i, v in enumerate((KOBJ if present else 0, 0, OUT)):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=200000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Delta show did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0), readstr(uc, OUT), self.calls.copy(), self.at)

def main():
    p = argparse.ArgumentParser()
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    old, new = Delta(a.stock), Delta(a.candidate)
    count, failures = 0, []
    for rows, cols, pattern, enable, irq in itertools.product(
            (0, 1, 2, 4), (0, 1, 3, 8), range(5), (-5, 0), (False, True)):
        vals = (-32768, -9999, -1, 0, 9, 1234, 32767)
        samples = b''.join(struct.pack('<h', vals[(i+pattern) % len(vals)])
                           for i in range(max(1, rows*cols)))
        good = (0, samples)
        bad = (-244, b'')
        frames = ([good, good] if pattern == 0 else [bad]*5 if pattern == 1
                  else [bad, good, bad, good] if pattern == 2 else
                  [(-1, b''), (0, b''), good, good])
        x, y = old.run(rows, cols, frames, enable, irq), new.run(rows, cols, frames, enable, irq)
        count += 1
        if x != y:
            failures.append(dict(case=[rows, cols, pattern, enable, irq],
                                 old=repr(x)[:1600], new=repr(y)[:1600]))
            if len(failures) == 3:
                break
    def calls_named(result, name):
        return sum(c[0] == name for c in result[2])
    invalid = (1 << 64) - 22
    short = new.run(2, 2, [(0, b'\0\0')]*2)
    noalloc = new.run(1, 1, [(0, b'\0\0')]*2, alloc=False)
    nodevice = new.run(1, 1, [(0, b'\0\0')]*2, device=False)
    guards = [
        new.run(1, 1, [], present=False)[0] == invalid,
        new.run(1, 1, [], parent=False)[0] == invalid,
        new.run(1, 1, [], owner=False)[0] == invalid,
        new.run(1, 1, [], tcm=False)[1] == 'Fail to enable report 12\n',
        calls_named(short, 'devm_kmalloc') == 0 and short[1] == 'Done\n',
        noalloc[1] == 'Done\n' and calls_named(noalloc, 'devm_kmalloc') == 2,
        nodevice[1] == 'Done\n' and calls_named(nodevice, 'devm_kmalloc') == 0,
        new.run(0, 0, [(0, b'\0\0')]*2, platform=False)[1] == 'Done\n',
    ]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures, device_access=False, invalid_input_guard_cases=len(guards),
                          invalid_input_guards_passed=sum(guards),
                          scope="Status, formatted logs, IRQ and report calls with mocked kernel services"), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)

if __name__ == '__main__':
    main()
