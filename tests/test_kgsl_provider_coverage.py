# SPDX-License-Identifier: GPL-2.0-only
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "kgsl_coverage", ROOT / "tools/audit_kgsl_provider_coverage.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class ProviderCoverageTests(unittest.TestCase):
    def test_versions_normalize_crc(self):
        with patch.object(MODULE, "run", return_value="0xABCD\talpha\n0x0012\tbeta\n"):
            self.assertEqual(MODULE.versions(Path("test.ko"), "--show-exports"),
                             {"alpha": "0xabcd", "beta": "0x0012"})

    def test_object_exports_use_modpost(self):
        def modpost(command, cwd, **kwargs):
            directory = Path(cwd)
            self.assertTrue((directory / "vmlinux.o").is_symlink())
            self.assertEqual(command[-1], "vmlinux.o")
            (directory / "Module.symvers").write_text(
                "0x1234\talpha\tvmlinux\tEXPORT_SYMBOL_GPL\t\n")
            return subprocess.CompletedProcess(command, 0)
        with patch.object(MODULE.subprocess, "run", side_effect=modpost):
            self.assertEqual(MODULE.object_exports(ROOT / "test.o", Path("/kernel-out")),
                             {"alpha": "0x1234"})

    def test_pinned_performance_sources(self):
        manifest = json.loads((ROOT / "references/nx809j-msm-performance/sources.json").read_text())
        for entry in manifest["files"]:
            self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(),
                             entry["sha256"], entry["path"])


if __name__ == "__main__":
    unittest.main()
