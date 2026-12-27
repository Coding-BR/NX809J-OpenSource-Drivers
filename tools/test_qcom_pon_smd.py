#!/usr/bin/env python3
"""Run selected source functions with host-side simulated kernel APIs."""
import argparse
from pathlib import Path
import subprocess
import tempfile
import re

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "qcom_pon": ("qcom-pon.c", ("pm8916_reboot_mode_write", "pm8916_pon_probe")),
    "qcom_smd": ("qcom_smd.c", ("qcom_smd_send", "qcom_smd_trysend", "qcom_smd_sendto",
                              "qcom_smd_trysendto", "qcom_smd_poll")),
}


def extract_function(source, name):
    match = re.search(r"(?m)^static [^\n;]*\b" + re.escape(name) + r"\(", source)
    if not match:
        raise ValueError(name)
    opening = source.index("{", match.end())
    depth = 0
    for i in range(opening, len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if not depth:
            return source[match.start():i + 1]
    raise ValueError(name)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("driver", choices=CASES)
    args = p.parse_args()
    base = ROOT / "drivers" / args.driver
    filename, names = CASES[args.driver]
    source = (base / filename).read_text()
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "functions.inc").write_text("\n\n".join(extract_function(source, n) for n in names))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-parameter", "-fsanitize=undefined", "-I", tmp,
                        str(base / "tests/host_test.c"), "-o", str(out / "test")], check=True)
        subprocess.run([str(out / "test")], check=True)


if __name__ == "__main__":
    main()
