#!/usr/bin/env python3
"""Exercise the LPG PWM frequency calculation on the host."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    d = ROOT / "drivers/leds_qcom_lpg"
    source = (d / "leds-qcom-lpg.c").read_text()
    arrays = source[source.index("static const unsigned int lpg_clk_rates[]"):
                    source.index("static int lpg_calc_freq(")]
    defines = "\n".join(line for line in source.splitlines() if any(
        line.startswith("#define " + name) for name in
        ("LPG_SUBTYPE_HI_RES_PWM", " LPG_SUBTYPE_HI_RES_PWM",
         "LPG_RESOLUTION_9BIT", "LPG_RESOLUTION_15BIT", "LPG_MAX_M", "LPG_MAX_PREDIV")))
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "functions.inc").write_text(defines + "\n" + arrays + "\n" +
                                          extract_function(source, "lpg_calc_freq"))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-fsanitize=undefined", "-I", tmp, str(d / "tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
