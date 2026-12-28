#!/usr/bin/env python3
"""Compile the reconstructed SSCTL schema on the host and check its layout."""
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/qcom_sysmon/qcom_sysmon.c").read_text()
header = (root / "drivers/qmi-helpers/qmi-target.h").read_text()

def extract(text, kind, name):
    match = re.search(r"^" + kind + r" " + name + r"\s*\{.*?\};", text,
                      re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError(name)
    return match.group()

def array(name):
    match = re.search(r"^static const struct qmi_elem_info " + name +
                      r"\[\] = \{.*?^\};", source, re.MULTILINE | re.DOTALL)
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
typedef uint16_t u16;
"""]
parts.extend(extract(header, "enum", name) for name in ("qmi_elem_type", "qmi_array_type"))
parts.extend(extract(header, "struct", name) for name in ("qmi_elem_info", "qmi_response_type_v01"))
parts.append("static const struct qmi_elem_info qmi_response_type_v01_ei[1] = {{0}};")
for name in ("SSCTL_SUBSYS_NAME_LENGTH", "SSCTL_SUBSYS_EVENT_WITH_TID_REQ", "SSCTL_SHUTDOWN_REQ"):
    parts.append(next(line for line in source.splitlines() if line.startswith("#define " + name + "\t")))
parts.extend(extract(source, "struct", name) for name in
             ("ssctl_shutdown_resp", "ssctl_subsys_event_req", "ssctl_subsys_event_resp"))
parts.extend(array(name) for name in ("ssctl_subsys_event_req_ei", "ssctl_subsys_event_resp_ei",
                                     "ssctl_shutdown_resp_ei"))
parts.append(r"""
int main(void) {
 const struct qmi_elem_info *e = ssctl_subsys_event_req_ei;
 assert(SSCTL_SUBSYS_NAME_LENGTH == 15);
 assert(SSCTL_SUBSYS_EVENT_WITH_TID_REQ == 0x25 && SSCTL_SHUTDOWN_REQ == 0x21);
 assert(sizeof(struct ssctl_subsys_event_req) == 32);
 assert(offsetof(struct ssctl_subsys_event_req, subsys_name) == 1);
 assert(offsetof(struct ssctl_subsys_event_req, event) == 16);
 assert(offsetof(struct ssctl_subsys_event_req, transaction_id) == 20);
 assert(offsetof(struct ssctl_subsys_event_req, evt_driven_valid) == 24);
 assert(offsetof(struct ssctl_subsys_event_req, evt_driven) == 28);
 assert(e[0].data_type == QMI_DATA_LEN && e[0].elem_size == 1 && e[0].offset == 0);
 assert(e[1].data_type == QMI_UNSIGNED_1_BYTE && e[1].array_type == VAR_LEN_ARRAY &&
        e[1].elem_len == 15 && e[1].tlv_type == 1 && e[1].offset == 1);
 assert(e[2].data_type == QMI_SIGNED_4_BYTE_ENUM && e[2].tlv_type == 2 && e[2].offset == 16);
 assert(e[3].data_type == QMI_UNSIGNED_4_BYTE && e[3].tlv_type == 3 && e[3].offset == 20);
 assert(e[4].data_type == QMI_OPT_FLAG && e[4].offset == 24 &&
        e[5].data_type == QMI_SIGNED_4_BYTE_ENUM && e[5].tlv_type == 0x10 &&
        e[5].offset == 28 && e[6].data_type == QMI_EOTI &&
        ssctl_subsys_event_resp_ei[0].data_type == QMI_STRUCT &&
        ssctl_shutdown_resp_ei[0].data_type == QMI_STRUCT);
 puts("PASS: 12 simulated sysmon schema checks");
 return 0;
}
""")
with tempfile.TemporaryDirectory() as tmp:
    directory = Path(tmp)
    (directory / "test.c").write_text("\n".join(parts))
    subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                    str(directory / "test.c"), "-o", str(directory / "test")], check=True)
    subprocess.run([str(directory / "test")], check=True)
