#!/usr/bin/env python3
"""Cross-check the public NX809J reports without a device or binary artifacts."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "validation" / ("zte-power-supply-" + name + ".json")).read_text())


class PowerSupplyEvidence(unittest.TestCase):
    def test_device_and_candidate_identity(self):
        device = read("device-recheck")
        audit = read("abi-complete")
        trace = read("type-trace")
        other = read("nx769j")
        self.assertEqual(device["model"], "NX809J")
        for item in device["modules"].values():
            self.assertEqual(item["initstate"], "live")
            self.assertTrue(item["file_build_id"])
            self.assertEqual(item["file_build_id"], item["loaded_build_id"])
        self.assertEqual(device["modules"]["zte_power_supply"]["sha256"], audit["stock_sha256"])
        self.assertNotEqual(audit["stock_sha256"], audit["candidate_sha256"])
        for report in (trace, other):
            self.assertEqual(report["stock_sha256"], audit["stock_sha256"])
        for sha in (device["local_candidate"]["sha256"], trace["candidate_sha256"],
                    other["nx809j_candidate"]["sha256"]):
            self.assertEqual(sha, audit["candidate_sha256"])

    def test_all_exports_and_consumers(self):
        device = read("device-recheck")
        audit = read("abi-complete")
        generated = read("type-trace")["cases"]["candidate"]["versions"]
        self.assertEqual(len(generated), 28)
        self.assertEqual(generated, {k: v["file_crc"] for k, v in device["exports"].items()})
        self.assertEqual(generated, {k: v["candidate_crc"] for k, v in audit["export_details"].items()})
        for item in audit["export_details"].values():
            self.assertEqual(item["stock_crc"], item["candidate_crc"])
            self.assertEqual(item["stock_elf"], item["candidate_elf"])
        self.assertEqual(audit["matching_function_kcfi"], 26)
        self.assertEqual(audit["stock_import_count"], 66)
        # The reference-lifetime fix adds get_device, corroborated by other device modules.
        self.assertEqual(audit["import_differences"], {
            "get_device": {"stock": None, "candidate": "0x2d56d2a6"}})
        self.assertEqual(audit["candidate_import_count"], 67)
        self.assertEqual(set(audit["consumers"]), {"qti_battery_charger.ko", "zte_charger_policy.ko"})
        self.assertEqual(sum(len(v["imports"]) for v in audit["consumers"].values()), 6)
        for name, consumer in audit["consumers"].items():
            observed = device["consumers"][name.removesuffix(".ko")]
            self.assertEqual(consumer["imports"].keys(), observed.keys())
            for symbol, details in consumer["imports"].items():
                self.assertEqual(details["requested"], generated[symbol])
                self.assertEqual(details["requested"], observed[symbol]["requested"])

    def test_experiment_and_btf_scope(self):
        trace = read("type-trace")
        for case, count in (("control", 8), ("property_only", 8), ("thermal", 27), ("candidate", 28)):
            self.assertEqual(trace["cases"][case]["matching_exports"], count)
        self.assertEqual(trace["cases"]["thermal"]["mismatches"], ["zte_power_supply_get_by_phandle_array"])
        self.assertEqual(trace["changes"]["control_to_thermal"]["symtypes_changed_or_added"],
                         ["s#thermal_cooling_device", "s#thermal_cooling_device_ops"])
        reference = read("nx769j")
        self.assertTrue(reference["identical_symtypes"])
        self.assertEqual(reference["matching_expanded_types"], 28)
        btf = read("btf")
        self.assertEqual(btf["matched"], btf["shared"])
        self.assertIn("STRUCT zte_power_supply", btf["absent_in_device_vmlinux"])
        self.assertTrue(btf["passed_shared_layout_check"])

    def test_physical_trial_identity(self):
        result = read("device-result")
        images = read("trial-images")
        self.assertEqual(result["status"], "PASS_BOOT_AND_IDENTITY")
        self.assertEqual(result["candidate_build_id"], result["loaded_build_id"])
        self.assertEqual(result["verified_partition_sha256"], images["test_sha256"])
        self.assertEqual(result["recovery_sha256"], images["recovery_sha256"])
        self.assertTrue(result["reboot_completed"])
        self.assertFalse(result["rollback_required"])
        self.assertEqual(result["relevant_error_markers"], [])
        self.assertEqual(len(result["samples"]), 3)
        for sample in result["samples"]:
            self.assertEqual(sample["state"], "live")
            self.assertEqual(sample["version"], "coding-br-power-supply-1")
            self.assertEqual(sample["srcversion"], result["srcversion"])

    def test_guest_and_diagnostic_sources(self):
        qemu = read("qemu")
        self.assertEqual(set(qemu["runs"]), {"minimal", "cfi_modversions"})
        for run in qemu["runs"].values():
            self.assertEqual(run["guest_result"], "PASS")
            self.assertEqual(run["passed_iterations"], 10)
            self.assertEqual(run["kernel_failure_markers"], 0)
        for name, sha in qemu["source_sha256"].items():
            source = qemu.get("historical_sources", {}).get(name, name)
            self.assertEqual(hashlib.sha256((ROOT / source).read_bytes()).hexdigest(), sha, name)
        for name, sha in read("type-trace")["source_sha256"].items():
            self.assertEqual(qemu["source_sha256"]["variants/u30-reference/zte_power_supply/" + name], sha)


if __name__ == "__main__":
    unittest.main()
