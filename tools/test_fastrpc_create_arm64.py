#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the device-creation tail of FastRPC SNS attach in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_ioctl_arm64 import IoctlModule, verify_ioctl_layout
from test_soc_fan_emulation import MEM, MASK, arm

CREATE_LAYOUT = {
    "nx_layout_user_state": 0x274, "nx_layout_user_device": 0xd0,
    "nx_layout_user_tgid_frpc": 0xf4, "nx_layout_user_pd_type": 0x10c,
    "nx_layout_device_fl": 0x3a8, "nx_layout_device_handle": 0x3a0,
    "nx_layout_device_size": 0x3b8, "nx_layout_channel_domain": 0x18,
    "nx_layout_state_default": 0, "nx_layout_state_complete": 2,
    "nx_layout_pd_sensors": 3, "nx_layout_pd_user": 7, "nx_layout_pd_unsigned": 9,
}
ALLOC = MEM + 0x20000
DOMAIN = MEM + 0x22000


def verify_create_layout(path):
    verify_ioctl_layout(path)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        for name, expected in CREATE_LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            start = sym["st_value"]
            if int.from_bytes(data[start:start + 8], "little") != expected:
                raise ValueError("Unexpected layout: " + name)


class CreateModule(IoctlModule):
    def __init__(self, path):
        super().__init__(path)
        addr = self.symbols["fastrpc_sysfs_notify_pids"]
        self.internal[addr] = "fastrpc_sysfs_notify_pids"
        self.uc.hook_add(UC_HOOK_CODE, self.internal_service, begin=addr, end=addr)

    def internal_service(self, uc, pc, size, ctx):
        name = self.internal[pc]
        a, b = self.x(0), self.x(1)
        if name == "fastrpc_init_attach":
            assert a == self.user and b == CREATE_LAYOUT["nx_layout_pd_sensors"]
            self.events.append((name, b))
            self.u64(self.channel + CREATE_LAYOUT["nx_layout_channel_domain"], DOMAIN)
            self.u32(a + CREATE_LAYOUT["nx_layout_user_state"], 0x55)
            self.u32(a + CREATE_LAYOUT["nx_layout_user_pd_type"],
                     self.pd or CREATE_LAYOUT["nx_layout_pd_sensors"])
            self.u32(a + CREATE_LAYOUT["nx_layout_user_tgid_frpc"], self.tgid)
            result = self.attach_error
        elif name == "fastrpc_sysfs_notify_pids":
            assert a == DOMAIN
            self.events.append((name,))
            result = 0
        else:
            return super().internal_service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name not in ("__kmalloc_noprof", "__kmalloc", "kmalloc", "__kmalloc_cache_noprof"):
            return super().service(uc, pc, size, ctx)
        if name != "__kmalloc_cache_noprof":
            assert self.x(0) == CREATE_LAYOUT["nx_layout_device_size"]
        self.events.append(("allocate_device",))
        result = 0 if self.alloc_fail else ALLOC
        if result:
            self.put(ALLOC, bytes(CREATE_LAYOUT["nx_layout_device_size"]))
        uc.reg_write(arm.UC_ARM64_REG_X0, result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    verify_create_layout(args.layout)
    stock, candidate = (CreateModule(p) for p in (args.stock, args.candidate))
    cases = 0
    for case in itertools.product((0, 3, 7, 9, 0xffffffff), (0, 1, 0x7fffffff),
                                  (0, -5), (False, True)):
        results = []
        for mod in (stock, candidate):
            pd, tgid, error, fail = case
            mod.pd, mod.tgid, mod.alloc_fail = pd, tgid, fail
            # IoctlModule resets the channel, so set domain in the attach hook.
            base = mod.scenario(1, 0, 7, 0x5208, error)
            state = mod.read(mod.user + CREATE_LAYOUT["nx_layout_user_state"], 4)
            device = mod.read(mod.user + CREATE_LAYOUT["nx_layout_user_device"], 8)
            contents = None
            if device:
                assert device == ALLOC
                contents = (mod.read(device + CREATE_LAYOUT["nx_layout_device_fl"], 8),
                            mod.read(device + CREATE_LAYOUT["nx_layout_device_handle"], 4))
            results.append((base, state, device, contents))
        if results[0] != results[1]:
            raise AssertionError((case, results))
        base, state, device, contents = results[0]
        expected = error or (-12 if fail else 0)
        assert base[0] == expected & 0xffffffff, (case, results[0])
        assert state == (0x55 if error or fail else 2), (case, state)
        names = [event[0] for event in base[4]]
        assert names.count("allocate_device") == int(not error)
        assert names.count("fastrpc_sysfs_notify_pids") == int(not error and not fail and pd in (7, 9))
        if expected:
            assert not device
        else:
            assert state == 2 and contents == (MEM + 0x2000, tgid)
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0, "layout": CREATE_LAYOUT,
                      "limitations": ["SNS attach is modeled. Device creation and dispatch execute native ARM64.",
                                      "No DSP, kernel allocator or physical hardware is exercised."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
