# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PORT = ROOT / "variants/nx809j-fastrpc-port"
EVIDENCE = ROOT / "validation/fastrpc-adsprpc-20261231"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class FastRpcReviewTests(unittest.TestCase):
    def test_pinned_sources_and_headers(self):
        plan = load(PORT / "sources.json")
        self.assertEqual(sha(PORT / "Kbuild"), plan["kbuild_sha256"])
        for name, spec in plan["files"].items():
            with self.subTest(name=name):
                self.assertEqual(sha(PORT / name), spec["local_sha256"])
                self.assertIn("/" + name, spec["url"])
        for name, digest in plan["external_headers"].items():
            with self.subTest(header=name):
                self.assertEqual(sha(ROOT / name), digest)

    def test_signal_emulation_evidence(self):
        report = load(ROOT / "validation/frpc-adsprpc-20261231-candidate.json")
        signal = load(ROOT / "validation/fastrpc-adsprpc-source-20261231/signal-arm64.json")
        self.assertEqual(signal["candidate_sha256"], report["candidate_sha256"])
        self.assertEqual(signal["stock_sha256"], report["stock_sha256"])
        self.assertEqual(signal["cases"], 8750)
        self.assertEqual(signal["differences"], 0)
        self.assertEqual(signal["layout"]["nx_layout_signal_size"], 40)

    def test_ioctl_emulation_evidence(self):
        report = load(ROOT / "validation/frpc-adsprpc-20261231-candidate.json")
        ioctl = load(ROOT / "validation/fastrpc-adsprpc-source-20261231/ioctl-arm64.json")
        self.assertEqual(ioctl["candidate_sha256"], report["candidate_sha256"])
        self.assertEqual(ioctl["stock_sha256"], report["stock_sha256"])
        self.assertEqual(ioctl["cases"], 480)
        self.assertEqual(ioctl["cached_info_cases"], 54)
        self.assertEqual(ioctl["dispatch_error_cases"], 40)
        self.assertEqual(len(ioctl["commands"]), 13)
        self.assertEqual(ioctl["differences"], 0)
        self.assertIn("__arch_copy_to_user", ioctl["observed_services"])

    def test_scm_chain_evidence(self):
        folder = ROOT / "validation/fastrpc-adsprpc-source-20261231"
        scm = load(folder / "scm-chain.json")
        runtime = load(folder / "scm-runtime.json")
        functions = load(folder / "scm-functions.json")
        self.assertEqual(scm["matching_import_versions"], 93)
        self.assertEqual(scm["matching_export_versions"], 98)
        self.assertEqual(len(scm["source_imports"]), 13)
        self.assertEqual(scm["diagnostic_import_count"], 80)
        self.assertEqual(scm["matching_raw_functions"], 132)
        self.assertEqual(len(functions), 132)
        self.assertTrue(runtime["object_normalized_match"])
        self.assertEqual(runtime["candidate_sha256"], scm["candidate_sha256"])
        self.assertFalse(scm["device_test"])

    def test_evidence_remains_partial(self):
        report = load(ROOT / "validation/frpc-adsprpc-20261231-candidate.json")
        build = load(EVIDENCE / "build-report.json")
        branches = load(EVIDENCE / "branches.json")
        runtime = load(EVIDENCE / "runtime.json")
        source = load(ROOT / "validation/fastrpc-adsprpc-source-20261231/source-abi.json")
        source_build = load(ROOT / "validation/fastrpc-adsprpc-source-20261231/build-report.json")
        self.assertEqual(report["candidate_sha256"], source_build["candidate_sha256"])
        self.assertEqual(source["kernel_source_crcs"], 180)
        self.assertEqual(source["module_source_crcs"], 4)
        self.assertEqual(source["memory_import_count"], 104)
        self.assertEqual(source["memory_source_imports"], 7)
        self.assertEqual(source["providers"]["mem_buf_dev"]["unresolved_transitive_imports"], [])
        self.assertEqual(source["providers"]["gh_rm_drv"]["unresolved_transitive_imports"], [])
        self.assertEqual(source["providers"]["gh_rm_heap_manager"]["unresolved_transitive_imports"], [])
        self.assertEqual(source["providers"]["gh_rm_drv"]["matching_import_versions"], 85)
        self.assertEqual(source["providers"]["gh_rm_heap_manager"]["matching_import_versions"], 19)
        self.assertEqual(len(source["providers"]["gh_rm_drv"]["source_imports"]), 13)
        chain_dir = ROOT / "validation/fastrpc-adsprpc-source-20261231"
        chain = load(chain_dir / "gunyah-chain.json")
        self.assertEqual(len(chain["source_exports"]), 20)
        self.assertEqual(sha(chain_dir / "gunyah-chain.symvers"), chain["source_symvers_sha256"])
        self.assertEqual(len(chain["modules"]["qcom-scm"]["import_crc_differences"]), 11)
        self.assertFalse(chain["modules"]["mem-prot"]["import_crc_differences"])
        self.assertEqual(sha(ROOT / "validation/fastrpc-adsprpc-source-20261231/source-providers.symvers"),
                         source["source_symvers_sha256"])
        self.assertEqual(report["stock_sha256"], build["stock_sha256"])
        self.assertEqual(report["stock_sha256"], build["stock_sha256"])
        self.assertEqual(build["matching_import_crcs"], 184)
        self.assertEqual(build["matching_exports"], 3)
        self.assertEqual(branches["branch_normalized_matches"], 223)
        self.assertEqual(set(branches["unresolved_functions"]),
                         {"fastrpc_device_ioctl", "fastrpc_dspsignal_wait"})
        self.assertFalse(runtime["match"])
        self.assertFalse(report["device_test"])
        self.assertFalse(report["signed"])


if __name__ == "__main__":
    unittest.main()
