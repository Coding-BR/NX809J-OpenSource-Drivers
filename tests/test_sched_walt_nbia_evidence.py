import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text())


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


class NbiaEvidenceTests(unittest.TestCase):
    def test_runqueue_dump_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        evidence = load("validation/sched-walt-rq-dump.json")
        self.assertTrue(evidence["passed"])
        self.assertFalse(evidence["failures"])
        self.assertEqual(evidence["candidate_sha256"], report["object_sha256"])
        self.assertEqual(evidence["stock_sha256"], report["stock_sha256"])
        self.assertEqual(evidence["cases"], 128)

    def test_safg_adjust_trace_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        trace = load("validation/sched-walt-safg-adjust-trace.json")
        self.assertTrue(trace["passed"])
        self.assertFalse(trace["failures"])
        self.assertEqual(trace["candidate_sha256"], report["object_sha256"])
        self.assertEqual(trace["stock_sha256"], report["stock_sha256"])
        self.assertEqual(trace["cases"], 4000)
        self.assertEqual(trace["trace_events"], 2279)
        self.assertEqual(trace["unused_return_differences"], 1965)

    def test_safg_enabled_trace_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        trace = load("validation/sched-walt-safg-trace.json")
        self.assertTrue(trace["passed"])
        self.assertFalse(trace["failures"])
        self.assertEqual(trace["candidate_sha256"], report["object_sha256"])
        self.assertEqual(trace["stock_sha256"], report["stock_sha256"])
        self.assertEqual(trace["cases"], 1200)
        self.assertEqual(trace["calc_events"], 431)
        self.assertEqual(trace["zero_divisor_calc_events"], 251)
        self.assertEqual(trace["update_events"], 431)
        self.assertEqual(trace["stock_update_payload_differences"], 431)

    def test_sources_and_patches_are_pinned(self):
        report = load("validation/sched-walt-nbia-review.json")
        for name, digest in report["nbia_source_sha256"].items():
            self.assertEqual(sha("variants/nbia-reconstruction/sched-walt/" + name), digest)
        prefix = "references/nx809j-sched-walt-lineage/"
        for field, name in (("lineage_manifest_sha256", "source-manifest.json"),
                            ("hybrid_patch_sha256", "oneplus-hybrid.patch"),
                            ("nbia_update_history_patch_sha256", "nbia-update-history.patch"),
                            ("nbia_fork_patch_sha256", "nbia-fork.patch"),
                            ("nbia_init_patch_sha256", "nbia-init.patch"),
                            ("nbia_ilb_patch_sha256", "nbia-ilb.patch"),
                            ("nbia_setcpu_patch_sha256", "nbia-setcpu.patch"),
                            ("nbia_predicted_demand_patch_sha256", "nbia-predicted-demand.patch"),
                            ("nbia_rotation_patch_sha256", "nbia-rotation.patch"),
                            ("nbia_giant_capacity_patch_sha256", "nbia-giant-capacity.patch"),
                            ("nbia_core_need_patch_sha256", "nbia-core-need.patch"),
                            ("nbia_inject_sleep_patch_sha256", "nbia-inject-sleep.patch"),
                            ("nbia_safg_tick_init_patch_sha256", "nbia-safg-tick-init.patch"),
                            ("safg_map_patch_sha256", "safg-map.patch"),
                            ("nbia_trace_patch_sha256", "nbia-trace.patch")):
            self.assertEqual(sha(prefix + name), report[field])

    def test_inject_sleep_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        evidence = load("validation/sched-walt-inject-sleep.json")
        self.assertTrue(evidence["passed"])
        self.assertFalse(evidence["failures"])
        self.assertEqual(evidence["candidate_sha256"], report["object_sha256"])
        self.assertEqual(evidence["stock_sha256"], report["stock_sha256"])
        self.assertEqual(evidence["cases"], 2344)
        self.assertEqual(evidence["guarded_differences"], 72)

    def test_safg_tick_init_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        evidence = load("validation/sched-walt-safg-init.json")
        self.assertTrue(evidence["passed"])
        self.assertFalse(evidence["failures"])
        self.assertEqual(evidence["candidate_sha256"], report["object_sha256"])
        self.assertEqual(evidence["stock_sha256"], report["stock_sha256"])
        self.assertEqual(evidence["cases"], 4)

    def test_comparison_scope_and_regressions(self):
        base = load("validation/sched-walt-source-review.json")
        report = load("validation/sched-walt-nbia-review.json")
        comparison = load("validation/sched-walt-variant-comparison.json")["comparisons"]["nbia"]
        self.assertFalse(report["installed"])
        self.assertFalse(report["device_test"])
        self.assertEqual(report["matching_stock_export_crcs"], 24)
        self.assertEqual(report["diagnostic_config_overrides"], ["CONFIG_QCOM_SOCINFO=1"])
        for key in ("raw_differences", "normalized_differences", "stock_only_functions"):
            self.assertEqual(set(comparison[key]["resolved"]), set(base[key]) - set(report[key]))
            self.assertEqual(set(comparison[key]["regressed"]), set(report[key]) - set(base[key]))
            self.assertFalse(comparison[key]["regressed"])
        self.assertFalse(comparison["export_crc_regressions"])

    def test_reproducible_build_evidence(self):
        report = load("validation/sched-walt-nbia-review.json")
        repro = load("validation/sched-walt-nbia-reproducibility.json")
        self.assertEqual(repro["build_count"], 2)
        self.assertTrue(repro["byte_identical"])
        self.assertEqual(repro["object_sha256"], report["object_sha256"])
        self.assertFalse(repro["device_test"])

    def test_trace_metadata_matches_stock(self):
        report = load("validation/sched-walt-nbia-review.json")
        traces = load("validation/sched-walt-trace-metadata.json")
        self.assertTrue(traces["passed"])
        self.assertEqual(traces["stock_sha256"], report["stock_sha256"])
        self.assertEqual(traces["candidate_sha256"], report["object_sha256"])
        self.assertEqual(len(traces["events"]), 5)
        self.assertTrue(all(event["matches"] for event in traces["events"].values()))

    def test_history_regression(self):
        report = load("validation/sched-walt-nbia-review.json")
        regression = load("validation/sched-walt-history-regression.json")
        self.assertTrue(regression["passed"])
        self.assertEqual(regression["candidate_sha256"], report["object_sha256"])
        self.assertEqual(regression["stock_sha256"], report["stock_sha256"])
        self.assertEqual(regression["previous"], {"cases": 2000, "mismatches": 552})
        self.assertEqual(regression["candidate"], {"cases": 2000, "mismatches": 0})

    def test_core_need_regression(self):
        report = load("validation/sched-walt-nbia-review.json")
        regression = load("validation/sched-walt-core-need-regression.json")
        self.assertTrue(regression["passed"])
        self.assertEqual(regression["candidate_sha256"], report["object_sha256"])
        self.assertEqual(regression["stock_sha256"], report["stock_sha256"])
        self.assertEqual(regression["candidate"]["cases"], 12144)
        self.assertEqual(regression["candidate"]["failures"], 0)
        self.assertEqual(regression["previous"]["failures"], 57)

    def test_giant_capacity_regression(self):
        report = load("validation/sched-walt-nbia-review.json")
        regression = load("validation/sched-walt-giant-capacity-regression.json")
        self.assertTrue(regression["passed"])
        self.assertEqual(regression["candidate_sha256"], report["object_sha256"])
        self.assertEqual(regression["stock_sha256"], report["stock_sha256"])
        self.assertEqual(regression["candidate"]["cases"], 27648)
        self.assertEqual(regression["candidate"]["failures"], 0)
        self.assertEqual(regression["previous"]["failures"], 2304)

    def test_rotation_regression(self):
        report = load("validation/sched-walt-nbia-review.json")
        regression = load("validation/sched-walt-rotation-regression.json")
        self.assertTrue(regression["passed"])
        self.assertEqual(regression["candidate_sha256"], report["object_sha256"])
        self.assertEqual(regression["stock_sha256"], report["stock_sha256"])
        self.assertEqual(regression["cases"], 17280)
        self.assertEqual(regression["failures"], 0)
        self.assertEqual(regression["previous"]["failures"], 10832)

    def test_setcpu_regression(self):
        report = load("validation/sched-walt-nbia-review.json")
        regression = load("validation/sched-walt-setcpu-regression.json")
        self.assertTrue(regression["passed"])
        self.assertEqual(regression["candidate_sha256"],
                         load("validation/sched-walt-history-regression.json")["previous_sha256"])
        self.assertEqual(regression["stock_sha256"], report["stock_sha256"])
        self.assertEqual(regression["previous"]["cases"], 1536)
        self.assertEqual(regression["previous"]["mismatches"], 736)
        self.assertEqual(regression["candidate"], {"cases": 1536, "mismatches": 0})

    def test_emulation_evidence_matches_object(self):
        report = load("validation/sched-walt-nbia-review.json")
        emulation = load("validation/sched-walt-nbia-emulation.json")
        self.assertTrue(emulation["passed"])
        self.assertFalse(emulation["failures"])
        self.assertEqual(emulation["stock_sha256"], report["stock_sha256"])
        self.assertEqual(emulation["candidate_sha256"], report["object_sha256"])
        self.assertEqual(emulation["cases_by_function"]["nbia_task_demand_boost"], 1460)
        self.assertEqual(emulation["cases_by_function"]["nbia_fork_init"], 500)
        for name, count in (("change_affinity", 384), ("change_allowed", 6),
                            ("q_affinity_work", 128), ("nbia_affinity_ctrl_work", 192),
                            ("nbia_sched_setaffinity_early", 500), ("nbia_update_cpus_allowed", 500)):
            self.assertEqual(emulation["cases_by_function"][name], count)
        for name in ("sched_nbia_debug", "sched_nbia_queuework_enable",
                     "sched_nbia_rate_tns", "sched_nbia_rbuffer_size"):
            self.assertEqual(emulation["cases_by_function"][name + "_store_show"], 34)
        for name, count in (("get_early_migrate", 30), ("migrate_store_show", 96),
                            ("migrate_candidate_safety", 4)):
            self.assertEqual(emulation["cases_by_function"][name], count)
        for name, count in (("check_scpt_child_state", 384), ("q_restore_cfs_task", 24),
                            ("restore_task_to_cfs_work", 54), ("q_restore_log_safety", 1)):
            self.assertEqual(emulation["cases_by_function"][name], count)
        for name in ("sched_class_persisted_debug", "sched_class_persisted_active_tms"):
            self.assertEqual(emulation["cases_by_function"][name + "_store_show"], 28)
        self.assertEqual(emulation["cases_by_function"]["priority_store_show"], 16)
        self.assertEqual(emulation["cases_by_function"]["priority_candidate_safety"], 1)
        self.assertEqual(emulation["cases_by_function"]["nbia_wakeup_new_task"], 2028)
        self.assertEqual(emulation["cases_by_function"]["wakeup_candidate_null_safety"], 1)
        self.assertEqual(emulation["cases_by_function"]["atoi"], 9)
        self.assertEqual(emulation["cases_by_function"]["affinity_sysfs_store_show"], 4)
        self.assertEqual(emulation["cases_by_function"]["affinity_sysfs_candidate_safety"], 2)
        self.assertEqual(emulation["cases_by_function"]["scp_config_store_show"], 374)
        for name, count in (("q_scp_work", 1400), ("scp_work", 1800),
                            ("nbia_android_rvh_wakeup_success", 2), ("scp_candidate_safety", 2)):
            self.assertEqual(emulation["cases_by_function"][name], count)
        self.assertEqual(emulation["cases_by_function"]["nbia_init_attributes"], 1)
        self.assertEqual(emulation["cases_by_function"]["nbia_init_failure_safety"], 6)
        self.assertEqual(emulation["cases_by_function"]["safg_adjust_util"], 4000)
        self.assertEqual(emulation["cases_by_function"]["safg_adjust_candidate_safety"], 3)
        self.assertEqual(emulation["cases_by_function"]["safg_sau_update_tick_handler"], 2500)
        self.assertEqual(emulation["cases_by_function"]["safg_tick_candidate_safety"], 1)
        self.assertEqual(emulation["cases_by_function"]["walt_find_new_ilb"], 2000)
        self.assertEqual(emulation["cases_by_function"]["android_rvh_update_misfit_status"], 128)
        self.assertEqual(emulation["cases_by_function"]["task_fits_max"], 2880)
        self.assertEqual(emulation["cases_by_function"]["android_rvh_enqueue_task"], 3072)
        self.assertEqual(emulation["cases_by_function"]["android_rvh_set_task_cpu"], 1536)
        self.assertEqual(emulation["cases_by_function"]["update_history"], 2000)
        self.assertEqual(emulation["cases_by_function"]["walt_update_task_ravg"], 4608)
        self.assertEqual(emulation["cases_by_function"]["android_vh_dup_task_struct"], 6)
        self.assertEqual(emulation["cases_by_function"]["android_rvh_wake_up_new_task"], 16)
        self.assertEqual(emulation["cases_by_function"]["smart_freq_init"], 110)
        self.assertEqual(emulation["cases_by_function"]["early_walt_config"], 40)
        self.assertEqual(emulation["cases_by_function"]["walt_config"], 44)
        self.assertEqual(emulation["cases_by_function"]["walt_map_util_freq"], 2500)
        self.assertEqual(emulation["cases_by_function"]["walt_frequency_candidate_safety"], 3)
        for name in ("addItem", "clear", "getMostFrequent", "dump", "createRingBuffer"):
            self.assertGreater(emulation["cases_by_function"][name], 0)


if __name__ == "__main__":
    unittest.main()
