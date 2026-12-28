#!/usr/bin/env python3
"""Exercise the reconstructed BCL voltage conversion helpers on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/bcl_pmic5/bcl_pmic5.c").read_text()
functions = []
for name in ("convert_vbat_to_vcmp_val", "convert_vcmp_idx_to_vbat_val"):
    match = re.search(r"^static void " + name + r"\(.*?^\}", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    functions.append(match.group())
prefix = r"""
#include <assert.h>
#include <stdio.h>
#define BCL_VBAT_INC_MV 25
struct bcl_desc { unsigned vcmp_thresh_base, vcmp_thresh_max; };
"""
suffix = r"""
int main(void) {
 struct bcl_desc d = {2000, 3600}; int val;
 convert_vbat_to_vcmp_val(&d, 1900, &val); assert(val == 0);
 convert_vbat_to_vcmp_val(&d, 2000, &val); assert(val == 0);
 convert_vbat_to_vcmp_val(&d, 2525, &val); assert(val == 21);
 convert_vbat_to_vcmp_val(&d, 3600, &val); assert(val == 64);
 convert_vbat_to_vcmp_val(&d, 4000, &val); assert(val == 64);
 convert_vcmp_idx_to_vbat_val(&d, 21, &val); assert(val == 2525);
 puts("PASS: 6 simulated BCL voltage conversion checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "test.c").write_text("\n".join([prefix, *functions, suffix]))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Werror", "-fsanitize=undefined",
                    "-o", str(d / "test"), str(d / "test.c")], check=True)
    subprocess.run([str(d / "test")], check=True)
