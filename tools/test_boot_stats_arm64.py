#!/usr/bin/env python3
"""Compare NX809J boot_stats init behavior in local ARM64 emulation.

Requires unicorn and pyelftools. No device access. The kernel APIs and MMIO
values are simulated; this cannot validate a real kernel or boot.
"""
import argparse
import json
import struct

from unicorn import UC_HOOK_MEM_READ
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2
from test_zte_misc_arm64 import Machine, MASK, SCRATCH
from unicorn.arm64_const import UC_ARM64_REG_PC, UC_ARM64_REG_LR

NODE_STATS, NODE_COUNTER = SCRATCH + 0x1000, SCRATCH + 0x1100
STATS, COUNTER, ADDRESS = SCRATCH + 0x2000, SCRATCH + 0x2100, SCRATCH + 0x2200


class BootMachine(Machine):
    def __init__(self, path, failure, registers):
        self.failure = failure
        self.mmio_reads = []
        self.messages = []
        self.unmapped = []
        super().__init__(path)
        self.uc.mem_write(STATS, struct.pack('<4I', *registers))
        self.uc.mem_write(COUNTER, struct.pack('<I', 1234))
        self.uc.hook_add(UC_HOOK_MEM_READ, self.on_read, begin=STATS, end=COUNTER + 3)

    def on_read(self, uc, access, address, size, value, user):
        self.mmio_reads.append((address - (COUNTER if address >= COUNTER else STATS), size,
                                'counter' if address >= COUNTER else 'stats'))

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c = (uc.reg_read(reg) for reg in
                   (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2))
        if name == 'of_find_compatible_node':
            compatible = self.string(c)
            if compatible == b'qcom,msm-imem-boot_stats':
                result = 0 if self.failure == 'missing_stats' else NODE_STATS
            elif compatible == b'qcom,mpm2-sleep-counter':
                result = 0 if self.failure == 'missing_counter' else NODE_COUNTER
            else:
                raise ValueError(compatible)
        elif name == 'of_iomap':
            result = {NODE_STATS: STATS, NODE_COUNTER: COUNTER}[a]
            if (a == NODE_STATS and self.failure == 'map_stats') or (
                    a == NODE_COUNTER and self.failure == 'map_counter'):
                result = 0
        elif name == 'of_property_read_variable_u32_array':
            assert a == NODE_COUNTER and self.string(b) == b'clock-frequency'
            result = -22 if self.failure == 'frequency' else 0
            if not result:
                uc.mem_write(c, struct.pack('<I', 32768))
        elif name == '__of_get_address':
            assert a == NODE_COUNTER
            result = 0 if self.failure == 'address' else ADDRESS
        elif name == 'iounmap':
            self.unmapped.append({STATS: 'stats', COUNTER: 'counter'}[a])
            result = 0
        elif name in ('log_read_mmio', 'log_post_read_mmio'):
            result = 0
        elif name == '_printk':
            fmt = self.string(a)
            # printk level prefixes are preserved in both builds.
            self.messages.append((fmt.decode(), b & 0xffffffff if b'%u' in fmt else None))
            result = 0
        elif name == 'of_node_put':
            result = 0
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, failure, registers):
    m = BootMachine(path, failure, registers)
    ret = m.call('init_module')
    return {'return': ret, 'messages': m.messages, 'reads': m.mmio_reads,
            'unmapped': m.unmapped}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    results = {}
    for case in ('normal', 'wrap', 'missing_stats', 'map_stats', 'missing_counter',
                 'frequency', 'address', 'map_counter'):
        regs = (100, 200, 90 if case == 'wrap' else 30, 80)
        stock = exercise(args.stock, case, regs)
        candidate = exercise(args.candidate, case, regs)
        # The reconstruction additionally releases the stats mapping on errors.
        observable = ('return', 'messages', 'reads')
        match = all(stock[k] == candidate[k] for k in observable)
        results[case] = {'match': match, 'stock': stock, 'candidate': candidate}
    passed = all(r['match'] for r in results.values())
    print(json.dumps({'match': passed, 'cases': results}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
