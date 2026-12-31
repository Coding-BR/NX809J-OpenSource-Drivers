#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Tests for frame normalization and the QRTR source-provider guard."""
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from compare_symbol_order_runtime import canonical_frame_records
from link_qrtr_source_ipc import main as link_main


def record(pointer, payload):
    return struct.pack("<II", len(payload) + 4, pointer) + payload


class FrameRecordsTest(unittest.TestCase):
    def test_reordered_fde_uses_cie_identity(self):
        cie = record(0, b"cie!")
        first = record(len(cie) + 4, b"first")
        second = record(len(cie) + len(first) + 4, b"second")
        reverse_second = record(len(cie) + 4, b"second")
        reverse_first = record(len(cie) + len(reverse_second) + 4, b"first")
        self.assertEqual(canonical_frame_records(cie + first + second, []),
                         canonical_frame_records(cie + reverse_second + reverse_first, []))

    def test_invalid_reference_and_relocation_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "CIE pointer"):
            canonical_frame_records(record(99, b"bad!"), [])
        with self.assertRaisesRegex(ValueError, "outside"):
            canonical_frame_records(record(0, b"cie!"), [(100, 1, "x")])

    def test_distinct_cies_are_not_equated(self):
        a, b = record(0, b"aaa!"), record(0, b"bbb!")
        fde = record(len(a) + 4, b"fde!")
        self.assertNotEqual(canonical_frame_records(a + fde, []),
                            canonical_frame_records(b + fde, []))


class SourceProviderTest(unittest.TestCase):
    def test_rejects_bad_digest_and_links_verified_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            base, ipc, report, output = [folder / n for n in ("base", "ipc", "report", "out")]
            ipc.write_bytes(b"source-built module")
            lines = ["0x12345678\tipc_log_context_create\tqcom_ipc_logging\tEXPORT_SYMBOL\t\n",
                     "0x87654321\tipc_log_string\tqcom_ipc_logging\tEXPORT_SYMBOL\t\n"]
            base.write_text(json.dumps({"lines": lines}))
            data = dict(candidate_sha256="bad", normalized_runtime_match=True,
                        matching_function_bytes=31, function_count=31,
                        import_versions=49, export_versions=20,
                        provider_counts={"source_built_module_export": 2})
            report.write_text(json.dumps(data))
            argv = ["link", *map(str, (base, ipc, report, output))]
            with patch.object(sys, "argv", argv):
                with self.assertRaises(SystemExit):
                    link_main()
            data["candidate_sha256"] = hashlib.sha256(ipc.read_bytes()).hexdigest()
            report.write_text(json.dumps(data))
            exports = "0x12345678\tipc_log_context_create\n0x87654321\tipc_log_string\n"
            with patch.object(sys, "argv", argv), patch("subprocess.check_output", return_value=exports):
                link_main()
            self.assertEqual(output.read_text(), "".join(lines))
            with patch.object(sys, "argv", argv), patch("subprocess.check_output", return_value=exports.replace("12345678", "00000000")):
                with self.assertRaises(SystemExit):
                    link_main()


if __name__ == "__main__":
    unittest.main()
