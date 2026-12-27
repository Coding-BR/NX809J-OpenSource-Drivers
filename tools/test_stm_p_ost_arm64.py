#!/usr/bin/env python3
"""Compare selected STM OST paths in ARM64 emulation with mocked kernel APIs."""
import argparse
import json
import struct

from unicorn.arm64_const import (
    UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
    UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6, UC_ARM64_REG_PC,
    UC_ARM64_REG_LR, UC_ARM64_REG_SP, UC_ARM64_REG_SP_EL0,
)
from test_zte_misc_arm64 import Machine, MASK, SCRATCH, STACK, STOP

REGS = (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X3,
        UC_ARM64_REG_X4, UC_ARM64_REG_X5, UC_ARM64_REG_X6)


class OstMachine(Machine):
    def __init__(self, path, fail=None):
        self.fail = fail
        self.events = []
        self.locked = False
        self.writes = 0
        super().__init__(path)
        self.task = self.uc.reg_read(UC_ARM64_REG_SP_EL0)
        self.uc.mem_write(self.task + 0x28, struct.pack('<I', 7))
        self.uc.mem_write(self.task + 0x70c, struct.pack('<I', 1234))
        self.uc.mem_write(self.external['kmalloc_caches'] + 0x18, struct.pack('<Q', 1))
        self.packet = self.stub('test_packet')
        self.uc.mem_write(self.packet - 4, struct.pack('<I', 0xcdeee379))

    def relocate(self, kind, p, s):
        if kind == 260:  # PREL64 in the stock unwind section
            self.uc.mem_write(p, struct.pack('<Q', (s - p) & MASK))
        else:
            super().relocate(kind, p, s)

    def call(self, name, *args):
        for reg, value in zip(REGS, (*args, *([0] * len(REGS)))):
            self.uc.reg_write(reg, value & MASK)
        self.uc.reg_write(UC_ARM64_REG_SP, STACK + 0xfff0)
        self.uc.reg_write(UC_ARM64_REG_LR, STOP)
        self.uc.emu_start(self.symbols[name], STOP, count=100000)
        if self.uc.reg_read(UC_ARM64_REG_PC) != STOP:
            raise RuntimeError(f'{name} did not return')
        value = self.uc.reg_read(UC_ARM64_REG_X0) & 0xffffffff
        return value - (1 << 32) if value >> 31 else value

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c, d, e, f, g = (uc.reg_read(r) for r in REGS)
        if name == 'to_pdrv_policy_node':
            result = SCRATCH + 0x2000
        elif name in ('mutex_lock', 'mutex_unlock'):
            assert self.locked == (name == 'mutex_unlock')
            self.locked = not self.locked
            result = 0
        elif name == 'sscanf':
            assert self.locked and self.string(b) in (b'%s', b'%9s')
            tokens = self.string(a).split()
            if tokens:
                value = tokens[0][:9] if self.string(b) == b'%9s' else tokens[0]
                uc.mem_write(c, value + b'\0')
            result = int(bool(tokens))
        elif name == 'scnprintf':
            assert self.string(c) == b'%s\n'
            value = self.string(d) + b'\n'
            uc.mem_write(a, value[:b - 1] + b'\0')
            result = min(len(value), b - 1)
        elif name == '__kmalloc_cache_noprof':
            self.events.append(('allocate',))
            result = 0 if self.fail == 'allocate' else SCRATCH + 0x4000
        elif name == 'kfree':
            self.events.append(('free', a == SCRATCH + 0x4000))
            result = 0
        elif name == 'sched_clock':
            result = 987654321
        elif name == 'stm_register_protocol':
            ptr = int.from_bytes(uc.mem_read(a + 8, 8), 'little')
            priv = int.from_bytes(uc.mem_read(a + 48, 8), 'little')
            self.events.append(('register', self.string(ptr).decode(), priv))
            result = -5 if self.fail == 'register' else 0
        elif name == 'stm_unregister_protocol':
            self.events.append(('unregister',))
            result = 0
        elif name == 'test_packet':
            payload = bytes(uc.mem_read(g, f)).hex() if f else ''
            self.events.append(('packet', b, c, d, e, f, payload))
            result = -5 if self.fail == 'packet' and d == 0 else (f if f else 0)
        elif name == 'stm_data_write':
            self.writes += 1
            self.events.append(('write', b, c, d, bytes(uc.mem_read(e, f)).hex(), f))
            result = -5 if self.fail == f'write{self.writes}' else f
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, entity, fail):
    m = OstMachine(path, fail)
    item, group, subsystem = (SCRATCH + n for n in (0x2100, 0x2200, 0x2300))
    node, out, data = SCRATCH + 0x2000, SCRATCH + 0x2400, SCRATCH + 0x2500
    for addr, value in ((item + 0x38, group), (group + 0x60, subsystem),
                        (data + 0x28, m.packet)):
        m.uc.mem_write(addr, struct.pack('<Q', value))
    m.uc.mem_write(out + 4, struct.pack('<II', 8, 3))
    buf = m.put(0x2600, b'hello\0')
    calls = [('init', m.call('init_module'))]
    if fail == 'register':
        assert calls[-1][1] == -5
        return calls, m.events
    assert calls[-1][1] == 0
    shown = SCRATCH + 0x3000
    if entity is not None:
        value = m.put(0x2700, entity.encode() + b'\0')
        result = m.call('ost_t_policy_entity_store', item, value, len(entity))
        assert result == (len(entity) if entity in ('ftrace', 'diag') else -22)
        calls.append(('store', result))
    calls.append(('show', m.call('ost_t_policy_entity_show', item, shown)))
    calls.append(('shown', m.string(shown).decode()))
    expected = entity if entity in ('ftrace', 'diag') else 'none'
    assert calls[-1] == ('shown', expected + '\n')
    assert not m.locked
    calls.append(('open', m.call('ost_t_output_open', node, out)))
    if fail == 'allocate':
        assert calls[-1][1] == -12
    else:
        assert calls[-1][1] == 0
        calls.append(('write', m.call('ost_write', data, out, 2, buf, 5, 0)))
        packets = [event for event in m.events if event[0] == 'packet']
        assert packets and packets[0][-1] == ('10100100' if entity == 'ftrace' else '1010ee00')
        writes = [event for event in m.events if event[0] == 'write']
        if fail not in ('packet', 'write1'):
            assert writes and writes[-1][4] == b'hello'.hex()
        m.call('ost_t_output_close', out)
    m.call('cleanup_module')
    return calls, m.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    a = p.parse_args()
    cases = {}
    for entity, fail in [('ftrace', None), ('diag', None), (None, None), ('invalid', None),
                         ('', None), ('ftrace', 'allocate'), ('ftrace', 'register'),
                         ('ftrace', 'packet'), ('ftrace', 'write1'), ('ftrace', 'write2')]:
        old, new = exercise(a.stock, entity, fail), exercise(a.candidate, entity, fail)
        if old != new:
            raise AssertionError((entity, fail, old, new))
        label = 'default' if entity is None else (entity or 'empty')
        cases[f'{label}_{fail or "success"}'] = True
    print(json.dumps({'match': True, 'cases': cases, 'physical_test': False}, indent=2))


if __name__ == '__main__':
    main()
