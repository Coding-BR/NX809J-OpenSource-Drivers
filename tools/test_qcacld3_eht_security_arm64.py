#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bounded EHT security decisions in two QCACLD3 ARM64 modules."""
import argparse
from collections import Counter
from hashlib import file_digest
import itertools
import json
from pathlib import Path
import struct

from test_qcacld3_mac_arm64 import Emulator, MEM, STACK, STOP, MASK, arm

FUNCTION = "wlan_cm_is_eht_allowed_for_current_security"
SERVICES = {"wlan_mlme_is_rf_test_mode_enabled", "wlan_mlme_get_oem_eht_mlo_config",
            "util_scan_entry_sae_h2e_capable", "qdf_trace_msg", "__stack_chk_fail"}
STOCK = "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2"
CANDIDATE = "939c1bebfcd33cfa176f1921a7e24957f2cdfae8083459910f3574b9fafd98e7"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


class SecurityEmulator(Emulator):
    def __init__(self, path):
        super().__init__(path, function=FUNCTION, helpers=(), services=SERVICES)

    def hook(self, uc, pc, size, _):
        if any(lo <= pc < hi for lo, hi in self.ranges) or pc == STOP:
            return
        name = self.names.get(pc)
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "wlan_mlme_is_rf_test_mode_enabled":
            self.put(b, bytes([self.case["rf_mode"]]))
            result = self.case["rf_status"]
        elif name == "wlan_mlme_get_oem_eht_mlo_config":
            self.put(b, struct.pack("<I", self.case["config"]))
            result = self.case["config_status"]
        elif name == "util_scan_entry_sae_h2e_capable":
            result = self.case["h2e"]
        elif name == "qdf_trace_msg":
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failure")
        else:
            raise ValueError(f"Unexpected code at {pc:x}, service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run_case(self, case):
        self.case = case
        entry = MEM + 0x1000
        self.put(entry, bytes(0x1000))
        self.put(STACK, bytes(0x4000))
        # Offsets are observed in both functions. Synthetic pointers are never dereferenced.
        self.u64(entry + 0x588, MEM + 0x6000 if case["rsn"] else 0)
        self.u64(entry + 0x720, MEM + 0x6100 if case["multi_link"] else 0)
        self.put(entry + 0x4f4, struct.pack("<I", case["akm"]))
        self.put(entry + 0x504, struct.pack("<H", 0x80 if case["pmf"] else 0))
        self.put(entry + 0x506, bytes([case["generation"]]))
        for reg, value in ((arm.UC_ARM64_REG_X0, MEM + 0x2000),
                           (arm.UC_ARM64_REG_X1, entry),
                           (arm.UC_ARM64_REG_X2, case["mlo"]),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.start, STOP, count=10000)
        if self.uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Execution did not return")
        return self.x(0) & 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--patched-object", type=Path, help="Optional locally compiled experimental object")
    parser.add_argument("--extended", action="store_true", help="Sweep individual AKM bits and mixed masks")
    args = parser.parse_args()
    if digest(args.stock) != STOCK or digest(args.candidate) != CANDIDATE:
        raise SystemExit("Input hashes differ from the reviewed builds")
    stock, candidate = SecurityEmulator(args.stock), SecurityEmulator(args.candidate)
    patched = SecurityEmulator(args.patched_object) if args.patched_object else None
    counts, examples, patched_examples = Counter(), [], []
    # Include representative or extended synthetic masks. These are not all valid APs.
    akms = ((0, *(1 << bit for bit in range(32)), (1 << 1) | (1 << 10))
            if args.extended else (0, 1, 2, 1 << 10, (1 << 1) | (1 << 10)))
    generations = (0, 1, 2) if args.extended else (0, 2)
    for rsn, ml, mlo, pmf, akm, gen, cfg, rf, rf_status, cfg_status, h2e in itertools.product(
        range(2), range(2), range(2), range(2), akms,
        generations, (0, 1, 2, 4, 8, 1 << 15, 1 << 16, 1 << 17, 0x3000f),
        range(2), range(2), range(2), range(2)
    ):
        case = dict(rsn=rsn, multi_link=ml, mlo=mlo, pmf=pmf, akm=akm,
                    generation=gen, config=cfg, rf_mode=rf, rf_status=rf_status,
                    config_status=cfg_status, h2e=h2e)
        s, c = stock.run_case(case), candidate.run_case(case)
        counts["total"] += 1
        counts["matching" if s == c else "different"] += 1
        if patched:
            p = patched.run_case(case)
            counts["patched_matching" if s == p else "patched_different"] += 1
            if s != p:
                counts["patched_no_rsn" if not rsn else "patched_rsn"] += 1
                if len(patched_examples) < 12:
                    patched_examples.append({"case": case, "stock": s, "patched": p})
        if s != c:
            group = "no_rsn" if not rsn else "rsn"
            counts[group] += 1
            if sum(e["group"] == group for e in examples) < 12:
                examples.append({"group": group, "case": case, "stock": s, "candidate": c})
    print(json.dumps({
        "scope": "ARM64 function only, synthetic scan entries and mocked services. Not a radio test.",
        "stock_sha256": STOCK, "candidate_sha256": CANDIDATE, "extended": args.extended,
        "patched_object_sha256": digest(args.patched_object) if args.patched_object else None,
        "counts": dict(counts), "first_differences": examples,
        "first_patched_differences": patched_examples
    }, indent=2))


if __name__ == "__main__":
    main()
