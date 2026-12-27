#!/usr/bin/env python3
"""Compile selected unmodified upstream functions with host-only kernel stubs."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "drivers/ledtrig_pattern/ledtrig-pattern.c"

def main():
    source = SOURCE.read_text()
    ranges = [
        ("enum pattern_type {", "static void pattern_trig_timer_function("),
        ("static int pattern_trig_start_pattern(", "static ssize_t repeat_show("),
        ("static int pattern_trig_store_patterns_string(", "static ssize_t pattern_show("),
    ]
    chunks = [source[source.index(start):source.index(end)] for start, end in ranges]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "under_test.inc").write_text("\n".join(chunks))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-sign-compare", "-fsanitize=undefined",
                        "-I", tmp, str(ROOT / "drivers/ledtrig_pattern/tests/host_test.c"),
                        "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)

if __name__ == "__main__":
    main()
