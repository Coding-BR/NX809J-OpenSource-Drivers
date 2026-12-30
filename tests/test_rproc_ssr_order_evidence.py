# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "validation"


def load(name):
    return json.loads((V / (name + ".json")).read_text())


class RprocSsrOrderEvidenceTests(unittest.TestCase):
    def test_source_change_is_only_initializer_order(self):
        record = json.loads((ROOT / "references/nx809j-rproc-qcom-common-ssr-order/sources.json").read_text())
        for kind in ("base", "candidate"):
            data = (ROOT / record[kind + "_path"]).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), record[kind + "_sha256"])
        base = (ROOT / record["base_path"]).read_text()
        old = "\t\t.name = ssr->info->name,\n\t\t.crashed = false,"
        new = "\t\t.crashed = false,\n\t\t.name = ssr->info->name,"
        self.assertEqual(base.count(old), 3)
        self.assertEqual(base.replace(old, new), (ROOT / record["candidate_path"]).read_text())

    def test_functions_runtime_and_versions(self):
        functions = load("rproc-ssr-order-functions")
        self.assertEqual(len(functions), 48)
        for row in functions.values():
            self.assertEqual(row["stock"]["raw_sha256"], row["candidate"]["raw_sha256"])
            self.assertTrue(row["direct_external_branches_match"])
        self.assertTrue(load("rproc-ssr-order-runtime")["object_normalized_match"])
        versions = load("rproc-ssr-order-versions")
        self.assertEqual(len(versions["imports"]["matching"]), 82)
        self.assertEqual(len(versions["exports"]["matching"]), 22)

    def test_provider_limit_and_reproducibility(self):
        report = load("rproc-qcom-common-ssr-order-candidate")
        self.assertEqual(report["provider_counts"], {"source_built_kernel": 74,
                         "source_built_module_export": 3, "stock_provider": 5})
        self.assertEqual(report["kcfi"]["function_exports"], 18)
        self.assertTrue(load("rproc-ssr-order-emulation")["match"])
        builds = load("rproc-ssr-order-reproducibility")["clean_build_sha256"]
        self.assertEqual(len(set(builds)), 1)
        self.assertEqual(builds[0], report["candidate_sha256"])
        self.assertFalse(report["installed"])


if __name__ == "__main__":
    unittest.main()
