#!/usr/bin/env python3
"""Run selected eUSB2 repeater functions with simulated regulator and regmap APIs."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def extract_function(source, name):
    index = source.index(name + "(")
    start = source.rindex("static ", 0, index)
    opening = source.index("{", index)
    depth = 0
    for i in range(opening, len(source)):
        depth += (source[i] == "{") - (source[i] == "}")
        if depth == 0:
            return source[start:i + 1]
    raise ValueError(name)

def main():
    source = (ROOT / "drivers/phy_qcom_eusb2_repeater/phy-qcom-eusb2-repeater.c").read_text()
    definitions = source[source.index("#define EUSB2_RPTR_STATUS"):source.index("static const char * const pm8550b_vreg_l")]
    names = ("eusb2_repeater_init", "eusb2_repeater_set_mode", "eusb2_repeater_exit")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "definitions.inc").write_text(definitions)
        (p / "functions.inc").write_text("\n\n".join(extract_function(source, n) for n in names))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-Wno-unused-parameter", "-fsanitize=undefined", "-I", tmp,
                        str(ROOT / "drivers/phy_qcom_eusb2_repeater/tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
