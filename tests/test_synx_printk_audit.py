"""Check the conservative SYNX diagnostic-line classifier."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from audit_synx_printk_lines import classify, line_positions


def tokens(line, fmt=b"synx: %4s: %s: %d: error"):
    return [
        ("relocation", 275, 0, ("string", fmt.hex())),
        ("word", 0x52800003 | line << 5),
        ("branch", 0x14000000, "within", 16),
        ("word", 0xd65f03c0),
        ("relocation", 283, 0, ("external", "_printk", 0)),
    ]


def entry(t):
    return {"size": len(t) * 4, "unknown_relocations": 0, "tokens": t}


class SynxPrintkAuditTest(unittest.TestCase):
    def test_shared_printk_line(self):
        self.assertEqual(line_positions(tokens(12)), {1})
        status, lines = classify(entry(tokens(12)), entry(tokens(18)))
        self.assertEqual(status, "printk_lines_only")
        self.assertEqual(lines, [{"offset": "0x4", "stock": 12, "candidate": 18}])

    def test_unrecognized_format_and_other_changes_require_review(self):
        self.assertEqual(classify(entry(tokens(12, b"other")),
                                  entry(tokens(18, b"other")))[0], "review")
        other = tokens(18)
        other[3] = ("word", 0xd503201f)
        self.assertEqual(classify(entry(tokens(12)), entry(other))[0], "review")

    def test_unknown_relocations_require_review(self):
        a = entry(tokens(12))
        a["unknown_relocations"] = 1
        self.assertEqual(classify(a, entry(tokens(12)))[0], "review")
