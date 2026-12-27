#!/usr/bin/env python3
"""Check the limited offline evidence for qti_dynamic_hw_trip."""
import argparse
import json
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("strict", "functions", "runtime", "emulation"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    strict, functions, runtime, emulation = (
        json.loads(path.read_text()) for path in (a.strict, a.functions, a.runtime, a.emulation))
    require(strict["cms_verified"] and strict["versions_match"] and strict["exports_match"]
            and strict["vermagic_flags_match_with_crcs"] and strict["host_passed"],
            "Signature, ABI flags, versions or test failed")
    hashes = (strict["stock_sha256"], strict["candidate_signed_sha256"])
    require(hashes == (runtime["stock_sha256"], runtime["candidate_sha256"]) ==
            (emulation["stock_sha256"], emulation["candidate_sha256"]), "Artifact hashes differ")
    different = sorted(n for n, v in functions.items() if not v["stock"] or not v["candidate"]
                       or v["stock"]["raw_sha256"] != v["candidate"]["raw_sha256"])
    require(different == ["qcom_dynamic_hw_thermal_trip_probe"] and len(functions) == 6,
            "Unexpected function differences")
    require(all(v["direct_external_branches_match"] and v["indirect_call_count_matches"]
                for v in functions.values()), "Call patterns differ")
    require(all(runtime[k]["match"] for k in ("named_data", "named_rodata", "named_bss", "allocation_tags")),
            "Named data or allocation tags differ")
    require([k for k, v in runtime["sections"].items() if not v["match"]] == [".rela.text"],
            "Unexpected relocation section differences")
    rel = runtime["sections"][".rela.text"]
    require(all(item[0].split("+")[0] == different[0] for side in ("stock_only", "candidate_only")
                for item in rel[side]), "Relocation difference outside probe")
    require([k for k, v in runtime["content_sections"].items() if not v] == [".text"],
            "Unexpected section content differences")
    require(emulation["match"] and emulation["case_count"] == 18
            and all(c["match"] for c in emulation["cases"]), "Emulation failed")
    print(json.dumps({
        "status": "OFFLINE_SCOPED_MATCH", "stock_sha256": hashes[0],
        "candidate_signed_sha256": hashes[1], "certificate_sha256": strict["certificate_sha256"],
        "cms_verified": True, "versions_match": True, "exports_match": True,
        "version_entries": strict["version_entries"], "export_entries": strict["export_entries"],
        "identical_function_bytes": 5, "function_entries": 6, "different_functions": different,
        "simulated_checks": 18, "strict_runtime_match": False, "device_writes": False,
        "kernel_acceptance_tested": False, "hardware_tested": False,
        "limits": ["Probe instructions and relocations differ.",
                   "Vendor SCMI callback types are inferred from ABI and KCFI hashes.",
                   "Simulated services do not validate physical thermal behavior."]
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
