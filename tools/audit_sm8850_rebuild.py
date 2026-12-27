#!/usr/bin/env python3
"""Re-test one signed NX809J module and bind its evidence to two unsigned builds."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from audit_offline_candidate import run, verify_signature

ROOT = Path(__file__).resolve().parents[1]
SUITES = {
    "qti_dynamic_hw_trip": ("test_qti_dynamic_hw_trip_emulation", 18, "dynamic hardware trip"),
    "qcom_voltage_adj": ("test_qcom_voltage_adj_emulation", 349, "voltage adjustment"),
    "qcom_edac": ("test_qcom_edac_irq_emulation", 6, "LLCC EDAC IRQ"),
    "leds_qcom_lpg": ("test_leds_qcom_lpg_emulation", 2124, "LPG frequency"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "certificate", "out"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--unsigned", type=Path, nargs=2, required=True)
    a = p.parse_args()
    module = run("modinfo", "-F", "name", str(a.stock))
    suite, count, label = SUITES[module]
    slug = module.replace("_", "-")
    payload = verify_signature(a.candidate, a.certificate)
    require(not a.unsigned[0].samefile(a.unsigned[1]), "Two separate build outputs required")
    require(all(path.read_bytes() == payload for path in a.unsigned), "Unsigned payload mismatch")
    signer = run("modinfo", "-F", "signer", str(a.candidate))
    require(signer.startswith("Coding-BR "), "Unexpected signer")
    a.out.mkdir(parents=True, exist_ok=False)

    def path(suffix):
        return a.out / f"{slug}-{suffix}"

    def execute(tool, *args):
        return subprocess.check_output([sys.executable, ROOT / "tools" / (tool + ".py"), *args], text=True)

    def save(suffix, obj):
        path(suffix).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")

    pair = ["--stock", a.stock, "--candidate", a.candidate]
    hashes = [hashlib.sha256(file.read_bytes()).hexdigest() for file in (a.stock, a.candidate)]

    def paired_report(tool, suffix, *args):
        report = json.loads(execute(tool, *pair, *args))
        require(report["match"], f"{tool} failed")
        require([report["stock_sha256"], report["candidate_sha256"]] == hashes, "Stale evidence")
        save(suffix, report)
        return report

    symbol_map = a.out / "empty-map.json"
    symbol_map.write_text("{}\n")
    options = ["--codetag-lines", "--named-bss", "--symbol-map", symbol_map]
    if module == "qti_dynamic_hw_trip":
        options += ["--anonymous-rodata-map", ROOT / "references/nx809j-qti-dynamic-hw-trip/anonymous-rodata.json"]
    paired_report("compare_module_runtime", "runtime-comparison.json", *options)
    symbol_map.unlink()
    paired_report("check_sm8850_rebuild", "checks.json", "--runtime", path("runtime-comparison.json"))
    paired_report("compare_export_classes", "export-classes.json")
    path("function-comparison.json").write_text(execute("compare_ledtrig_functions", *pair))
    suffix = "irq-emulation.json" if module == "qcom_edac" else "emulation.json"
    simulation = paired_report(suite, suffix)
    cases = simulation.get("case_count", len(simulation.get("cases", []))) + simulation.get("sweep_count", 0)
    require(cases == count, "Unexpected simulation count")
    if module == "leds_qcom_lpg":
        host = execute("test_leds_qcom_lpg").strip()
        require(host == "PASS: 8 simulated LPG frequency checks", "LPG host suite failed")
    else:
        host = f"PASS: {count} simulated {label} checks"
    host_file = path("host.txt" if module == "qcom_voltage_adj" else "host-test.txt")
    host_file.write_text(host + "\n")
    audit = json.loads(execute("audit_offline_candidate", *pair, "--certificate", a.certificate,
                               "--runtime-result", path("runtime-comparison.json"), "--host-result", host_file))
    require(audit["status"] == "OFFLINE_RUNTIME_MATCH" and audit["strict_runtime_match"], "Audit failed")
    audit.update(signer=signer, emulated_cases=cases, emulation_passed=True, metadata_checks_passed=True)
    save("candidate.json", audit)
    save("reproducibility.json", {
        "unsigned_build_sha256": [hashlib.sha256(file.read_bytes()).hexdigest() for file in a.unsigned],
        "byte_identical": True, "signed_payload_matches_both": True, "device_access": False,
    })
    print(module, audit["status"], audit["matching_function_bytes"], "functions,", cases, "ARM64 cases")


if __name__ == "__main__":
    main()
