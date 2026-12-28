#!/usr/bin/env python3
"""Test original WCD supply selection functions with host fixtures."""
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DRIVER = ROOT / "drivers/wcd_core_dlkm"


def declaration(text, pattern, semicolon=False):
    match = re.search(pattern, text, re.MULTILINE)
    if not match:
        raise ValueError("Missing declaration: " + pattern)
    pos = text.index("{", match.end()) + 1
    depth = 1
    while depth:
        depth += (text[pos] == "{") - (text[pos] == "}")
        pos += 1
    if semicolon:
        assert text[pos] == ";"
        pos += 1
    return text[match.start():pos]


def main():
    source = (DRIVER / "msm-cdc-supply.c").read_text()
    header = (DRIVER / "include/asoc/msm-cdc-supply.h").read_text()
    structure = declaration(header, r"^struct cdc_regulator\s*", True)
    functions = [declaration(source, r"^(?:static int|bool) " + name + r"\s*\(")
                 for name in ("msm_cdc_check_supply_param", "msm_cdc_is_ondemand_supply",
                              "msm_cdc_supply_supports_retention_mode", "msm_cdc_check_supply_vote")]
    fixture = r"""
#include <stdbool.h>
#include <string.h>
#include <assert.h>
#include <stdio.h>
#include <errno.h>
struct device { int unused; };
struct regulator_bulk_data { int unused; };
struct regulator;
#define pr_err_ratelimited(...) ((void)0)
#define dev_err_ratelimited(...) ((void)0)
"""
    checks = r"""
int main(void)
{
    struct device dev = {0};
    struct regulator_bulk_data supplies = {0};
    struct cdc_regulator regs[] = {
        {.name = "vdd", .ondemand = true, .rem_supported = false, .vote = true},
        {.name = "vddio", .ondemand = false, .rem_supported = true, .vote = false}
    };
    assert(msm_cdc_is_ondemand_supply(&dev, &supplies, regs, 2, "vdd"));
    assert(!msm_cdc_is_ondemand_supply(&dev, &supplies, regs, 2, "vddio"));
    assert(!msm_cdc_is_ondemand_supply(&dev, &supplies, regs, 2, "missing"));
    assert(!msm_cdc_is_ondemand_supply(&dev, NULL, regs, 2, "vdd"));
    assert(!msm_cdc_is_ondemand_supply(&dev, &supplies, regs, 2, NULL));
    assert(!msm_cdc_is_ondemand_supply(NULL, &supplies, regs, 2, "vdd"));
    assert(!msm_cdc_is_ondemand_supply(&dev, &supplies, NULL, 2, "vdd"));
    assert(!msm_cdc_is_ondemand_supply(&dev, &supplies, regs, 0, "vdd"));
    assert(msm_cdc_supply_supports_retention_mode(&dev, &supplies, regs, 2, "vddio"));
    assert(!msm_cdc_supply_supports_retention_mode(&dev, &supplies, regs, 2, "vdd"));
    assert(msm_cdc_check_supply_vote(&dev, &supplies, regs, 2, "vdd"));
    assert(!msm_cdc_check_supply_vote(&dev, &supplies, regs, 2, "vddio"));
    assert(!msm_cdc_check_supply_vote(&dev, &supplies, regs, 2, "missing"));
    puts("PASS: 13 simulated WCD supply selection checks");
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "test.c").write_text("\n".join([fixture, structure, *functions, checks]))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        str(path / "test.c"), "-o", str(path / "test")], check=True)
        subprocess.run([str(path / "test")], check=True)


if __name__ == "__main__":
    main()
