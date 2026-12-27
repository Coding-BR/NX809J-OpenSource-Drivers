#!/usr/bin/env python3
"""Check source descriptor counts and TLV ranges observed in the NX809J module."""
from pathlib import Path
import re

source = (Path(__file__).resolve().parents[1] / "wlan_firmware_service_v01.c").read_text()
cases = {
    "bdf_download_resp": (4, [2, 16]),
    "cap_resp": (56, [2, *range(16, 43)]),
    "phy_cap_resp": (12, [2, *range(16, 21)]),
    "wlan_cfg_req": (28, list(range(16, 26))),
}
for name, (count, tlvs) in cases.items():
    match = re.search(r"struct qmi_elem_info wlfw_" + name +
                      r"_msg_v01_ei\[\] = \{(.*?)\n\};", source, re.S)
    assert match, name
    blocks = re.findall(r"\n\t\{(.*?)\n\t\},", match[1], re.S)
    actual = []
    for block in blocks:
        value = re.search(r"\.tlv_type\s*=\s*(0x[0-9a-fA-F]+)", block)
        if value and int(value[1], 16) not in actual:
            actual.append(int(value[1], 16))
    assert len(blocks) == count and actual == tlvs, (name, len(blocks), actual)
print("PASS: 4 offline WLAN QMI schema checks")
