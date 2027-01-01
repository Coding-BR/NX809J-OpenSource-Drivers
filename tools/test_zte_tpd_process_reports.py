#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare report packet construction and FIFO handling with mocked services."""
import argparse, hashlib, itertools, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STUB, STACK, STOP, arm

BSS, DATA = 0x700000, 0x800000
STATE, TCM, HW, PAYLOAD, PACKET, PREFIX, NODE, NODE_DATA, OLD, OLD_DATA, DEVICE = (
    MEM+i*0x1000 for i in range(1, 12))
GLOBAL = MEM+0xc000
CALLBACK = STUB+0x800
LOCK, CONFIG, CAP, PRE = GLOBAL, GLOBAL+0x40, GLOBAL+0x48, GLOBAL+0x50
CACHES = MEM+0xd000


def put(uc, p, fmt, *values):
    uc.mem_write(p, struct.pack(fmt, *values))


class Reports(BufferCopy):
    data_symbols = {
        'qword_316D0': LOCK, 'qword_31700': CONFIG, 'qword_31708': CAP,
        'syna_cdev_push_data_to_fifo_pre_remaining_frames': PRE,
        'kmalloc_caches': CACHES, 'mem_alloc_profiling_key': CACHES+0x100,
    }
    extra_stubs = ('__kmalloc_cache_noprof', '__kmalloc_noprof', 'ktime_get_real_ts64',
                   '__wake_up', 'kfree', '__list_add_valid_or_report',
                   '__list_del_entry_valid_or_report', '__fortify_panic',
                   '__stack_chk_fail')

    def __init__(self, path):
        super().__init__(path, 0, 'syna_cdev_process_reports')
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            syms = elf.get_section_by_name('.symtab')
            bases = {'.bss': BSS, '.data': DATA}
            def address(name, default):
                found = syms.get_symbol_by_name(name) or []
                if not found or found[0]['st_shndx'] == 'SHN_UNDEF':
                    return default
                sym = found[0]
                return bases[elf.get_section(sym['st_shndx']).name] + sym['st_value']
            self.lock = address('qword_316D0', BSS+0x840 if self.stock else LOCK)
            self.config = address('qword_31700', BSS+0x870 if self.stock else CONFIG)
            self.cap = address('qword_31708', BSS+0x878 if self.stock else CAP)
            self.pre = address('syna_cdev_push_data_to_fifo_pre_remaining_frames',
                               DATA+0x364 if self.stock else PRE)
        self.stubs[CALLBACK] = 'irq'
        put(self.uc, CALLBACK-4, '<I', 0x342e61b1)
        put(self.uc, CALLBACK, '<I', 0xd65f03c0)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5)]
        result = 0
        if name == '_printk':
            pass
        elif name in ('mutex_lock', 'mutex_unlock'):
            assert x[0] == self.lock, hex(x[0])
            self.calls.append((name,))
        elif name == 'syna_request_managed_device':
            self.calls.append((name,))
            self.device_calls += 1
            result = 0 if self.fail == 'device' else DEVICE
        elif name == 'devm_kmalloc':
            self.temp_calls += 1
            self.calls.append(('temporary allocation', x[1], x[2]))
            if self.fail != ('packet' if self.temp_calls == 1 else 'prefix'):
                result = PACKET if self.temp_calls == 1 else PREFIX
                uc.mem_write(result, bytes(x[1]))
        elif name in ('__kmalloc_cache_noprof', '__kmalloc_noprof'):
            amount, flags = (x[2], x[1]) if name == '__kmalloc_cache_noprof' else (x[0], x[1])
            self.node_calls += 1
            kind = 'node' if self.node_calls == 1 else 'data'
            self.calls.append(('queue allocation', kind, amount, flags))
            if self.fail != kind:
                result = NODE if kind == 'node' else NODE_DATA
        elif name in ('kfree', 'devm_kfree'):
            addr = x[0] if name == 'kfree' else x[1]
            self.calls.append((name, addr))
        elif name == 'memcpy':
            if x[2]:
                uc.mem_write(x[0], bytes(uc.mem_read(x[1], x[2])))
            result = x[0]
        elif name == 'ktime_get_real_ts64':
            self.calls.append((name,))
            put(uc, x[0], '<qq', 123, 456)
        elif name == '__wake_up':
            self.calls.append((name, x[0]-STATE, x[1], x[2], x[3]))
        elif name == 'irq':
            self.calls.append((name, x[0]-HW, x[1] & 0xffffffff))
        elif name in ('__list_add_valid_or_report', '__list_del_entry_valid_or_report'):
            raise ValueError('Unexpected list corruption')
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, code, length, prefix, count, capacity, previous, irq, fail=None,
            null_payload=False, null_state=False):
        uc = self.uc
        self.calls, self.temp_calls, self.node_calls, self.device_calls = [], 0, 0, 0
        self.fail = fail
        uc.mem_write(MEM, bytes(0x10000))
        payload = bytes((i*13+7)&255 for i in range(length)) or b'\0'
        uc.mem_write(PAYLOAD, payload)
        put(uc, self.config, '<Q', (prefix & 0xffffffff) << 32)
        put(uc, self.cap, '<Q', capacity)
        put(uc, self.pre, '<I', previous & 0xffffffff)
        put(uc, STATE, '<Q', TCM)
        put(uc, STATE+0x270, '<Q', HW)
        put(uc, STATE+0x4f0, '<I', count)
        put(uc, TCM+0x382, '<H', 0x1234)
        put(uc, TCM+0x385, '<B', 0x5a)
        put(uc, HW+0xbc, '<B', int(irq))
        put(uc, HW+0x40, '<Q', CALLBACK)
        head = STATE+0x4f8
        chain = [head, OLD] if count else [head]
        for i, addr in enumerate(chain):
            put(uc, addr, '<QQ', chain[(i+1) % len(chain)], chain[i-1])
        if count:
            put(uc, OLD+0x10, '<Q', OLD_DATA)
        put(uc, CACHES+0x30, '<Q', DEVICE)
        for reg, value in ((arm.UC_ARM64_REG_X0, code),
                           (arm.UC_ARM64_REG_X1, 0 if null_payload else PAYLOAD),
                           (arm.UC_ARM64_REG_X2, length),
                           (arm.UC_ARM64_REG_X3, 0 if null_state else STATE),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0),
                           (arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Report handler did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(STATE+0x4f0, 24)), bytes(uc.mem_read(OLD, 0x30)),
                bytes(uc.mem_read(NODE, 0x1c)), bytes(uc.mem_read(NODE+0x20, 16)),
                bytes(uc.mem_read(NODE_DATA, length+max(0, prefix)+3)),
                bytes(uc.mem_read(self.pre, 4)), self.calls.copy())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    Reports.stock = True
    old = Reports(args.stock)
    Reports.stock = False
    new = Reports(args.candidate)
    cases = itertools.product((0, 18, 255), (0, 1, 5, 48), (-1, 0, 1, 2, 3, 5),
                              (0, 1, 1199, 1200, 1201), (0, 1, 1200),
                              (-1, 0, 1200), (False, True))
    count, failures = 0, []
    for case in cases:
        a, b = old.run(*case), new.run(*case)
        count += 1
        if a != b:
            fields = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
            failures.append(dict(case=case, fields=fields, old=repr(a[-1]), new=repr(b[-1])))
            if len(failures) == 3:
                break
    failure_checks = 0
    for failure in ('device', 'packet', 'prefix', 'node', 'data'):
        for previous in (-1, 1200):
            a = old.run(1, 5, 3, 1, 2, previous, False, failure)
            b = new.run(1, 5, 3, 1, 2, previous, False, failure)
            # Stock leaks the newly allocated node when its data allocation fails.
            if failure == 'data':
                b = (*b[:-1], [c for c in b[-1] if c != ('kfree', NODE)])
            failure_checks += 1
            if a != b:
                failures.append(dict(failure=failure, fields=[i for i, (x, y) in enumerate(zip(a, b)) if x != y]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count+failure_checks, passed=count+failure_checks-len(failures), match=not failures,
                          failure_path_checks=failure_checks, intentional_node_cleanup_cases=2,
                          failures=failures, device_access=False,
                          scope='Packet bytes, queue state, allocation and IRQ calls with mocked services; logs excluded'),
                     indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
