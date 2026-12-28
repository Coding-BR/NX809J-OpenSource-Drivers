#!/usr/bin/env python3
"""Check charger ulog GLINK message layouts on the host."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "drivers/charger_ulog_glink"
source = (root / "charger-ulog-glink.c").read_text()
header = (root / "include/linux/soc/qcom/qti_pmic_glink.h").read_text()
def extract(text, name):
    match = re.search(r"^struct " + name + r"\s*\{.*?^\};", text, re.M | re.S)
    if not match:
        raise ValueError(name)
    return match.group()
parts = ["#include <stdint.h>\n#include <stddef.h>\n#include <assert.h>\n#include <stdio.h>\n"
         "typedef uint8_t u8; typedef uint32_t u32; typedef uint64_t u64;"]
for name in ("MSG_OWNER_CHG_ULOG", "MSG_TYPE_REQ_RESP", "GET_CHG_ULOG_REQ",
             "SET_CHG_ULOG_PROP_REQ", "GET_CHG_INIT_ULOG_REQ", "MAX_ULOG_SIZE",
             "LOG_MIN_TIME_MS", "LOG_DEFAULT_TIME_MS"):
    parts.append(next(line for line in source.splitlines() if line.startswith("#define " + name + "\t")))
parts.append(extract(header, "pmic_glink_hdr"))
parts.extend(extract(source, name) for name in
             ("set_ulog_prop_req_msg", "get_ulog_req_msg", "get_ulog_resp_msg"))
parts.append("""
int main(void) {
 assert(MSG_OWNER_CHG_ULOG == 32778 && MSG_TYPE_REQ_RESP == 1);
 assert(GET_CHG_ULOG_REQ == 0x18 && SET_CHG_ULOG_PROP_REQ == 0x19);
 assert(GET_CHG_INIT_ULOG_REQ == 0x23 && MAX_ULOG_SIZE == 8192);
 assert(LOG_MIN_TIME_MS == 500 && LOG_DEFAULT_TIME_MS == 1000);
 assert(sizeof(struct pmic_glink_hdr) == 12);
 assert(sizeof(struct set_ulog_prop_req_msg) == 32);
 assert(offsetof(struct set_ulog_prop_req_msg, log_category) == 16);
 assert(offsetof(struct set_ulog_prop_req_msg, log_level) == 24);
 assert(sizeof(struct get_ulog_req_msg) == 16);
 assert(offsetof(struct get_ulog_resp_msg, buf) == 12);
 assert(sizeof(struct get_ulog_resp_msg) == 8204);
 puts("PASS: 12 simulated charger ulog layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
