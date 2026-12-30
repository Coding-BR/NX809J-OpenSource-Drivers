import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location(
    "strict_provider_audit", Path(__file__).resolve().parents[1] / "tools/audit_strict_provider_index.py"
)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class StrictProviderAuditTests(unittest.TestCase):
    def test_project_path_accepts_local_files(self):
        self.assertEqual(audit.project_path("README.md"), audit.ROOT / "README.md")

    def test_project_path_rejects_escape(self):
        with self.assertRaises(ValueError):
            audit.project_path("../outside-project")

    def test_digest_reads_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample"
            path.write_bytes(b"NX809J")
            self.assertEqual(audit.digest(path), hashlib.sha256(b"NX809J").hexdigest())


if __name__ == "__main__":
    unittest.main()
