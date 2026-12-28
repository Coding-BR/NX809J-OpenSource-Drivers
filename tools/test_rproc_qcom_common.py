#!/usr/bin/env python3
"""Check the minidump wire layout declared by the local candidate."""
from pathlib import Path
import re
import subprocess
import tempfile

source = (Path(__file__).resolve().parents[1] / "drivers/rproc_qcom_common/qcom_common.c").read_text()
parts = ["""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
typedef uint32_t __le32;
typedef uint64_t __le64;
"""]
for name in ("MAX_NUM_OF_SS", "MAX_REGION_NAME_LENGTH", "SBL_MINIDUMP_SMEM_ID",
             "MINIDUMP_REGION_VALID", "MINIDUMP_SS_ENCR_DONE", "MINIDUMP_SS_ENABLED"):
    parts.append(next(line for line in source.splitlines() if re.match(r"#define\s+" + name + r"\s", line)))
for name in ("minidump_region", "minidump_subsystem", "minidump_global_toc"):
    match = re.search(r"^struct " + name + r"\s*\{.*?^\};", source, re.M | re.S)
    if not match:
        raise ValueError(name)
    parts.append(match.group())
parts.append("""
int main(void) {
 assert(MAX_NUM_OF_SS == 30 && MAX_REGION_NAME_LENGTH == 16);
 assert(SBL_MINIDUMP_SMEM_ID == 602);
 assert(MINIDUMP_REGION_VALID == 0x56414c49);
 assert(MINIDUMP_SS_ENCR_DONE == 0x444f4e45);
 assert(MINIDUMP_SS_ENABLED == 0x454e424c);
 assert(sizeof(struct minidump_region) == 40);
 assert(offsetof(struct minidump_region, seq_num) == 16);
 assert(offsetof(struct minidump_region, address) == 24);
 assert(offsetof(struct minidump_region, size) == 32);
 assert(sizeof(struct minidump_subsystem) == 32);
 assert(offsetof(struct minidump_subsystem, region_count) == 16);
 assert(offsetof(struct minidump_subsystem, regions_baseptr) == 24);
 assert(offsetof(struct minidump_global_toc, subsystems) == 16);
 assert(sizeof(struct minidump_global_toc) == 976);
 puts("PASS: 14 simulated remoteproc minidump layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
