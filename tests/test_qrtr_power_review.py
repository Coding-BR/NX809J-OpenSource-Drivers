#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the actual patched QRTR debug helpers in a host-only harness."""
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCHES = ("stock-log-alignment.patch", "power-debug-review.patch")


def function_source(text, name):
    match = re.search(r"^(?:static )?(?:int|void) " + name + r"\([^;]*?\)\n\{", text, re.M | re.S)
    if not match:
        raise AssertionError(f"Missing function {name}")
    start = match.start()
    depth = 0
    for pos in range(text.index("{", match.start()), len(text)):
        if text[pos] == "{":
            depth += 1
        elif text[pos] == "}":
            depth -= 1
            if not depth:
                return text[start:pos + 1]
    raise AssertionError(f"Unterminated function {name}")


class QrtrPowerReview(unittest.TestCase):
    def test_debug_helpers(self):
        self.assertIsNotNone(shutil.which("cc"))
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in ("af_qrtr.c", "ns.c"):
                shutil.copyfile(ROOT / "drivers/qrtr" / name, folder / name)
            for patch in PATCHES:
                with (ROOT / "references/nx809j-qrtr-source-review" / patch).open("rb") as data:
                    subprocess.run(["patch", "--batch", "-p1", "-d", str(folder)],
                                   stdin=data, check=True, capture_output=True)
            source = (folder / "af_qrtr.c").read_text()
            helpers = "\n".join(function_source(source, name) for name in
                                ("can_qrtr_output", "qrtr_debug_suspend_trace_probe"))
            harness = """
#include <assert.h>
#include <stdbool.h>
#include <string.h>
static int msm_pm_debug_mask, qrtr_count;
""" + helpers + """
int main(void) {
    assert(can_qrtr_output() == 0);
    qrtr_debug_suspend_trace_probe(NULL, "machine_suspend", 0, true);
    assert(qrtr_count == 0);
    qrtr_debug_suspend_trace_probe(NULL, "machine_suspend", 1, false);
    assert(qrtr_count == 0);
    qrtr_debug_suspend_trace_probe(NULL, "machine_suspend", 1, true);
    assert(qrtr_count == 3);
    assert(can_qrtr_output() == 1);
    assert(can_qrtr_output() == 1);
    assert(can_qrtr_output() == 1);
    assert(can_qrtr_output() == 0);
    qrtr_debug_suspend_trace_probe(NULL, "machine_suspend", 1, true);
    qrtr_debug_suspend_trace_probe(NULL, "dpm_resume", 1, true);
    assert(qrtr_count == 3);
    qrtr_debug_suspend_trace_probe(NULL, "dpm_resume", 1, false);
    assert(qrtr_count == 0);
    msm_pm_debug_mask = 1;
    assert(can_qrtr_output() == 1 && can_qrtr_output() == 1);
    assert(qrtr_count == 0);
    return 0;
}
"""
            (folder / "test.c").write_text(harness)
            subprocess.run(["cc", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
                            str(folder / "test.c"), "-o", str(folder / "test")], check=True)
            subprocess.run([str(folder / "test")], check=True)


if __name__ == "__main__":
    unittest.main()
