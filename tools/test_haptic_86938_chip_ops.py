#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected isolated Awinic chip operations with simulated I2C."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_haptic_86938_i2c_emulation import CODE, STUB, DATA, STACK, STOP, extract

WRITES = ("set_bst_vol", "set_wav_seq", "set_wav_loop", "set_rtp_data", "set_pwm", "play_go", "ram_init")
READS = ("get_glb_state", "get_prctmode", "get_first_wave_addr", "get_osc_status",
         "rtp_get_fifo_afs", "rtp_get_fifo_aes", "get_trim_lra")


def run(path, operation, value):
    code, calls = extract(path, "aw8693x_" + operation, allow_log=True)
    code = bytearray(code)
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x1000), (STUB, 0x1000), (DATA, 0x2000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    addresses = {name: STUB + i * 16 for i, name in enumerate(sorted({n for _, n in calls}))}
    names = {addr: name for name, addr in addresses.items()}
    for pos, target in calls:
        word, = struct.unpack_from("<I", code, pos)
        delta = (addresses[target] - CODE - pos) >> 2
        struct.pack_into("<I", code, pos, (word & 0xfc000000) | (delta & 0x3ffffff))
    uc.mem_write(CODE, bytes(code))
    for addr in names:
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(DATA + 0x100, bytes(range(32)))
    uc.reg_write(arm.UC_ARM64_REG_SP_EL0, DATA + 0x1000)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, DATA)
    arg1 = DATA + 0x100 if operation in ("set_rtp_data", "get_first_wave_addr") else value
    uc.reg_write(arm.UC_ARM64_REG_X1, arg1)
    uc.reg_write(arm.UC_ARM64_REG_X2, value if operation == "set_rtp_data" else (value + 1) & 255)
    events = []

    def service(machine, pc, size, context):
        name = names[pc]
        regs = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4)]
        if name == "_printk":
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
            return
        if name == "usleep_range_state":
            events.append([name, regs[0], regs[1], regs[2] & 0xffffffff])
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
            return
        if name == "__stack_chk_fail" or regs[0] != DATA:
            raise AssertionError("Unexpected service or device argument")
        if name == "i2c_w_bits":
            events.append([name, regs[1] & 255, regs[2] & 255, regs[3] & 255])
        elif name in ("i2c_w_bytes", "i2c_r_bytes"):
            length = regs[3]
            if length > 32:
                raise AssertionError("Unexpected transfer length")
            if name == "i2c_r_bytes":
                data = bytes((value + 17 * i) & 255 for i in range(length))
                machine.mem_write(regs[2], data)
            else:
                data = bytes(machine.mem_read(regs[2], length))
            events.append([name, regs[1] & 255, data.hex()])
        else:
            raise AssertionError("Unexpected service " + name)
        machine.reg_write(arm.UC_ARM64_REG_X0, 0)

    uc.hook_add(UC_HOOK_CODE, service, begin=STUB, end=STUB + 0xfff)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = {"events": events}
    if operation in READS and operation != "get_first_wave_addr":
        result["return_byte"] = uc.reg_read(arm.UC_ARM64_REG_X0) & 255
    if operation == "get_first_wave_addr":
        result["output"] = bytes(uc.mem_read(DATA + 0x100, 2)).hex()
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    cases = []
    for operation in WRITES + READS:
        if operation in ("play_go", "ram_init"):
            values = (0, 1)
        elif operation == "set_bst_vol":
            values = range(256)
        elif operation == "set_rtp_data":
            values = (0, 1, 2, 7, 15, 31, 32)
        elif operation == "set_pwm":
            values = range(256)
        elif operation in READS:
            values = (0, 1, 2, 7, 15, 0x55, 0xaa, 0x80, 0xff)
        else:
            values = (0, 1, 2, 7, 15, 255)
        for value in values:
            stock = run(a.stock, operation, value)
            candidate = run(a.candidate, operation, value)
            cases.append({"operation": operation, "input": value, "stock": stock,
                          "candidate": candidate, "match": stock == candidate})
    report = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "scope": "Isolated ARM64 operations with simulated I2C. "
              "Read bytes are synthetic. No device, timing or full-driver validation."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({op: sum(c["match"] for c in cases if c["operation"] == op)
                      for op in WRITES + READS}, sort_keys=True))


if __name__ == "__main__":
    main()
