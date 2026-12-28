#!/usr/bin/env python3
"""Check PMIC GLINK debug message layouts on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "drivers/pmic_glink_debug"
source = (root / "pmic-glink-debug.c").read_text()
header = (root / "include/linux/soc/qcom/qti_pmic_glink.h").read_text()
def extract(text, name):
    match = re.search(r"^struct " + name + r"\s*\{.*?^\};", text, re.M | re.S)
    if not match:
        raise ValueError(name)
    return match.group()
parts = ["""
#include <stdint.h>
#include <stddef.h>
#include <assert.h>
#include <stdio.h>
typedef uint8_t u8;
typedef uint32_t u32;
"""]
for name in ("MSG_OWNER_REG_DUMP", "MSG_TYPE_REQ_RESP", "REG_DUMP_REG_READ_REQ",
             "REG_DUMP_REG_WRITE_REQ", "REG_DUMP_GLINK_MAX_READ_BYTES", "REG_DUMP_GLINK_MAX_WRITE_BYTES"):
    parts.append(next(line for line in source.splitlines() if line.startswith("#define " + name + "\t")))
parts.append(extract(header, "pmic_glink_hdr"))
parts.extend(extract(source, name) for name in ("reg_dump_read_req_msg", "reg_dump_read_resp_msg",
                                               "reg_dump_write_req_msg", "reg_dump_write_resp_msg"))
parts.append(r"""
int main(void) {
 assert(MSG_OWNER_REG_DUMP == 32783 && MSG_TYPE_REQ_RESP == 1);
 assert(REG_DUMP_REG_READ_REQ == 0x37 && REG_DUMP_REG_WRITE_REQ == 0x38);
 assert(REG_DUMP_GLINK_MAX_READ_BYTES == 256 && REG_DUMP_GLINK_MAX_WRITE_BYTES == 1);
 assert(sizeof(struct pmic_glink_hdr) == 12);
 assert(sizeof(struct reg_dump_read_req_msg) == 28);
 assert(sizeof(struct reg_dump_read_resp_msg) == 284);
 assert(sizeof(struct reg_dump_write_req_msg) == 28);
 assert(sizeof(struct reg_dump_write_resp_msg) == 16);
 assert(offsetof(struct reg_dump_read_req_msg, address) == 20);
 assert(offsetof(struct reg_dump_read_resp_msg, data) == 28);
 assert(offsetof(struct reg_dump_write_req_msg, data) == 24);
 assert(offsetof(struct reg_dump_write_resp_msg, return_status) == 12);
 puts("PASS: 12 simulated PMIC GLINK debug layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
