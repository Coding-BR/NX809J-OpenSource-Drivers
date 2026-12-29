#!/usr/bin/env python3
"""Reproduce the reviewed pinctrl-msm source from two pinned GPL sources."""
import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "references/oneplus-sm8850-icnss2/reviewed/drivers/pinctrl/qcom/pinctrl-msm.c"
DONOR = ROOT / "references/nx809j-pinctrl-sources/pinctrl-msm-nx769j.c"
OUTPUT = ROOT / "candidates/boot/pinctrl-msm/drivers/pinctrl/qcom/pinctrl-msm.c"


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Expected one occurrence of " + repr(before[:80]))
    return text.replace(before, after, 1)


def read_pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Source hash mismatch: " + str(path))
    return data.decode()


def reconstruct():
    source = read_pinned(BASE, "4955d032af3e6f4cdcd1d69de576aa229b0b44ab6afb898dfbb418200b1494b3")
    donor = read_pinned(DONOR, "574a4e0044ba097b08a892b1eea964fc7ff0be2ad2b396dbed5c3aa9e7984886")
    block = donor[donor.index("/*zte_pm add for zte_gpio debug, begin*/"):
                  donor.index("static void msm_gpio_pin_status_get(")]
    source = replace_once(source, "#define MAX_NR_GPIO 300",
        "#include <linux/debugfs.h>\n#include <linux/seq_file.h>\n"
        "#include <trace/events/power.h>\n#define GPIO_SNP_SIZE 100\n\n#define MAX_NR_GPIO 300")
    source = replace_once(source, "static void msm_gpio_pin_status_get(",
                          block + "static void msm_gpio_pin_status_get(")
    a, b = source.index("static bool skip_special_gpios("), source.index("static struct gpio_chip *chip_debug;")
    tests = " || ".join("i == " + str(i) for i in (0, 1, 2, 3, 36, 37, 38, 39, 40, 41, 42, 43, 74))
    source = source[:a] + (
        "static bool skip_special_gpios(int i)\n{\n"
        "\tif ((" + tests + ")) {\n"
        '\t\tpr_info("msm_dump_gpios skip gpio %d to avoid system crash\\n", i);\n'
        "\t\treturn true;\n\t}\n\treturn false;\n}\n\n") + source[b:]
    source = replace_once(source, "int vendor_print_gpio_buffer(struct seq_file *s)\n{\n\tif (gpio_sleep_status_info)",
        "noinline int vendor_print_gpio_buffer(struct seq_file *s)\n{\n"
        "\tif (gpio_sleep_status_info && gpio_sleep_status_info[0])")
    needle = '\tdev_dbg(&pdev->dev, "Probed Qualcomm pinctrl driver\\n");'
    source = replace_once(source, needle, needle + """
#ifdef CONFIG_DEBUG_FS
\tgpio_status_debug_init(&pctrl->chip);
\tregister_trace_suspend_resume(clk_debug_suspend_trace_probe, NULL);
\tpr_info("%s: malloc buffer for gpio debug\\n", __func__);
\tgpio_sleep_status_info = kmalloc(BUFFER_SIZE, GFP_KERNEL);
\tmemset(gpio_sleep_status_info, 0, GFP_KERNEL);
#endif""")
    return source.encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    data = reconstruct()
    if args.check:
        if args.output.read_bytes() != data:
            raise SystemExit("Reviewed source differs from reconstruction")
    else:
        args.output.write_bytes(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
