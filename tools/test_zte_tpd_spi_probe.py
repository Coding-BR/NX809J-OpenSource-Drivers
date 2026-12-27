#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the reconstructed ARM64 SPI probe using recorded and synthetic DTs."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'references/nx809j-zte-tpd/spi-device-tree.json'
TASK, NODE, ALLOC = 0xb00000, 0xb01000, 0xb02000
REGS = {'vdd': 0xc00000, 'avdd': 0xc01000}
SERVICES = dict.fromkeys(('_printk', '__stack_chk_fail', '__mutex_init', 'of_get_named_gpio',
                         'of_find_property', 'of_property_read_string',
                         'of_property_read_variable_u32_array', 'syna_ts_check_dt',
                         'syna_spi_get_gpio', 'devm_regulator_get', 'spi_setup',
                         'devm_kmalloc', 'devm_regulator_put', 'gpio_free'), 0)


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Probe(Touch):
    functions = ('syna_spi_probe', 'syna_spi_release_resources')
    extra_data = ('syna_spi_hw_if', 'syna_spi_device')
    services = SERVICES

    def __init__(self, path, props, failure):
        super().__init__(path)
        self.uc.mem_map(TASK, 0x4000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        self.uc.mem_write(DEVICE + 0x2e8, struct.pack('<Q', NODE))
        self.props, self.failure, self.strings = props, failure, {}
        self.next_string = NODE + 0x100
        for key, value in props.items():
            if isinstance(value, str):
                self.strings[key] = self.store_string(value)

    def store_string(self, value):
        addr = self.next_string
        data = value.encode() + b'\0'
        self.next_string += len(data)
        self.uc.mem_write(addr, data)
        return addr

    def string(self, addr):
        data = bytearray()
        for i in range(256):
            c = self.uc.mem_read(addr + i, 1)[0]
            if not c:
                return data.decode()
            data.append(c)
        raise ValueError('Unterminated string')

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        result = 0
        if name == '__stack_chk_fail':
            raise ValueError('Stack check failed')
        if name in ('of_get_named_gpio', 'of_find_property', 'of_property_read_string',
                    'of_property_read_variable_u32_array'):
            require(x == NODE, name)
            key = self.string(y)
            value = self.props.get(key)
            if name == 'of_get_named_gpio':
                result = value[1] if isinstance(value, list) and key.endswith('-gpio') else -2
            elif name == 'of_find_property':
                result = NODE if value is not None else 0
            elif name == 'of_property_read_string':
                if not isinstance(value, str):
                    result = -22
                else:
                    uc.mem_write(z, struct.pack('<Q', self.strings[key]))
            else:
                values = value if isinstance(value, list) else [value]
                if value is None or isinstance(value, str) or len(values) < n:
                    result = -22
                else:
                    uc.mem_write(z, struct.pack('<' + 'I' * n, *values[:n]))
        elif name == 'devm_regulator_get':
            rail = self.string(y)
            require(rail in REGS, rail)
            self.calls.append((name, rail))
            result = -517 if self.failure == rail else REGS[rail]
        elif name == 'syna_spi_get_gpio':
            self.calls.append((name, x, y, z))
            result = -5 if self.failure == x else 0
        elif name == 'spi_setup':
            self.calls.append((name,))
            result = -5 if self.failure == name else 0
        elif name == 'devm_kmalloc':
            self.calls.append((name, z))
            result = 0 if self.failure == name else ALLOC
        elif name in ('devm_regulator_put', 'gpio_free'):
            self.calls.append((name, x))
        elif name not in ('_printk', '__mutex_init', 'syna_ts_check_dt'):
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self):
        self.uc.reg_write(arm.UC_ARM64_REG_X0, DEVICE)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.fn['syna_spi_probe'][0], STOP, count=50000)
        require(self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, 'Probe did not return')
        result = self.uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        if result >= 0x80000000:
            result -= 0x100000000
        return result, bytes(self.uc.mem_read(self.symbols['syna_spi_hw_if'], 0x190))


def word(hw, offset):
    return struct.unpack_from('<I', hw, offset)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    live = json.loads(FIXTURE.read_text())['properties']
    synthetic = dict(live, **{
        'synaptics,spi-mode': 3, 'synaptics,chunks': [512, 256],
        'synaptics,irq-flags': 4, 'synaptics,io-switch-gpio': [51, 34, 0],
        'synaptics,io-switch-state': 1, 'synaptics,command-turnaround-us': [11, 12],
        'synaptics,flash-access-delay-us': [1, 2, 3],
        'synaptics,flash-access-delay-usy': [21, 22, 23],
        'synaptics,command-polling-ms': 9})
    cases = [(live, None, 0), (synthetic, None, 0), ({}, None, 0),
             (live, 'avdd', -517), (live, 'vdd', -517),
             (live, 'spi_setup', -5), (live, 'devm_kmalloc', -12),
             (live, 66, -5), (live, 158, -5), (synthetic, 34, -5)]
    for props, failure, expected in cases:
        model = Probe(args.candidate, props, failure)
        result, hw = model.run()
        require(result == expected, (failure, result, expected, model.calls))
        if failure is None and props:
            require(word(hw, 0xa8) == 158 and word(hw, 0xf0) == 66, 'GPIOs')
            require(word(hw, 0x128) == word(hw, 0x100) == 1, 'Regulator controls')
            require(word(hw, 0xf8) == 200 and word(hw, 0xfc) == 20, 'Reset delays')
            require(word(hw, 0x60) == props['synaptics,spi-mode'], 'SPI mode')
            if props is synthetic:
                require((word(hw, 0x14), word(hw, 0x18)) == (512, 256), 'Chunks')
                require([word(hw, 0x170 + i * 4) for i in range(3)] == [21, 22, 23], 'Flash delays')
                require([word(hw, 0x160 + i * 4) for i in range(2)] == [11, 12], 'Turnaround')
        if failure in (66, 158, 34, 'spi_setup', 'devm_kmalloc', 'vdd'):
            require(('devm_regulator_put', REGS['avdd']) in model.calls, 'AVDD cleanup')
        if failure == 158:
            require(('gpio_free', 66) in model.calls, 'Reset cleanup')
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=True, case_count=len(cases), passed=len(cases), device_access=False,
                          scope='Candidate ARM64 probe with mocked kernel services and recorded or synthetic DTs'), indent=2))


if __name__ == '__main__':
    main()
