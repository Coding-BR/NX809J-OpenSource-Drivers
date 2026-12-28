#!/usr/bin/env python3
"""Check message layouts for local Qualcomm GLINK candidates."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--driver", choices=("altmode-glink", "qti_battery_debug"), required=True)
args = parser.parse_args()
root = Path(__file__).resolve().parents[1] / "drivers" / args.driver.replace("-", "_")
source = (root / (args.driver + ".c")).read_text()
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
typedef uint16_t u16;
typedef uint32_t u32;
typedef uint64_t u64;
#define SZ_4K 4096
""", extract(header, "pmic_glink_hdr")]
if args.driver == "altmode-glink":
    macros = ("MSG_OWNER_USBC_PAN", "MSG_TYPE_REQ_RESP", "NOTIFY_PAYLOAD_SIZE",
              "USBC_WRITE_BUFFER_SIZE", "USBC_CMD_WRITE_REQ", "USBC_NOTIFY_IND", "MAX_NUM_PORTS")
    structs = ("usbc_notify_ind_msg", "usbc_write_buffer_req_msg")
    parts.append(extract((root / "include/linux/soc/qcom/altmode-glink.h").read_text(), "altmode_pan_ack_msg"))
    checks = """
 assert(MSG_OWNER_USBC_PAN == 32780 && MSG_TYPE_REQ_RESP == 1);
 assert(USBC_CMD_WRITE_REQ == 0x15 && USBC_NOTIFY_IND == 0x16);
 assert(MAX_NUM_PORTS == 4 && NOTIFY_PAYLOAD_SIZE == 16 && USBC_WRITE_BUFFER_SIZE == 8);
 assert(sizeof(struct pmic_glink_hdr) == 12);
 assert(sizeof(struct usbc_notify_ind_msg) == 32);
 assert(offsetof(struct usbc_notify_ind_msg, payload) == 12);
 assert(sizeof(struct usbc_write_buffer_req_msg) == 24);
 assert(offsetof(struct usbc_write_buffer_req_msg, buf) == 12);
 assert(sizeof(struct altmode_pan_ack_msg) == 8);
 assert(offsetof(struct altmode_pan_ack_msg, port_index) == 4);
 puts("PASS: 12 simulated altmode GLINK layout checks");
"""
else:
    macros = ("MSG_OWNER_BD", "MSG_TYPE_REQ_RESP", "BD_GET_AGGREGATOR_INFO_REQ",
              "BD_OVERWRITE_VOTABLE_REQ", "BD_GET_VOTABLE_REQ", "BD_QBG_DUMP_REQ",
              "MAX_BUF_LEN", "MAX_NUM_VOTABLES", "MAX_NUM_VOTERS", "MAX_NAME_LEN")
    structs = ("all_votables_data", "votable_data", "qbg_context_req_msg",
               "qbg_context_resp_msg", "votables_list_resp_msg", "votable_req_msg",
               "votable_resp_msg", "override_req_msg")
    checks = """
 assert(MSG_OWNER_BD == 32781 && MSG_TYPE_REQ_RESP == 1);
 assert(BD_GET_AGGREGATOR_INFO_REQ == 0x15 && BD_OVERWRITE_VOTABLE_REQ == 0x16);
 assert(BD_GET_VOTABLE_REQ == 0x17 && BD_QBG_DUMP_REQ == 0x36);
 assert(MAX_BUF_LEN == 4096 && MAX_NUM_VOTABLES == 12 && MAX_NUM_VOTERS == 32 && MAX_NAME_LEN == 12);
 assert(sizeof(struct pmic_glink_hdr) == 12);
 assert(sizeof(struct all_votables_data) == 536);
 assert(sizeof(struct votable_data) == 180);
 assert(offsetof(struct votable_data, votes) == 40);
 assert(sizeof(struct qbg_context_req_msg) == 16 && sizeof(struct qbg_context_resp_msg) == 4112);
 assert(sizeof(struct votables_list_resp_msg) == 548);
 assert(sizeof(struct votable_req_msg) == 16 && sizeof(struct votable_resp_msg) == 192);
 assert(sizeof(struct override_req_msg) == 20);
 puts("PASS: 12 simulated battery GLINK layout checks");
"""
for name in macros:
    parts.append(next(line for line in source.splitlines() if line.startswith("#define " + name + "\t")))
parts.extend(extract(source, name) for name in structs)
parts.append("int main(void) {\n" + checks + "\n return 0;\n}")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    (p / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", str(p / "test.c"),
                    "-o", str(p / "test")], check=True)
    subprocess.run([str(p / "test")], check=True)
