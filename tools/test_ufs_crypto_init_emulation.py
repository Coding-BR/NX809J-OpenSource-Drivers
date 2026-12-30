#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare UFS crypto capability initialization with synthetic MMIO and allocations."""
import argparse
import itertools
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_qcom_q6v5_emulation import Module, MEM, MASK

INIT = "ufshcd_qti_hba_init_crypto_capabilities"
CALLBACKS = ("ufshcd_qti_crypto_keyslot_program", "ufshcd_qti_crypto_keyslot_evict",
             "ufshcd_qti_crypto_derive_sw_secret")
HBA, DEVICE, CAPS, IO = (MEM + n for n in (0x1000, 0x4000, 0x6000, 0x9000))
PROFILE = HBA + 0x11c0


class InitModule(Module):
    def __init__(self, path):
        super().__init__(path, (INIT, "readl", "ufshcd_qti_crypto_ops", *CALLBACKS))
        # Relocate the real callback table, which the generic emulator leaves untouched.
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            section = elf.get_section_by_name(".rela.rodata")
            assert section is not None
            table = elf.get_section(section["sh_link"])
            dest = 0x100000 + section["sh_info"] * 0x10000
            for rel in section.iter_relocations():
                assert rel["r_info_type"] == 257
                sym = table.get_symbol(rel["r_info_sym"])
                index = sym["st_shndx"]
                assert isinstance(index, int)
                value = 0x100000 + index * 0x10000 + sym["st_value"] + rel["r_addend"]
                self.u64(dest + rel["r_offset"], value)
        readl = self.symbols["readl"]
        self.uc.hook_add(UC_HOOK_CODE, self.readl, begin=readl, end=readl)

    def readl(self, uc, pc, size, ctx):
        address = self.x(0)
        offset = address - IO
        self.events.append(("readl", offset))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.registers.get(offset, 0))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        if name == "devm_kmalloc":
            self.events.append((name, a == DEVICE, b, c))
            result = 0 if self.options["alloc_fail"] else CAPS
        elif name == "devm_blk_crypto_profile_init":
            self.events.append((name, a == DEVICE, b == PROFILE, c))
            result = -12 if self.options["profile_fail"] else 0
        else:
            raise AssertionError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, options):
        self.options, self.events = options, []
        self.put(MEM, bytes(0x10000))
        self.u64(HBA, IO)
        self.u64(HBA + 0x40, DEVICE)
        self.u32(HBA + 0xbb8, 1 | (0x100 if options["driver"] else 0))
        caps = options["caps"]
        self.registers = {0: 0x10000000 if options["controller"] else 0,
                          0x100: len(caps) | (3 << 8) | (7 << 24)}
        self.registers.update({0x104 + i * 4: value for i, value in enumerate(caps)})
        result = self.invoke(INIT, HBA) & 0xffffffff
        callbacks = []
        for offset in (0, 8, 16):
            ptr = self.read(PROFILE + offset, 8)
            callbacks.append(next((n for n in CALLBACKS if self.symbols[n] == ptr),
                                  None if not ptr else "unknown"))
        return {"return": result, "events": self.events,
                "caps_flag": self.read(HBA + 0xbb8, 4),
                "ccap": self.read(HBA + 0x11a8, 4),
                "cfg_register": self.read(HBA + 0x11b8, 4),
                "cap_pointer_set": bool(self.read(HBA + 0x11b0, 8)),
                "cap_values": [self.read(CAPS + i * 4, 4) for i in range(len(caps))],
                "callbacks": callbacks,
                "max_dun": self.read(PROFILE + 24, 4),
                "key_types": self.read(PROFILE + 28, 4),
                "modes": [self.read(PROFILE + 32 + i * 4, 4) for i in range(5)],
                "device_set": self.read(PROFILE + 56, 8) == DEVICE}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    stock, candidate = InitModule(a.stock), InitModule(a.candidate)
    cases, differences = 0, []
    cap_sets = ((), (0x030100,), (0x030900, 0x020100, 0x030400),
                (0x030101, 0x020100))
    for controller, driver, alloc_fail, profile_fail, caps in itertools.product(
            (False, True), (False, True), (False, True), (False, True), cap_sets):
        options = dict(controller=controller, driver=driver, alloc_fail=alloc_fail,
                       profile_fail=profile_fail, caps=caps)
        x, y = stock.run_case(options), candidate.run_case(options)
        expected = -12 if controller and driver and (alloc_fail or profile_fail) else 0
        assert x["return"] == (expected & 0xffffffff), (options, x)
        if controller and driver and not alloc_fail and not profile_fail:
            assert x["callbacks"] == list(CALLBACKS), (options, x)
            assert x["max_dun"] == 8 and x["key_types"] == 2 and x["device_set"], (options, x)
            assert x["cap_values"] == list(caps), (options, x)
        cases += 1
        if x != y:
            differences.append({"options": options, "stock": x, "candidate": y})
    report = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "differences": differences, "device_test": False,
              "scope": "Synthetic ARM64 initialization; MMIO reads and allocation services are modeled."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"cases": cases, "differences": len(differences)}))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
