#!/usr/bin/env python3
"""Check QMI descriptor shapes against the recovered NX809J data."""
from pathlib import Path
import re

source = (Path(__file__).resolve().parents[1] / "heap_mem_ext_v01.c").read_text()
cases = {
    "dhms_mem_alloc_addr_info_type_v01_ei": ["C", "C", "C"],
    "mem_alloc_generic_req_msg_data_v01_ei": [1, 2, 3, 4, 16, 16, 17, 17, "C"],
    "mem_alloc_generic_resp_msg_data_v01_ei": [2, 16, 16, 17, 17, 17, "C"],
    "mem_free_generic_req_msg_data_v01_ei": [1, 1, 16, 16, 17, 17, "C"],
    "mem_free_generic_resp_msg_data_v01_ei": [2, "C"],
    "mem_query_size_req_msg_data_v01_ei": [1, 16, 16, "C"],
    "mem_query_size_resp_msg_data_v01_ei": [2, 16, 16, "C"],
}
for name, expected in cases.items():
    match = re.search(r"struct qmi_elem_info " + name + r"\[\] = \{(.*?)\n\};", source, re.S)
    assert match, name
    blocks = re.findall(r"\{([^{}]*)\}", match[1], re.S)
    actual = []
    for block in blocks:
        tlv = re.search(r"\.tlv_type\s*=\s*(\w+)", block)
        assert tlv, name
        actual.append("C" if tlv[1] == "QMI_COMMON_TLV_TYPE" else int(tlv[1], 0))
    assert actual == expected, (name, actual)
    assert "QMI_EOTI" in blocks[-1], name
print("PASS: 7 offline heap memory QMI schema checks")
