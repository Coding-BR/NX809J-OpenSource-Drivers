#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare UFS crypto callbacks in ARM64 emulation using synthetic inputs."""
import argparse
import itertools
import hashlib
import json
from pathlib import Path

from test_qcom_q6v5_emulation import Module, MEM, MASK
from unicorn import UC_HOOK_INTR
from unicorn import arm64_const as arm

PROGRAM = "ufshcd_qti_crypto_keyslot_program"
EVICT = "ufshcd_qti_crypto_keyslot_evict"
DERIVE = "ufshcd_qti_crypto_derive_sw_secret"
HBA, HOST, KEY, CAPS, ICE, SECRET = (MEM + n for n in
                                     (0x1000, 0x3000, 0x5000, 0x6000, 0x7000, 0x7200))
PROFILE = HBA + 0x11c0


class UfsModule(Module):
    def __init__(self, path):
        super().__init__(path, (PROGRAM, EVICT, DERIVE))
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def interrupt(self, uc, number, ctx):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        word = int.from_bytes(uc.mem_read(pc, 4), "little")
        if word != 0xd4210000:
            raise AssertionError(f"Unexpected ARM exception {number} at {pc:x}: {word:x}")
        self.logs.append("kernel WARN")
        uc.reg_write(arm.UC_ARM64_REG_PC, pc + 4)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        result = 0
        if name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name in ("ufshcd_hold", "ufshcd_release"):
            self.events.append((name, a == HBA))
        elif name == "qcom_ice_program_key_hwkm":
            self.events.append((name, a == ICE, b & 255, c & 255,
                                self.x(3) == KEY, self.x(4) & 255, self.x(5) & 0xffffffff))
            result = self.options["error"]
        elif name == "qcom_ice_evict_key":
            self.events.append((name, a == ICE, b & 0xffffffff))
            result = self.options["error"]
        elif name == "qcom_ice_derive_sw_secret":
            self.events.append((name, a == ICE, b == KEY + 24, c & 0xffffffff,
                                self.x(3) == SECRET))
            result = self.options["error"]
            if not result:
                self.put(self.x(3), bytes(range(32)))
        elif name == "__warn_printk":
            self.logs.append("kernel WARN")
        elif name == "_printk":
            # Compare the message, ignoring addresses and variadic formatting.
            self.logs.append(self.string(a).decode(errors="replace"))
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise AssertionError(name)
        else:
            raise AssertionError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, operation, options):
        self.options, self.events, self.logs = options, [], []
        self.put(MEM, bytes(0x8000))
        self.u64(HBA + 0xb8, HOST)
        self.u64(HOST + 0x98, ICE)
        self.byte(HOST + 0xb0, options["reset"])
        self.byte(HBA + 0x11a8, 2)
        self.u64(HBA + 0x11b0, CAPS)
        # Entry 0 has the wrong algorithm. Entry 1 supplies the selected capability.
        self.put(CAPS, bytes((1, 1, 3, 0, 0, options["mask"], 3, 0)))
        self.u32(KEY, 1)
        self.u32(KEY + 4, options["unit"])
        self.u32(KEY + 12, options["key_type"])
        self.u32(KEY + 20, options["key_size"])
        self.put(KEY + 24, bytes(range(128)))
        if operation == PROGRAM:
            result = self.invoke(operation, PROFILE, KEY, 7)
        elif operation == EVICT:
            result = self.invoke(operation, PROFILE, KEY, 7)
        else:
            result = self.invoke(operation, PROFILE, KEY + 24, 48, SECRET)
        return {"return": result & 0xffffffff, "events": self.events, "logs": self.logs,
                "secret": bytes(self.uc.mem_read(SECRET, 32)).hex()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    a = parser.parse_args()
    stock, candidate = UfsModule(a.stock), UfsModule(a.candidate)
    cases, differences = 0, []
    for op in (PROGRAM, EVICT, DERIVE):
        variants = (itertools.product((0, 1), (0, -5), (512, 4096), (1, 2), (64, 80), (1, 8))
                    if op == PROGRAM else
                    ((reset, error, 512, 2, 64, 1) for reset, error in
                     itertools.product((0, 1), (0, -5))))
        for reset, error, unit, key_type, key_size, mask in variants:
            # Standard AES-XTS keys are exactly 64 bytes. Wrapped sizes may vary.
            if op == PROGRAM and key_type == 1 and key_size != 64:
                continue
            options = dict(reset=reset, error=error, unit=unit, key_type=key_type,
                           key_size=key_size, mask=mask)
            x, y = stock.run_case(op, options), candidate.run_case(op, options)
            # Check the original against the expected contract as well as the candidate.
            if op == PROGRAM:
                supported = bool((unit // 512) & mask)
                expected = -95 if not supported else -22 if reset else error
                events = [] if not supported or reset else [
                    ("ufshcd_hold", True),
                    ("qcom_ice_program_key_hwkm", True, 0, 5 if key_type == 2 else 3,
                     True, unit // 512, 7),
                    ("ufshcd_release", True)]
            elif op == EVICT:
                expected = -22 if reset else error
                events = [] if reset else [
                    ("ufshcd_hold", True), ("qcom_ice_evict_key", True, 7),
                    ("ufshcd_release", True)]
            else:
                expected = error
                events = [("qcom_ice_derive_sw_secret", True, True, 48, True)]
                if not error:
                    assert x["secret"] == bytes(range(32)).hex()
            assert x["return"] == (expected & 0xffffffff), (op, options, x)
            assert x["events"] == events, (op, options, x)
            cases += 1
            if x != y:
                differences.append({"operation": op, "options": options, "stock": x, "candidate": y})
    report = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "differences": differences, "device_test": False,
              "scope": "Synthetic ARM64 callback emulation. Kernel and ICE services are modeled."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"cases": cases, "differences": len(differences)}))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
