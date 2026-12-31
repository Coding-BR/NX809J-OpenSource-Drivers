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

    def test_evidence_remains_partial(self):
        report = load(ROOT / "validation/frpc-adsprpc-20261231-candidate.json")
        build = load(EVIDENCE / "build-report.json")
        branches = load(EVIDENCE / "branches.json")
        runtime = load(EVIDENCE / "runtime.json")
        self.assertEqual(report["candidate_sha256"], build["candidate_sha256"])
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
