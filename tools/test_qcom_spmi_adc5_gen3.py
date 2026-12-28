#!/usr/bin/env python3
"""Exercise the actual ADC channel tables with host-side type stubs."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/qcom-spmi-adc5-gen3"
source = (driver / "qcom-spmi-adc5-gen3.c").read_text()
macros = source[source.index("#define ADC5_CHAN("):source.index("static const struct adc5_channels")]
tables = []
for name in ("adc5_chans_pmic", "adc5_gen4_chans_pmic"):
    match = re.search(r"static const struct adc5_channels " + name + r"\[[^]]+\] = \{.*?\n\};", source, re.S)
    if not match:
        raise ValueError(name)
    tables.append(match.group())
scale_names = sorted(set(re.findall(r"\bSCALE_HW_CALIB_\w+", "\n".join(tables))))
preamble = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "dt-bindings/iio/qcom,spmi-vadc.h"
#define BIT(n) (1UL << (n))
enum { IIO_TEMP = 1, IIO_VOLTAGE, IIO_CURRENT, IIO_CHAN_INFO_PROCESSED = 4 };
struct adc5_channels {
    const char *datasheet_name;
    unsigned int prescale_index;
    int type;
    long info_mask;
    int scale_fn_type;
};
"""
preamble += "enum { " + ", ".join(scale_names) + " };\n"
tests = r"""
static int checks;
#define CHECK(x) do { assert(x); checks++; } while (0)
int main(void) {
    CHECK(!strcmp(adc5_chans_pmic[ADC5_GEN3_VPH_PWR].datasheet_name, "vph_pwr"));
    CHECK(!strcmp(adc5_gen4_chans_pmic[ADC5_GEN4_VPH_PWR].datasheet_name, "vph_pwr"));
    CHECK(adc5_gen4_chans_pmic[ADC5_GEN4_VPH2_PWR].datasheet_name == NULL);
    CHECK(adc5_gen4_chans_pmic[ADC5_GEN4_VBAT_SNS_QBG].prescale_index == 1);
    CHECK(adc5_gen4_chans_pmic[ADC5_GEN4_IIN].type == IIO_CURRENT);
    CHECK(adc5_gen4_chans_pmic[ADC5_GEN4_DIE_TEMP].scale_fn_type == SCALE_HW_CALIB_PMIC_THERM_PM7);
    CHECK(adc5_gen4_chans_pmic[ADC5_GEN4_USB_SNS_DIV20].prescale_index == 4);
    CHECK(adc5_chans_pmic[ADC5_GEN3_VPH_PWR].type == IIO_VOLTAGE);
    printf("PASS: %d simulated ADC channel table checks\n", checks);
    return 0;
}
"""
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "test.c").write_text(preamble + macros + "\n".join(tables) + tests)
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-I" + str(driver / "include"), "-o", str(path / "test"), str(path / "test.c")], check=True)
    subprocess.run([str(path / "test")], check=True)
