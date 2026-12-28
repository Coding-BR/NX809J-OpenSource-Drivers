#!/usr/bin/env python3
"""Check retained SMP2P evidence without claiming remote firmware validation."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def read(name):
    return json.loads((V / name).read_text())


def main():
    audit = read("smp2p-sleepstate-candidate.json")
    runtime = read("smp2p-sleepstate-runtime-comparison.json")
    funcs = read("smp2p-sleepstate-function-comparison.json")
    abi = read("smp2p-sleepstate-abi-comparison.json")
    emu = read("smp2p-sleepstate-notifier-emulation.json")
    assert runtime["stock_sha256"] == emu["stock_sha256"] == abi["stock_sha256"] == audit["stock_sha256"]
    assert runtime["candidate_sha256"] == emu["candidate_sha256"] == audit["candidate_signed_sha256"]
    assert runtime["match"] and runtime["object_normalized_match"]
    assert len(funcs) == audit["stock_functions"] == audit["candidate_functions"] == 4
    assert all(v["stock"] and v["candidate"] and
               v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in funcs.values())
    assert abi["matching"] == len(abi["symbols"]) == 4
    assert all(v["match"] and v["probe"] == v["stock"] for v in abi["symbols"].values())
    assert len(emu["cases"]) == 8 and all(v["match"] for v in emu["cases"].values())
    assert audit["versions_match"] and audit["cms_verified"]
    print(json.dumps({"status": "PASS_OFFLINE_COMPARISON", "functions": 4,
        "provider_crcs": 4, "emulation_cases": 8, "stock_sha256": audit["stock_sha256"],
        "candidate_signed_sha256": audit["candidate_signed_sha256"],
        "firmware_contract_verified": False, "kernel_acceptance_tested": False,
        "device_access": False}, indent=2))


if __name__ == "__main__":
    main()
