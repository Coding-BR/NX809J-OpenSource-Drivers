#!/usr/bin/env python3
"""Compare selected chain-mask decisions in two local ARM64 modules."""
import argparse
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

from test_qcacld3_mac_arm64 import Emulator, MEM, STACK, STOP, arm


class ChainEmulator(Emulator):
    def __init__(self, path):
        super().__init__(
            path, function="wma_validate_txrx_chain_mask", helpers=(),
            services={"__cds_get_context", "qdf_trace_msg",
                      "wma_check_txrx_chainmask", "__stack_chk_fail"})

    def hook(self, uc, pc, size, _):
        if any(lo <= pc < hi for lo, hi in self.ranges) or pc == STOP:
            return
        name = self.names.get(pc)
        if name == "__cds_get_context":
            result = 0 if self.case["missing"] == 1 else MEM + 0x1000
        elif name == "qdf_trace_msg":
            result = 0
        elif name == "wma_check_txrx_chainmask":
            chains, value = (self.x(i) & 0xffffffff for i in range(2))
            self.events.append(["check", chains, value])
            signed = value if value < 0x80000000 else value - 0x100000000
            if chains > 8:
                raise ValueError("Unsupported chain count in fixture")
            result = int(not 1 <= signed <= (1 << chains) - 1)
        else:
            raise ValueError(f"Unexpected service {name} at {pc:x}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run(self, case):
        self.case, self.events = case, []
        self.put(MEM, bytes(0x10000))
        self.put(STACK, bytes(0x4000))
        self.u64(MEM + 0x1000 + 0x18, 0 if case["missing"] == 2 else MEM + 0x2000)
        self.u64(MEM + 0x2000 + 0xaf0, 0 if case["missing"] == 3 else MEM + 0x4000)
        target = MEM + 0x4000
        self.put(target + 0x1e6, bytes([case["valid"]]))
        self.put(target + 0x1f8, case["count"].to_bytes(4, "little"))
        self.put(target + 0x2b0, case["chains"].to_bytes(4, "little"))
        for i, mask in enumerate(case["caps"]):
            self.put(target + 0x430 + 0x100 * i, mask.to_bytes(4, "little"))
            self.put(target + 0x490 + 0x100 * i, mask.to_bytes(4, "little"))
        self.u64(MEM + 0x8000 + 0x710, 0x123456789abcdef0)
        for reg, value in (
            (arm.UC_ARM64_REG_X0, case["id"]),
            (arm.UC_ARM64_REG_X1, case["value"]),
            (arm.UC_ARM64_REG_X30, STOP),
            (arm.UC_ARM64_REG_SP, STACK + 0x3ff0),
        ):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.start, STOP, count=50000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return {"status": self.x(0) & 0xffffffff, "checks": self.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--summary", action="store_true", help="Keep one example per parameter ID")
    parser.add_argument("--require-match", action="store_true", help="Exit with failure on differences")
    args = parser.parse_args()
    stock, candidate = (ChainEmulator(p) for p in (args.stock, args.candidate))
    fixtures = [
        dict(missing=0, valid=1, count=1, chains=2, caps=[1]),
        dict(missing=0, valid=1, count=2, chains=2, caps=[1, 2]),
        dict(missing=0, valid=1, count=1, chains=2, caps=[0]),
        dict(missing=0, valid=0, count=1, chains=2, caps=[3]),
        dict(missing=0, valid=1, count=11, chains=2, caps=[]),
        *(dict(missing=i, valid=1, count=1, chains=2, caps=[1]) for i in (1, 2, 3)),
    ]
    ids = (0, 1, 2, 3, 71, 72, 73, 74, 75, 76, 0xffffffff)
    values = (0, 1, 2, 3, 4, 7, 8, 0x80000000, 0xffffffff)
    total, differences = 0, []
    for fixture in fixtures:
        for param in ids:
            for value in values:
                case = {**fixture, "id": param, "value": value}
                a, b = stock.run(case), candidate.run(case)
                total += 1
                if a != b:
                    differences.append({"case": case, "stock": a, "candidate": b})

    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()

    counts = Counter(d["case"]["id"] for d in differences)
    examples = {}
    for difference in differences:
        examples.setdefault(difference["case"]["id"], difference)
    print(json.dumps({
        "scope": "Selected ARM64 chain-mask decisions with synthetic context",
        "stock_sha256": digest(args.stock),
        "candidate_sha256": digest(args.candidate),
        "cases": total,
        "matching": total - len(differences),
        "status_differences": sum(d["stock"]["status"] != d["candidate"]["status"]
                                  for d in differences),
        "differences_by_id": dict(counts),
        "differences": list(examples.values()) if args.summary else differences,
        "limitations": [
            "Context offsets are inferred from disassembly.",
            "Logging and the range-check helper are mocked.",
            "No radio firmware or hardware is exercised.",
        ],
    }, indent=2))
    if args.require_match and differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
