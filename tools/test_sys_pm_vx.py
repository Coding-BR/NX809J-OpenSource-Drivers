#!/usr/bin/env python3
"""Check reconstructed platform driver-name tables with a host C compiler."""
from pathlib import Path
import re
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / "drivers/sys_pm_vx/sys_pm_vx.c").read_text()
names = ("kalama", "pineapple", "sun", "canoe", "vienna", "alor")
parts = ["#include <assert.h>\n#include <stdio.h>\n#include <string.h>\n"
         "struct of_device_id { const char *compatible; const void *data; };",
         "#define MAX_DRV_NAMES 29\nenum { CXPC_DRV_NAME, AOSS_DRV_NAME };"]
for name in names:
    match = re.search(r"^static const char \* const drv_names_" + name +
                      r"\[\]\[MAX_DRV_NAMES\] = \{.*?^\};", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    parts.append(match.group())
match = re.search(r"^static const struct of_device_id drv_match_table\[\] = \{.*?^\};",
                  source, re.M | re.S)
if not match:
    raise ValueError("drv_match_table")
parts.append(match.group())
parts.append(r"""
int main(void) {
 const char * const (*tables[])[MAX_DRV_NAMES] = {
  drv_names_kalama, drv_names_pineapple, drv_names_sun,
  drv_names_canoe, drv_names_vienna, drv_names_alor
 };
 const char *compatible[] = {"qcom,sys-pm-kalama", "qcom,sys-pm-pineapple",
  "qcom,sys-pm-sun", "qcom,sys-pm-canoe", "qcom,sys-pm-vienna", "qcom,sys-pm-alor"};
 for (unsigned int i = 0; i < 6; i++) {
  assert(strcmp(drv_match_table[i].compatible, compatible[i]) == 0 &&
         drv_match_table[i].data == tables[i]);
  assert(strcmp(tables[i][CXPC_DRV_NAME][0], "TZ") == 0 &&
         strcmp(tables[i][AOSS_DRV_NAME][0], "APPS") == 0);
 }
 assert(drv_match_table[6].compatible == NULL);
 puts("PASS: 12 simulated sys-pm driver table checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(path / "test.c"),
                    "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
