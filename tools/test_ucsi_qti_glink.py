#!/usr/bin/env python3
"""Check UCSI GLINK message layouts declared by the local candidate."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1] / "drivers/ucsi_qti_glink"
source = (root / "ucsi_qti_glink.c").read_text()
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
""", extract(header, "pmic_glink_hdr")]
for name in ("MSG_OWNER_UC", "MSG_TYPE_REQ_RESP", "UCSI_V1_BUF_SIZE", "UCSI_V2_BUF_SIZE",
             "UCSI_BUF_SIZE", "UC_NOTIFY_RECEIVER_UCSI", "UC_UCSI_READ_BUF_REQ",
             "UC_UCSI_WRITE_BUF_REQ", "UC_UCSI_USBC_NOTIFY_IND"):
    parts.append(next(line for line in source.splitlines() if re.match(r"#define\s+" + name + r"\s", line)))
for name in ("ucsi_read_buf_req_msg", "ucsi_read_buf_resp_msg", "ucsi_write_buf_req_msg",
             "ucsi_write_buf_resp_msg", "ucsi_notify_ind_msg"):
    parts.append(extract(source, name))
parts.append("""
int main(void) {
 assert(MSG_OWNER_UC == 32779 && MSG_TYPE_REQ_RESP == 1);
 assert(UCSI_V1_BUF_SIZE == 48 && UCSI_V2_BUF_SIZE == 528 && UCSI_BUF_SIZE == 528);
 assert(UC_NOTIFY_RECEIVER_UCSI == 0);
 assert(UC_UCSI_READ_BUF_REQ == 0x11 && UC_UCSI_WRITE_BUF_REQ == 0x12);
 assert(UC_UCSI_USBC_NOTIFY_IND == 0x13);
 assert(sizeof(struct pmic_glink_hdr) == 12);
 assert(sizeof(struct ucsi_read_buf_req_msg) == 12);
 assert(sizeof(struct ucsi_read_buf_resp_msg) == 544);
 assert(offsetof(struct ucsi_read_buf_resp_msg, ret_code) == 540);
 assert(sizeof(struct ucsi_write_buf_req_msg) == 544);
 assert(sizeof(struct ucsi_write_buf_resp_msg) == 16);
 assert(sizeof(struct ucsi_notify_ind_msg) == 24);
 puts("PASS: 12 simulated UCSI GLINK layout checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
