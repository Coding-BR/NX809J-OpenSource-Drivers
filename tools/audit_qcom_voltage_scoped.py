#!/usr/bin/env python3
"""Check the documented, limited offline evidence for qcom_voltage_adj."""
import argparse
import json
from pathlib import Path

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("strict", "functions", "runtime", "emulation"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    strict, functions, runtime, emulation = (
        json.loads(p.read_text()) for p in (args.strict, args.functions, args.runtime, args.emulation))
    require(strict["cms_verified"] and strict["versions_match"] and strict["exports_match"]
            and strict["vermagic_flags_match_with_crcs"] and strict["host_passed"],
            "Signature, versions, exports, flags or host evidence failed")
    require((strict["stock_sha256"], strict["candidate_signed_sha256"]) ==
            (runtime["stock_sha256"], runtime["candidate_sha256"]) ==
            (emulation["stock_sha256"], emulation["candidate_sha256"]), "Artifact hashes differ")
    differing = sorted(k for k, v in functions.items()
                       if not (v["stock"] and v["candidate"] and
                               v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]))
    require(differing == ["qvadj_set_next_voltage_overrides", "qvadj_set_overrides"]
            and len(functions) == 10, "Unexpected function differences")
    require(all(v["direct_external_branches_match"] and v["indirect_call_count_matches"]
                for v in functions.values()), "External call pattern differs")
    require(runtime["named_rodata"]["match"] and runtime["named_data"]["match"] and
            runtime["named_bss"]["match"] and runtime["allocation_tags"]["match"],
            "Named data differs")
    require([k for k, v in runtime["sections"].items() if not v["match"]] == [".rela.text"],
            "Unexpected relocation section difference")
    rel = runtime["sections"][".rela.text"]
    for side in ("stock_only", "candidate_only"):
        require(all(item[0].split("+")[0] in differing for item in rel[side]),
                "Relocation difference outside scoped functions")
    require({k for k, v in runtime["content_sections"].items() if not v} ==
            {".text", ".init.eh_frame"}, "Unexpected content difference")
    require(emulation["match"] and emulation["case_count"] == 17 and
            emulation["sweep_count"] == 320 and not emulation["sweep_failures"],
            "Simulated checks failed")
    report = {
        "status": "OFFLINE_SCOPED_MATCH",
        "stock_sha256": strict["stock_sha256"],
        "candidate_signed_sha256": strict["candidate_signed_sha256"],
        "certificate_sha256": strict["certificate_sha256"],
        "cms_verified": True, "versions_match": True, "exports_match": True,
        "version_entries": strict["version_entries"], "export_entries": strict["export_entries"],
        "identical_function_bytes": 8, "function_entries": 10,
        "different_functions": differing, "simulated_checks": 337,
        "sweep_sha256": emulation["sweep_sha256"],
        "strict_runtime_match": False,
        "limits": ["Two functions have different instruction bytes and relocations.",
                   "The .init.eh_frame content differs.",
                   "Synthetic regmap tests do not establish hardware behavior."],
        "device_writes": False, "kernel_acceptance_tested": False, "hardware_tested": False,
    }
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
