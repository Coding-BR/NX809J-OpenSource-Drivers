import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("haptic_probe", ROOT / "tools/probe_haptic_86938_oneplus.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class HapticOneplusProbeTests(unittest.TestCase):
    def test_manifest_is_pinned(self):
        entries = json.loads(probe.MANIFEST.read_text())
        self.assertEqual(len(entries), 8)
        for entry in entries:
            self.assertIn(entry["revision"], entry["url"])
            self.assertEqual(len(entry["sha256"]), 64)

    def test_source_mapping_and_hash_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = b"aw8693xs_func_list\r\n"
            source = root / "cache/aw_haptic/example.c"
            source.parent.mkdir(parents=True)
            source.write_bytes(data)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps([{"path": "aw_haptic/example.c",
                                             "sha256": hashlib.sha256(data).hexdigest()}]))
            with patch.object(probe, "MANIFEST", manifest):
                probe.prepare_sources(root / "cache", root / "output")
                self.assertEqual((root / "output/aw_haptic/example.c").read_bytes(),
                                 b"aw8693x_func_list\n")
                source.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    probe.prepare_sources(root / "cache", root / "other")

    def test_layout_hypotheses_are_scoped(self):
        layout = json.loads((ROOT / "validation/haptic-86938-oneplus-probe/layout.json").read_text())
        rows = {row["function"]: row["differences"][0] for row in layout["matches"]}
        self.assertEqual(rows["aw8693x_auto_bst_enable"]["candidate_field_hypotheses"], ["auto_boost"])
        self.assertEqual(rows["aw8693x_set_ram_addr"]["candidate_field_hypotheses"], ["ram.base_addr"])
        self.assertEqual(rows["aw8693x_set_ram_addr"]["stock_offset"], 0x458)

    def test_i2c_simulation_scope(self):
        evidence = ROOT / "validation/haptic-86938-oneplus-probe"
        result = json.loads((evidence / "i2c-emulation.json").read_text())
        layout = json.loads((evidence / "layout.json").read_text())
        self.assertEqual(result["candidate_sha256"], layout["candidate_sha256"])
        for name in ("aw8693x_auto_bst_enable", "aw8693x_set_ram_addr", "aw8693x_vbat_mode_config"):
            cases = [x for x in result["cases"] if x["function"] == name]
            self.assertEqual(len(cases), 5)
            self.assertEqual(sum(x["events_match"] for x in cases),
                             0 if name == "aw8693x_vbat_mode_config" else 5)

    def test_evidence_is_partial(self):
        evidence = ROOT / "validation/haptic-86938-oneplus-probe"
        report = json.loads((evidence / "report.json").read_text())
        functions = json.loads((evidence / "functions.json").read_text())
        shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
        self.assertEqual(len(shared), report["shared_function_names"])
        self.assertEqual(sum(v["direct_external_branches_match"] and
                             v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"]
                             for v in shared), report["raw_matches"])
        self.assertFalse(report["module_built"])
        self.assertFalse(report["device_test"])

    def test_modpost_attempt_is_not_a_validated_module(self):
        evidence = ROOT / "validation/haptic-86938-nx809j-chip-ops"
        report = json.loads((evidence / "report.json").read_text())
        attempt = json.loads((evidence / "modpost.json").read_text())
        self.assertEqual(attempt["candidate_object_sha256_before"], report["candidate_object_sha256"])
        self.assertEqual(attempt["candidate_object_sha256_after"], report["candidate_object_sha256"])
        self.assertNotEqual(attempt["build_exit_code"], 0)
        self.assertFalse(attempt["kernel_module_symvers_present"])
        self.assertFalse(attempt["module_built"])
        self.assertFalse(attempt["device_test"])

    def test_chip_operations_evidence(self):
        evidence = ROOT / "validation/haptic-86938-nx809j-chip-ops"
        report = json.loads((evidence / "report.json").read_text())
        functions = json.loads((evidence / "functions.json").read_text())
        simulation = json.loads((evidence / "chip-ops-emulation.json").read_text())
        shared = [v for v in functions.values() if v["stock"] and v["candidate"]]
        self.assertEqual(report["variant"], "nx809j_chip_ops")
        self.assertEqual(report["raw_matches"], sum(
            v["direct_external_branches_match"] and
            v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in shared))
        self.assertEqual(simulation["candidate_sha256"], report["candidate_object_sha256"])
        self.assertEqual(simulation["stock_sha256"], report["stock_sha256"])
        self.assertEqual(len(simulation["cases"]), 598)
        self.assertTrue(all(c["match"] for c in simulation["cases"]))
        for operation in ("set_pwm", "set_bst_vol"):
            inputs = {c["input"] for c in simulation["cases"] if c["operation"] == operation}
            self.assertEqual(inputs, set(range(256)))
        self.assertFalse(report["module_built"])
        self.assertFalse(report["device_test"])

    def test_reviewed_source_hashes(self):
        manifest = json.loads((ROOT / "references/nx809j-haptic-86938-chip-ops/sources.json").read_text())
        for path, entry in manifest["generated_files"].items():
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), entry["sha256"])

    def test_function_span_rejects_ambiguous_definitions(self):
        source = "static void example(void) { if (1) { run(); } }\n"
        start, end = probe.function_span(source, "example")
        self.assertEqual(source[start:end], source.rstrip())
        with self.assertRaises(ValueError):
            probe.function_span(source + source, "example")


if __name__ == "__main__":
    unittest.main()
