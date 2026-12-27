#!/usr/bin/env python3
"""Test selected qcom-rng functions with simulated MMIO and clock APIs."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def function(source, name):
    start = source.index("static int " + name + "(")
    opening = source.index("{", start)
    depth = 0
    for i in range(opening, len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if depth == 0:
            return source[start:i + 1]
    raise ValueError(name)

def main():
    source = (ROOT / "drivers/qcom_rng/qcom-rng.c").read_text()
    selected = ("qcom_rng_read", "qcom_rng_generate", "qcom_rng_seed", "qcom_rng_enable")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "under_test.inc").write_text("\n\n".join(function(source, n) for n in selected))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-parameter", "-fsanitize=undefined",
                        "-I", tmp, str(ROOT / "drivers/qcom_rng/tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
